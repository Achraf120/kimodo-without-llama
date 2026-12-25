# Kimodo inside Unreal Engine 5.9, without Llama

This is way 2. To use Kimodo as a program without Unreal, see [INSTALL.md](INSTALL.md).

Epic's Kimodo plugin always asks for access to Llama 3, even if you only use key poses. Without access it stops:

> Your Hugging Face token does not have access to the gated text encoder repo.

This part of the repository gives your project its own copy of the plugin that needs no Llama.

- The copy is made from **your own** Unreal installation. This repository contains no code of Epic.
- Your Unreal installation is not changed, and other projects are not either.
- You do not need `install.ps1` from the main folder for this.

## What you need

- Windows and Unreal Engine 5.9.0 with the Kimodo plugin (it is included)
- an NVIDIA card is recommended; tested on an RTX 2070 with 8 GB, and 16 GB of memory. The plugin also has a setting for the processor, **Model Placement** in Editor Preferences → Plugins → Kimodo, which we have not tested
- about 10 GB of free space in the project

Try it in an empty project first. The plugin is experimental.

## Install

1. Close the project in Unreal.
2. Run this in the folder of this repository, with your own project:

```powershell
powershell -ExecutionPolicy Bypass -File .\unreal\install.ps1 -Project "C:\MyGame\MyGame.uproject"
```

3. Open the project. The first time, Unreal installs about 3 GB of Python packages. That took 10 minutes here, and Unreal looks frozen meanwhile.

## Make an animation

1. Create a **Level Sequence** and open it. Sequencer appears.
2. In the toolbar of Sequencer, open the menu **AnimGenOffline** and choose **Add Character**. Kimodo is the default generator.
3. Set full body key poses on the track **Generated Animation**. Give more poses than you think: without text, Kimodo invents what happens between them.
4. Right-click the coloured bar of the track **Generated Animation** and choose **Generate Animation**.
5. Wait for "Animation generated successfully". The first time, it also downloads the model `Kimodo-SOMA-RP-v1.2` (1.1 GB) into `Plugins\Kimodo\Models`. No account is needed.
6. **Export Animation** in the same menu makes a normal animation that your game can use. The game itself does not need Kimodo.

Texts are ignored. For how to choose poses, see [USAGE.md](USAGE.md#poses-that-work).

## With an AI agent

The plugin can be controlled with Python, so an agent can set the poses. Epic's guide for this is in your Unreal installation: `Engine\Plugins\Experimental\Animation\AnimGenOffline\Content\Python\animgenoffline_toolset\AnimGenOfflinePythonGuide.md`.

## Problems

| What you see | What to do |
|---|---|
| The message about the Hugging Face token | Unreal uses Epic's original. Check that the folder `Plugins\Kimodo` is in your project, then restart Unreal |
| `Nothing to generate!` | The button in the toolbar skips finished animations. Use the right-click menu |
| `This version of the plugin is different` | Epic changed the plugin. This was made for 5.9.0 |
| Out of memory | Close other programs. Unreal and Kimodo run at the same time |

## Remove it

Close Unreal and delete `Plugins\Kimodo` in your project. The project then uses Epic's original again.

## What was changed

Epic's files get one addition: two lines at the end of `kimodo_generate.py` that load [`kimodo_without_llama.py`](../unreal/kimodo_without_llama.py). That file

1. gives Kimodo zeros where Llama's numbers would be, as Kimodo itself does with an empty text
2. skips the check for Llama access, because Llama is not downloaded or used
3. loads v1.2 of the model; Epic's plugin uses v1.1

## What was tested

In Unreal Engine 5.9.0, in an empty project, on one computer:

| | Result |
|---|---|
| Epic's original, without access to Llama | stops with the message above |
| With this change | makes the animation; the first one took 97 seconds |

Both were also tried by hand in the Unreal window, with the same results. `unreal/install.ps1` was run on a new project; there the model loaded and made a motion with the Python of the plugin, but that project was not opened in Unreal.

The test had four key poses: stand, crouch, arms up, stand. All were reached, and the standing feet moved 0.06 m/s. Between the poses Kimodo added an extra crouch by itself.

Do not publish your `Plugins\Kimodo` folder: apart from the small file it is Epic's code.
