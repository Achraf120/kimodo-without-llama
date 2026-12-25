# For AI agents: install and use Kimodo without Llama

Your user gave you this repository and wants you to install it. This file is for you.

## Ask first

Ask in one short message, then do the rest yourself:

1. **Where will it be used?**
   - **A: as a program** (makes a web page with the motion and a `.npz` file; the simplest)
   - **B: inside Unreal Engine 5.9** (needs a project; an empty test project is safer)
2. **May you download?** A needs about 5 GB, with Kimodo's own interface about 7 GB. B needs about 4 GB.
3. For B: the path of the `.uproject` file, and whether the project is closed in Unreal.

Do not install Git, uv, Node.js or drivers without asking.

## Rules

- Never ask for a Hugging Face key, and never try to get Llama 3. It is not needed.
- Do not put Epic's plugin (`Plugins/Kimodo`), models or `third_party` on GitHub.
- Do not change files in the Unreal installation. The installer works on a copy in the project.
- Close no program of the user. If Unreal has the project open, ask the user to close it.
- Report what really happened. If a check fails, say so and show the message.

## Before you start

Windows is needed; nothing else has been tested. An NVIDIA card is recommended. Without one, or with an AMD or Intel card, A runs on the processor: about 7 minutes instead of 14 seconds for one clip of 10 seconds. Tell the user this before you install, and make one version of a scene instead of four. B has not been tested without a card. Check:

```powershell
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
git --version
uv --version
```

`uv` is only needed for A. With a card, about 1.3 GB of its memory must be free.

## A: as a program

```powershell
git clone https://github.com/Achraf120/kimodo-without-llama.git
cd kimodo-without-llama
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

This took about 6 minutes with the interface, on a fast connection with PyTorch already in the cache. Run it in the background with a long time limit. It can be started again after an interruption. Add `-Interface` only if the user wants Kimodo's own interface; it needs Node.js and Git LFS.

It worked if the last lines name the graphics card and `Installed.` Then test it:

```powershell
.\.venv\Scripts\python.exe examples\walk_jump_tired.py
```

It has to end with `Done with try ...`. Open `results\walk_jump_tired.html` for the user.

## B: inside Unreal Engine 5.9

```powershell
powershell -ExecutionPolicy Bypass -File .\unreal\install.ps1 -Project "C:\MyGame\MyGame.uproject"
```

It has to end with `Ready:`. It stops without changing anything if the plugin is another version than expected.

Then tell the user:

- The first start of the project installs about 3 GB and takes about 10 minutes. Unreal looks frozen meanwhile.
- How to make an animation: [docs/UNREAL.md](docs/UNREAL.md#make-an-animation).

If they get the message about the Hugging Face token, the project still uses Epic's original plugin: check that `Plugins\Kimodo\Content\Python\kimodo\kimodo_without_llama.py` exists, and let them restart Unreal.

## After the installation: make motions

Now you do the work of Llama. The user describes a scene, and you turn it into key poses.

1. Read [docs/USAGE.md](docs/USAGE.md) and [examples/walk_jump_tired.py](examples/walk_jump_tired.py), and use that example as a pattern for a new file in `examples/`.
2. Write a pose for every moment that matters. Put style into the poses: "tired" is a bent back, a hanging head and slow steps. The prompt stays `""`.
3. Make about four versions with different seeds, and print numbers: distance from the poses, sliding feet, height of the jump. Keep the best.
4. Look at the result yourself, for example as still pictures, before you say that it is good.
5. Show the page from `save_page()` to the user and ask what to change.

One clip has at most 300 frames at 30 per second. A path without poses gives bad results.
