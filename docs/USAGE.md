# How to use it without Llama

## With an AI agent

1. Open this folder in an agent that can write files and run commands.
2. Give it a task such as this one:

```text
Read docs/USAGE.md and examples/walk_jump_tired.py.
Make a new script in examples/ for this scene: "sits down slowly and holds their knees".
Turn the scene into key poses, make four versions, and check them with numbers:
do the feet slide, does it follow the poses, does it touch the ground?
Improve the poses if needed, then save a page with save_page() and tell me its name.
```

3. Open the page in `results`, and say what to change: "slower", "head lower", "a higher jump".

The agent does the work of Llama: it understands the sentence. Kimodo fills in the motion between the poses.

## By hand

Copy `examples/walk_jump_tired.py` and change its key poses.

```python
key(138, bend(stand, Spine1=35, **legs(-55, 38, 0), **arms(20)), feet=5.45)
```

- `138` is the frame. There are 30 in a second and at most 300 in a clip.
- `bend` turns a joint and everything below it, in degrees. More than 0 leans it forward; for a leg or arm that hangs down, this moves its end back.
- `legs(thigh, shin, foot)` and `arms(angle)` turn both sides at once.
- `feet=5.45` puts the feet at 5.45 m along the way. `z=` does the same for the hips.
- `toes=0.42` lifts the lowest joint to 42 cm, for a jump.

Directions: x is to the side, y is up, z is forward. Lengths are metres.

### Poses that work

- Give the moments that matter: crouch, take-off, top, landing.
- Keep a foot in one place while it stands. The model follows the poses and slides if they do.
- For walking, take the legs from a real walk and change only the upper body. The example does this with a clip of NVIDIA.
- Do not give only a path. The model then does not know that it should walk.
- Make several versions with other seeds and keep the best.

## Your own script from zero

```python
import sys; sys.path.insert(0, "scripts")
from common import load
import torch
from kimodo.constraints import FullBodyConstraintSet

model, device = load()                      # without Llama, v1.2 unless you choose another
guide = [FullBodyConstraintSet(model.skeleton, frames, positions, rotations)]
out = model("", 300, num_denoising_steps=100, constraint_lst=guide,
            cfg_weight=[1.0, 2.5], return_numpy=True)
```

The prompt is always `""`. `positions` is `[keys, 30, 3]` and `rotations` is `[keys, 30, 3, 3]`, both in the world. The second number of `cfg_weight` says how strongly the poses count.

`out` holds `posed_joints`, `global_rot_mats`, `local_rot_mats`, `root_positions` and `foot_contacts` for 77 joints. The examples save it as `.npz`.

## Another version of Kimodo

We use v1.2. For v1.1, name it, download it once (1.1 GB) and run your script in the same terminal:

```powershell
$env:KIMODO_MODEL = "Kimodo-SOMA-RP-v1.1"
.\.venv\Scripts\python.exe scripts\download_model.py
.\.venv\Scripts\python.exe examples\walk_jump_tired.py
```

Both examples ran with both versions. Versions after v1.2 may need newer code from NVIDIA. For the way back, close the terminal. The interface below always uses v1.2.

## Kimodo's own interface

Install it with `install.ps1 -Interface`, then:

```powershell
.\.venv\Scripts\python.exe scripts\start_interface.py
```

Open `http://127.0.0.1:7860`. Only this computer can reach it. Ctrl+C stops it.

1. Click **Generate** once.
2. Click in the row **Full-Body** of the timeline to save the pose of that moment.
3. Use **Constraints** and **Enter Editing Mode** to change a pose.
4. Click **Generate** again.

Words in the prompt are ignored. Leave Post Processing off, and stay on v1.2.
