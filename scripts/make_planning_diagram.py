"""Generate a reproducible 2-D *schematic* of the solved Lab 03 plan.

Not a MuJoCo camera render. The kinematic poses are computed from the actual
planner and the same link lengths used by the MJCF model.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
from physical_ai_lab.planning import plan_joint_path, DEFAULT_OBSTACLE
from physical_ai_lab.kinematics import LINKS, forward


def build(out: Path):
    plan = plan_joint_path(np.array([-.65,1.35]), np.array([.45,.35]))
    if not plan.success:
        raise RuntimeError(plan.reason)
    fig, axs = plt.subplots(1,3,figsize=(13.8,4.65),dpi=150)
    fig.patch.set_facecolor('#f7fafc')
    snaps = [plan.path[0],plan.path[len(plan.path)//2],plan.path[-1]]
    titles = ['01  Initial configuration','02  Route around obstacle','03  Target reached']
    for ax,q,title in zip(axs,snaps,titles):
        ax.set_facecolor('#ffffff')
        for p in plan.path:
            elbow = np.array([LINKS[0]*np.cos(p[0]), LINKS[0]*np.sin(p[0])])
            tip=forward(p)
            ax.plot([0,elbow[0],tip[0]], [0,elbow[1],tip[1]], color='#71b5c8',alpha=.14,lw=5)
        elbow = np.array([LINKS[0]*np.cos(q[0]), LINKS[0]*np.sin(q[0])])
        tip=forward(q)
        ax.add_patch(Circle((DEFAULT_OBSTACLE.x,DEFAULT_OBSTACLE.y),DEFAULT_OBSTACLE.radius,color='#d95d48',alpha=.84))
        ax.add_patch(Circle((DEFAULT_OBSTACLE.x,DEFAULT_OBSTACLE.y),DEFAULT_OBSTACLE.radius+.04,fill=False,linestyle='--',color='#d95d48',lw=1.4))
        ax.plot([0,elbow[0]], [0,elbow[1]], color='#27496d',lw=11,solid_capstyle='round')
        ax.plot([elbow[0],tip[0]], [elbow[1],tip[1]], color='#429cb4',lw=8,solid_capstyle='round')
        ax.scatter([0,elbow[0]],[0,elbow[1]],color='#193f62',s=75,zorder=5)
        ax.scatter([tip[0]],[tip[1]],color='#1a946f',s=90,zorder=5)
        ax.scatter([.45],[.35],color='#e6a84c',marker='*',s=200,zorder=6)
        ax.set_xlim(-.13,.77);ax.set_ylim(-.54,.59);ax.set_aspect('equal');ax.grid(color='#dce8f0',alpha=.7)
        ax.set_title(title,color='#223b57',loc='left',fontsize=12,weight='semibold',pad=15)
        ax.set_xlabel('X (m)',fontsize=9);ax.set_ylabel('Y (m)',fontsize=9)
    fig.text(.03,.975,'LAB 03  ·  COLLISION-AWARE MOTION PLANNING',color='#275781',weight='bold',fontsize=13,va='top')
    fig.text(.03,.02,'Computed from the Academy’s planar kinematic model; schematic, not a MuJoCo renderer screenshot.',color='#63768a',fontsize=9)
    fig.subplots_adjust(left=.05,right=.98,top=.79,bottom=.14,wspace=.28)
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,facecolor=fig.get_facecolor())
    plt.close(fig)
    return out


if __name__=='__main__':
    print(build(Path('assets/lab03-planning-preview.png')))
