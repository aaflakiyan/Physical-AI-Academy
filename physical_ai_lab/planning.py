"""Lab 03: deterministic collision-aware planning for a two-link planar robot.

The planner models both swept links, not just the end effector. All lengths
are metres; joint angles are radians. It is deliberately a *teaching* planner,
not a real-robot safety system.
"""
from __future__ import annotations

from dataclasses import dataclass
from heapq import heappop, heappush
from math import acos, atan2, ceil, cos, hypot, pi, sin

import numpy as np

from .kinematics import LINKS, forward, reachable


@dataclass(frozen=True)
class CircleObstacle:
    x: float = 0.55
    y: float = 0.15
    radius: float = 0.065


DEFAULT_OBSTACLE = CircleObstacle()
# Geometric arm thickness plus a 1 cm planning margin; physical MJCF arms are
# narrower, so a collision-free plan has a modest modelled clearance buffer.
ARM_RADIUS = 0.03
SAFETY_MARGIN = 0.01
JOINT_LIMIT = 2.9
GRID_STEP = 0.10


def inverse_kinematics(target: tuple[float, float] | np.ndarray) -> list[np.ndarray]:
    """Both elbow branches of planar IK, filtered by the planner's joint range."""
    target = np.asarray(target, dtype=float)
    if not reachable(target):
        return []
    x, y = target
    a, b = LINKS
    c = float(np.clip((x * x + y * y - a * a - b * b) / (2 * a * b), -1, 1))
    poses = []
    for elbow in (acos(c), -acos(c)):
        shoulder = atan2(y, x) - atan2(b * sin(elbow), a + b * cos(elbow))
        shoulder = (shoulder + pi) % (2 * pi) - pi
        candidate = np.array([shoulder, elbow])
        if np.all(np.abs(candidate) <= JOINT_LIMIT):
            poses.append(candidate)
    return poses


