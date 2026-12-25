"""Walks 5 m, jumps, then walks on tired. Only key poses tell Kimodo what to do.

An AI agent wrote these poses from the sentence above. Its second walk shows how style works without text: slower, bent back, hanging head.
Use this file as a pattern for your own scenes.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import EXAMPLES, RESULTS, load, save_page

import numpy as np
import torch
from kimodo.constraints import FullBodyConstraintSet
from kimodo.motion_rep.feature_utils import compute_heading_angle
from kimodo.skeleton import SOMASkeleton77
from kimodo.tools import seed_everything

FPS, FRAMES = 30, 300


model, device = load()
skel = model.skeleton
names = skel.bone_order_names
at = {n: i for i, n in enumerate(names)}
parents = [int(p) for p in skel.joint_parents]


def about(axis, degrees):
    a = np.radians(degrees); c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]] if axis == "x" else [[c, 0, s], [0, 1, 0], [-s, 0, c]])


def family(joint):
    found = [at[joint]]
    for i, p in enumerate(parents):
        if p in found:
            found.append(i)
    return found


def bend(rots, **angles):
    """Turns a joint with everything below it about the axis from side to side. More than 0 leans forward."""
    rots = rots.copy()
    for joint, degrees in angles.items():
        rots[family(joint)] = about("x", degrees) @ rots[family(joint)]
    return rots


def place(rots, root):
    """Positions of all joints for turns in the world."""
    g = torch.tensor(rots[None], dtype=torch.float32, device=device)
    _, joints, _ = skel.fk(skel.global_rots_to_local_rots(g), torch.tensor(np.array(root)[None], dtype=torch.float32, device=device))
    return joints[0].cpu().numpy()


FEET = [at[n] for n in ("LeftFoot", "LeftToeBase", "RightFoot", "RightToeBase")]
walk = np.load(EXAMPLES / "05_root_path/motion.npz")
heading = compute_heading_angle(torch.tensor(walk["posed_joints"]), skel).numpy()
hips = walk["posed_joints"][:, 0]
way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hips[:, [0, 2]], axis=0), axis=1))]
straight = np.stack([about("y", -np.degrees(h)) @ r for h, r in zip(heading, walk["global_rot_mats"])])
still = np.load(EXAMPLES / "03_full_body_keyframes/motion.npz")
h0 = float(compute_heading_angle(torch.tensor(still["posed_joints"][:1]), skel)[0])
stand = about("y", -np.degrees(h0)) @ still["global_rot_mats"][0]

keys = {}


def key(frame, rots, z=None, feet=None, toes=0.025):
    """A pose at a frame. The body stands at z, or its feet do. Toes is the height of its lowest joint."""
    J = place(rots, (0, 1, 0))
    if feet is not None:
        z = feet - J[FEET, 2].mean()
    root = (0, 1 + toes - J[FEET, 1].min(), z)
    keys[frame] = (place(rots, root), rots)


# 1. Five metres of normal walking
first = 20
for frame in range(0, 121, 8):
    k = first + frame
    key(frame, straight[k], z=(way[k] - way[first]) * 5.0 / (way[first + 120] - way[first]))
# 2. The jump, from both feet to both feet
legs = lambda thigh, shin, foot: {f"{s}{n}": v for s in ("Left", "Right") for n, v in (("Leg", thigh), ("Shin", shin - thigh), ("Foot", foot - shin))}
arms = lambda a: {"LeftArm": a, "RightArm": a}
key(138, bend(stand, Spine1=35, Neck1=-15, **legs(-55, 38, 0), **arms(20)), feet=5.45)
key(146, bend(stand, Spine1=8, **legs(4, 6, 42), **arms(-110)), feet=5.50)
key(153, bend(stand, Spine1=10, **legs(-38, 42, 30), **arms(-120)), z=5.95, toes=0.42)
key(160, bend(stand, Spine1=14, **legs(-24, 8, 0), **arms(-70)), feet=6.45)
key(166, bend(stand, Spine1=38, Neck1=-10, **legs(-62, 38, 0), **arms(-60)), feet=6.45)
# 3. Out of breath: bent over, head and arms hang
key(186, bend(stand, Spine1=32, Neck1=18, **legs(-22, 14, 0), **arms(-34)), feet=6.45)
key(198, bend(stand, Spine1=26, Neck1=20, **legs(-14, 8, 0), **arms(-28)), feet=6.45)
# 4. The same walk, but slow, with a bent back and a hanging head
begin, slow, start = 150, 0.56, 6.42
for frame in range(212, FRAMES, 10):
    k = begin + int(round((frame - 208) * slow))
    key(frame, bend(straight[k], Spine1=20, Neck1=24, LeftArm=-18, RightArm=-18), z=start + 0.10 + (way[k] - way[begin]) * 0.95)

order = sorted(keys)
goal = np.stack([keys[f][0] for f in order])
guide = [FullBodyConstraintSet(skel, torch.tensor(order, device=device), torch.tensor(goal, dtype=torch.float32, device=device),
                               torch.tensor(np.stack([keys[f][1] for f in order]), dtype=torch.float32, device=device))]
full = SOMASkeleton77()
fat = [full.bone_order_names.index(n) for n in names]
down = [full.bone_order_names.index(n) for n in ("LeftToeBase", "RightToeBase")]
best = None
for seed in (1, 2, 3, 4):
    seed_everything(seed)
    began = time.time()
    out = model("", FRAMES, num_denoising_steps=100, constraint_lst=guide, cfg_weight=[1.0, 2.5], return_numpy=True, progress_bar=lambda x: x)
    J = np.asarray(out["posed_joints"]).reshape(-1, 77, 3)
    slide = np.linalg.norm(np.diff(J[:, down][..., [0, 2]], axis=0), axis=-1) * FPS
    touch = J[1:, down, 1] < 0.045
    off = np.linalg.norm(J[order][:, fat] - goal, axis=-1).mean()
    skid = slide[touch].mean()
    print(f"Try {seed}: {time.time() - began:.0f} s, misses the poses by {off * 100:.1f} cm, feet slide {skid:.2f} m/s, hips up to {J[125:175, 0, 1].max():.2f} m, "
          f"feet leave the ground by {J[140:165][:, down, 1].min(axis=1).max():.2f} m, z at 4 s {J[120, 0, 2]:.2f} m, end {J[-1, 0, 2]:.2f} m", flush=True)
    if best is None or skid + 4 * off < best[0]:
        best = (skid + 4 * off, seed, J, out)
_, seed, J, out = best
RESULTS.mkdir(exist_ok=True)
np.savez(RESULTS / "walk_jump_tired.npz", **{k: np.asarray(v) for k, v in out.items()})
save_page([{"parents": [int(p) for p in full.joint_parents], "title": "Walks 5 m, jumps, walks on tired", "joints": np.round(J, 3).tolist()}],
          RESULTS / "walk_jump_tired.html", "Walk, jump, tired")
print("Done with try", seed, "- open", RESULTS / "walk_jump_tired.html")
