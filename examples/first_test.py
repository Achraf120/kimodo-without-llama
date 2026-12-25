"""Makes three clips without Llama: with nothing, with key poses and with a path. Two of them are shown beside
NVIDIA's own versions, which were made with a text prompt."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import EXAMPLES, RESULTS, load, save_page

import numpy as np
import torch
from kimodo.constraints import load_constraints_lst
from kimodo.skeleton import SOMASkeleton30, SOMASkeleton77
from kimodo.tools import seed_everything


model, device = load()
tests = [("Nothing given", None, 4.0, 42), ("Key poses", "03_full_body_keyframes", 5.0, 43), ("A path", "05_root_path", 10.0, 42)]
RESULTS.mkdir(exist_ok=True)
bones = {77: [int(p) for p in SOMASkeleton77().joint_parents], 30: [int(p) for p in SOMASkeleton30().joint_parents]}
clips = []
for title, example, seconds, seed in tests:
    seed_everything(seed)
    guide = load_constraints_lst(str(EXAMPLES / example / "constraints.json"), model.skeleton) if example else []
    began = time.time()
    result = model("", int(seconds * 30), num_denoising_steps=100, constraint_lst=guide, cfg_weight=[2.0, 2.0], return_numpy=True)
    took = time.time() - began
    joints = np.asarray(result["posed_joints"]).reshape(-1, 77, 3)
    np.savez(RESULTS / f"{title.replace(' ', '_')}.npz", **{k: np.asarray(v) for k, v in result.items()})
    print(f"{title}: {len(joints) / 30:.1f} s of animation in {took:.1f} s; the body travels {np.linalg.norm(joints[-1, 0, [0, 2]] - joints[0, 0, [0, 2]]):.2f} m; "
          f"hips {joints[:, 0, 1].min():.2f} to {joints[:, 0, 1].max():.2f} m high; all numbers valid: {bool(np.isfinite(joints).all())}", flush=True)
    clips.append({"parents": bones[77], "title": title + ", without text", "joints": np.round(joints, 3).tolist()})
    if example:
        told = json.loads((EXAMPLES / example / "meta.json").read_text())
        theirs = np.load(EXAMPLES / example / "motion.npz")["posed_joints"]
        theirs = theirs.reshape(-1, theirs.shape[-2], 3)
        clips.append({"parents": bones[theirs.shape[1]], "title": f"NVIDIA's own, with the text: {told['text']}", "joints": np.round(theirs, 3).tolist()})
if device == "cuda":
    print(f"Most graphics memory used: {torch.cuda.max_memory_allocated() / 1e9:.2f} GB", flush=True)
save_page(clips, RESULTS / "first_test.html", "Kimodo v1.2 without Llama")
print("Done. Open", RESULTS / "first_test.html")