def _distance_point_to_segment(c: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    delta = b - a
    fraction = float(np.dot(c - a, delta) / max(float(np.dot(delta, delta)), 1e-12))
    closest = a + np.clip(fraction, 0.0, 1.0) * delta
    return float(np.linalg.norm(closest - c))


def link_clearance(q: np.ndarray, obstacle: CircleObstacle = DEFAULT_OBSTACLE) -> float:
    """Signed minimum XY clearance of both links, including buffer (m)."""
    q = np.asarray(q, dtype=float)
    base = np.zeros(2)
    elbow = np.array([LINKS[0] * cos(q[0]), LINKS[0] * sin(q[0])])
    tip = forward(q)
    centre = np.array([obstacle.x, obstacle.y])
    reach = obstacle.radius + ARM_RADIUS + SAFETY_MARGIN
    return min(_distance_point_to_segment(centre, base, elbow),
               _distance_point_to_segment(centre, elbow, tip)) - reach


def safe_configuration(q: np.ndarray, obstacle: CircleObstacle = DEFAULT_OBSTACLE) -> bool:
    q = np.asarray(q, dtype=float)
    return bool(q.shape == (2,) and np.all(np.isfinite(q)) and
                np.all(np.abs(q) <= JOINT_LIMIT) and link_clearance(q, obstacle) > 0)


def safe_edge(a: np.ndarray, b: np.ndarray, obstacle: CircleObstacle = DEFAULT_OBSTACLE,
              *, resolution: float = 0.035) -> bool:
    """Sample the *whole* joint-space motion, including both links."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, ceil(float(np.linalg.norm(b - a)) / resolution))
    return all(safe_configuration(a + (b - a) * (i / n), obstacle)
               for i in range(n + 1))


def path_length(path: list[np.ndarray]) -> float:
    """Joint-space arc length in radians (not Cartesian distance)."""
    return sum(float(np.linalg.norm(b - a)) for a, b in zip(path, path[1:]))


def smooth_path(path: list[np.ndarray], obstacle: CircleObstacle) -> list[np.ndarray]:
    """Remove redundant waypoints only when the swept shortcut is collision-free."""
    if len(path) <= 2:
        return path
    result = [path[0]]
    current = 0
    while current < len(path) - 1:
        next_index = len(path) - 1
        while next_index > current + 1 and not safe_edge(path[current], path[next_index], obstacle):
            next_index -= 1
        result.append(path[next_index])
        current = next_index
    return result


@dataclass
class PlanResult:
    success: bool
    path: list[np.ndarray]
    reason: str
    explored: int = 0

    def as_dict(self) -> dict:
        return {
            "success": self.success, "reason": self.reason,
            "path_q_rad": [q.tolist() for q in self.path],
            "joint_path_length_rad": round(path_length(self.path), 4),
            "explored_nodes": self.explored,
        }


def plan_joint_path(start: np.ndarray, target: tuple[float, float] | np.ndarray,
                    obstacle: CircleObstacle = DEFAULT_OBSTACLE) -> PlanResult:
    """A* on a discretised 2D configuration space with validated swept edges."""
    start = np.asarray(start, dtype=float)
    if not safe_configuration(start, obstacle):
        return PlanResult(False, [], "start is in collision or outside joint limits")
    candidates = [q for q in inverse_kinematics(target) if safe_configuration(q, obstacle)]
    if not candidates:
        return PlanResult(False, [], "no collision-free IK solution")

    # First try an exact direct edge (shortest possible in joint space).
    direct = sorted(candidates, key=lambda q: float(np.linalg.norm(q - start)))
    if safe_edge(start, direct[0], obstacle):
        return PlanResult(True, [start, direct[0]], "direct path clear", 0)

    size = int(round(JOINT_LIMIT * 2 / GRID_STEP))

    def index(q):
        return tuple(int(np.clip(round((float(angle) + JOINT_LIMIT) / GRID_STEP), 0, size)) for angle in q)

    def angles(node):
        return np.array([i * GRID_STEP - JOINT_LIMIT for i in node], float)

    start_idx = index(start)
    if not safe_edge(start, angles(start_idx), obstacle):
        return PlanResult(False, [], "start cannot connect to planning grid")
    goals = {}
    for goal in candidates:
        node = index(goal)
        if safe_edge(angles(node), goal, obstacle):
            goals[node] = goal
    if not goals:
        return PlanResult(False, [], "no collision-free IK connection on grid")

    def heuristic(node):
        q = angles(node)
        return min(float(np.linalg.norm(q - g)) for g in goals.values())

    fringe: list[tuple[float, int, tuple[int, int]]] = []
    g_score = {start_idx: 0.0}
    parents: dict[tuple[int, int], tuple[int, int]] = {}
    counter = 0
    heappush(fringe, (heuristic(start_idx), counter, start_idx))
    explored = 0
    closed = set()
    neighbours = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]

    while fringe:
        _, _, node = heappop(fringe)
        if node in closed:
            continue
        closed.add(node)
        explored += 1
        if node in goals:
            nodes = [node]
            while nodes[-1] in parents:
                nodes.append(parents[nodes[-1]])
            nodes.reverse()
            raw = [start] + [angles(n) for n in nodes] + [goals[node]]
            return PlanResult(True, smooth_path(raw, obstacle), "collision-free A*", explored)
        q = angles(node)
        for di, dj in neighbours:
            nxt = (node[0] + di, node[1] + dj)
            if not (0 <= nxt[0] <= size and 0 <= nxt[1] <= size) or nxt in closed:
                continue
            other = angles(nxt)
            if not safe_edge(q, other, obstacle):
                continue
            trial = g_score[node] + float(np.linalg.norm(other - q))
            if trial < g_score.get(nxt, float('inf')) - 1e-12:
                g_score[nxt] = trial
                parents[nxt] = node
                counter += 1
                heappush(fringe, (trial + heuristic(nxt), counter, nxt))
    return PlanResult(False, [], "no route through collision-free grid", explored)
