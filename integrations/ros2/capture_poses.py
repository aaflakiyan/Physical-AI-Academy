#!/usr/bin/env python3
"""Read-only ROS 2 PoseStamped recorder. No publishers or robot connections."""
import argparse
import json
from pathlib import Path
import time

from physical_ai_lab.hardware_capture import Capture, SCHEMA

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--left", required=True, help="Explicit left PoseStamped topic")
    parser.add_argument("--right", required=True, help="Explicit right PoseStamped topic")
    parser.add_argument("--seconds", type=float, default=10.)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.left == args.right or not 0 < args.seconds <= 60:
        parser.error("Use distinct topics and a duration of 0–60 seconds")
    import rclpy
    from geometry_msgs.msg import PoseStamped
    from rclpy.qos import qos_profile_sensor_data
    capture = Capture()
    rejected = []
    rclpy.init()
    node = rclpy.create_node("academy_read_only_capture")
    def receive(msg, device):
        p, q = msg.pose.position, msg.pose.orientation
        try:
            capture.append({"schema": SCHEMA, "device": device,
                "frame_id": msg.header.frame_id,
                "time_s": msg.header.stamp.sec + msg.header.stamp.nanosec*1e-9,
                "position_xyz_m": [p.x,p.y,p.z],
                "orientation_xyzw": [q.x,q.y,q.z,q.w],
                "deadman": False, "clutch": True})
        except ValueError as exc:
            if len(rejected) < 100:
                rejected.append(str(exc))
    try:
        for topic, hand in ((args.left,"left"),(args.right,"right")):
            node.create_subscription(PoseStamped, topic,
                lambda msg, d=hand: receive(msg,d), qos_profile_sensor_data)
        end = time.monotonic()+args.seconds
        while rclpy.ok() and time.monotonic()<end:
            rclpy.spin_once(node,timeout_sec=.05)
    finally:
        node.destroy_node()
        rclpy.shutdown()
    report = capture.report()
    report["source"] = "ros2_pose_stamped_read_only"
    report["control_flags"] = "forced inactive; no physical buttons connected"
    report["rejected_examples"] = rejected
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(report["counts"]))
    if not all(report["counts"].values()):
        raise SystemExit("Incomplete dual-device capture; check topic type and QoS")

if __name__ == "__main__":
    main()
