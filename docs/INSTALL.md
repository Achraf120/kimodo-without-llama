# Installation as a program on your computer

This is way 1. For Unreal Engine 5.9 you do not need this page: see [UNREAL.md](UNREAL.md).

Everything goes into this folder. To remove it, delete the folder.

## What you need

| | |
|---|---|
| Windows 10 or 11 | tested on Windows 11 |
| NVIDIA graphics card | recommended, not required. About 1.25 GB of its memory is used; tested on an RTX 2070. Without one, a clip of 10 seconds takes about 7 minutes instead of 14 seconds |
| Free disk space | about 10 GB, with the interface about 14 GB |
| [Git](https://git-scm.com) | gets NVIDIA's code |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | installs Python and the packages |
| [Node.js](https://nodejs.org) 22 and [Git LFS](https://git-lfs.com) | only for Kimodo's own interface |

You do **not** need a Hugging Face account, a key or access to Llama.

## Install

```powershell
git clone https://github.com/Achraf120/kimodo-without-llama.git
cd kimodo-without-llama
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

It does this:

1. gets NVIDIA's code, at the version that was tested, into `third_party`
2. makes a private Python 3.13 in `.venv`, with PyTorch (2.4 GB)
3. downloads the model `Kimodo-SOMA-RP-v1.2` (1.1 GB) into `models`

With Kimodo's own interface:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Interface
```

You can run the installer again at any time. It goes on where it stopped.

## Check it

```powershell
.\.venv\Scripts\python.exe examples\first_test.py
```

It makes three clips and writes `results\first_test.html`. Each clip took 8 to 14 seconds on an RTX 2070.

## Problems

| Message | What to do |
|---|---|
| `Missing: uv` | Install uv, then open a new terminal |
| `Graphics card: none found` | Update the NVIDIA driver. Without an NVIDIA card this is normal: it runs on the processor, but slowly |
| `Kimodo is not installed yet` | Run `install.ps1` |
| `Without Llama the prompt must stay empty` | Describe the motion with key poses, see [USAGE.md](USAGE.md) |
| `Motion correction is required` | In the interface, switch Post Processing off |

## Linux

Not tested. The steps in `install.ps1` are short and can be done by hand; the Python scripts use no Windows paths.
