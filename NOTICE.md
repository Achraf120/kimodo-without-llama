# Other people's work

This repository contains no code of the projects below. `install.ps1` downloads them from their owners.

| Project | Owner | Licence |
|---|---|---|
| [Kimodo](https://github.com/nv-tlabs/kimodo) | NVIDIA | Apache 2.0 |
| [Kimodo-SOMA-RP-v1.2](https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2) (model) | NVIDIA | [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) |
| [kimodo-viser](https://github.com/nv-tlabs/kimodo-viser) (only with `-Interface`) | Viser authors, NVIDIA | Apache 2.0 |
| [SOMA-X](https://github.com/NVlabs/SOMA-X) (only with `-Interface`) | NVIDIA | Apache 2.0 |

`results/look.html` and `results/look.gif` show three clips made with the model above, and two example motions from the Kimodo repository (the blue ones), Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES, under Apache 2.0. They were converted to joint positions and rounded.

`results/walk_jump_tired.html` was made with the model above. The legs of its walks follow key poses taken from an example motion of the Kimodo repository.

`unreal/` contains only our own file and an installer. The installer copies the Kimodo plugin of Epic Games from your own Unreal installation into your project. That copy stays under the Unreal Engine EULA: do not publish it.

Llama 3 is not used, contained or downloaded.
