# Kimodo without Llama

> ### The easiest way: let an AI agent install it
> **[Click here to see how ↓](#install-it-with-an-ai-agent)**

Make 3D character animations with NVIDIA's Kimodo, without access to Meta's Llama 3. **You can use it in two ways:**

| | 1. As a program on your computer | 2. Inside Unreal Engine 5.9 |
|---|---|---|
| **What you do** | run a script, or let an AI agent write one | set key poses in Sequencer and click **Generate Animation** |
| **What you get** | a web page that shows the motion, and a `.npz` file | an animation in your Unreal project |
| **Unreal needed** | no | yes, version 5.9 |
| **Installation** | [`install.ps1`](docs/INSTALL.md) | [`unreal/install.ps1`](docs/UNREAL.md) |

The two do not need each other. Install the one you want, or both.

<p align="center">
  <a href="https://achraf120.github.io/kimodo-without-llama/results/walk_jump_tired.html"><img src="results/walk_jump_tired.gif" width="560" alt="A stick figure walks, jumps with both feet, lands and walks on tired"></a><br>
  <em>Walks 5 m, jumps, walks on tired. Made without a text prompt and without Llama. Click to turn it.</em>
</p>

Run NVIDIA's motion model [Kimodo](https://github.com/nv-tlabs/kimodo) **without Meta's Llama 3**: no gated download, no Hugging Face account, about 1.25 GB of graphics memory.

Llama only turns a text prompt into numbers for Kimodo. It does not make the motion. Kimodo also takes key poses, and those need no language model. So here the prompt stays empty, and **an AI agent that can write code turns your sentence into key poses**. We used Claude. Other agents should work too, but we have not tried them.

```text
With Llama:     sentence -> Llama 3 -> 4096 numbers -> Kimodo -> motion
Without Llama:  sentence -> AI agent -> key poses   -> Kimodo -> motion
                            (4096 zeros instead of the text)
```

## See it

The scene at the top lasts 10 seconds and was made from 32 key poses. [Open it](https://achraf120.github.io/kimodo-without-llama/results/walk_jump_tired.html) to turn the figure and to change the speed.

These were the first three tests, two of them beside NVIDIA's own versions:

<a href="https://achraf120.github.io/kimodo-without-llama/results/look.html"><img src="results/look.gif" width="100%" alt="Five stick figures side by side, three orange and two blue"></a>

From left to right: nothing given · key poses · the same key poses by NVIDIA with text · a path · the same path by NVIDIA with text. [Open them](https://achraf120.github.io/kimodo-without-llama/results/look.html).

The orange clips were made here, without text. The blue clips are finished examples that come with Kimodo: NVIDIA made them, with text and Llama. Nothing in this repository uses Llama.

| Clip | Result without Llama |
|---|---|
| Nothing given | natural, but you cannot choose what happens |
| Key poses | **good**, close to NVIDIA's version |
| Only a path | poor: the feet slide and the body turns |

## Which version

Everything here uses **`Kimodo-SOMA-RP-v1.2`**, the latest version in December 2026. We began with v1.1, and v1.2 follows the key poses about twice as closely: see [the comparison](docs/HOW_IT_WORKS.md#v11-and-v12). You can still [choose v1.1](docs/USAGE.md#another-version-of-kimodo).

## Install it with an AI agent

You need an agent that can run commands on your computer, such as [Claude Code](https://claude.com/claude-code). A chat in the browser alone cannot do this.

1. Open the agent in an empty folder.
2. Copy this sentence and send it:

   ```text
   Install this for me and show me the first animation: https://github.com/Achraf120/kimodo-without-llama
   ```

3. Answer its questions: do you want it **as a program** or **inside Unreal Engine**, and may it download the files? For Unreal it also needs the path of your `.uproject` file.
4. Wait. It installs everything and tests it.
5. Then describe a movement in your own words, for example:

   ```text
   Make an animation: the character sits down slowly and holds their knees.
   ```

   The agent writes the key poses, Kimodo makes the motion, and you say what to change: "slower", "head lower".

The agent finds its instructions in [AGENTS.md](AGENTS.md). We used Claude. Other agents should work too, but we have not tried them.

## Install it yourself

Both ways need Windows. **An NVIDIA card is recommended, but not required:**

| One clip of 10 seconds, as a program | Time |
|---|---|
| NVIDIA RTX 2070 | about 14 seconds |
| only the processor (6 cores) | about 7 minutes |

AMD and Intel cards are not used; there it runs on the processor.

### 1. As a program on your computer

You also need [Git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/). In the folder of this repository:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
.\.venv\Scripts\python.exe examples\walk_jump_tired.py
```

Then open `results\walk_jump_tired.html`: a figure walks 5 m, jumps and walks on tired.

- [Installation](docs/INSTALL.md)
- [How to use it without Llama](docs/USAGE.md)

### 2. Inside Unreal Engine 5.9

Epic's own Kimodo plugin stops without access to Llama. This installer makes a changed copy of it in your project, which works without. Close the project first:

```powershell
powershell -ExecutionPolicy Bypass -File .\unreal\install.ps1 -Project "C:\MyGame\MyGame.uproject"
```

Then set key poses in Sequencer, right-click the bar of the track **Generated Animation** and choose **Generate Animation**.

- [Installation and use in Unreal](docs/UNREAL.md)

For both: [how it works](docs/HOW_IT_WORKS.md).

## Limits

- Text prompts do nothing. Style, such as "tired", works, but the agent has to put it into the poses.
- One clip is at most 10 seconds long.
- Feet slide a little. NVIDIA's foot cleanup (`motion_correction`) is not built here.
- In Unreal it needs a changed copy of Epic's plugin, made for 5.9.0 only.
- Tested on one computer only: Windows 11, RTX 2070 (8 GB), 16 GB RAM. NVIDIA lists only newer cards. The time on the processor is one full run of 407 seconds.

## Licences

The code here is under the [MIT licence](LICENSE). It contains no code of NVIDIA and no model. The installer downloads them from their owners, under their own terms. See [NOTICE.md](NOTICE.md). This project does not belong to NVIDIA or Meta.
