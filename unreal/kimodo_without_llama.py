"""Lets Epic's Kimodo plugin (Unreal Engine 5.9) work without Llama 3.

install.ps1 copies this file into the project's own copy of the plugin and adds two lines at the end of its
kimodo_generate.py that call apply(). Every text then counts as empty: key poses, hands, feet and paths guide
the motion. Nothing gated is used, so no Hugging Face key is needed.
"""
import os
from pathlib import Path

import torch

MODEL, KEY = "Kimodo-SOMA-RP-v1.2", "kimodo-soma-rp-v1.2"
REVISION = "0e3c89024d896064b6851201373f7834784a386b"  # The files that were tested
MODELS = Path(__file__).resolve().parents[3] / "Models"  # In the project's copy of the plugin


class NoText(torch.nn.Module):
    """Stands where Llama would be. Kimodo itself sets the numbers of an empty text to zero."""

    def forward(self, texts):
        texts = [texts] if isinstance(texts, str) else list(texts)
        said = [t for t in texts if t.strip()]
        if said:
            print(f"[Kimodo] Without Llama this text is ignored: {said[0][:60]}", flush=True)
        return torch.zeros(len(texts), 1, 4096), [1] * len(texts)


def model_folder():
    """The folder with the model. It is downloaded once (1.1 GB). CHECKPOINT_DIR names another place."""
    folder = Path(os.environ.setdefault("CHECKPOINT_DIR", str(MODELS))) / MODEL
    if not (folder / "model.safetensors").exists():
        from huggingface_hub import snapshot_download

        print(f"[Kimodo] Downloading {MODEL} (1.1 GB) to {folder}", flush=True)
        snapshot_download("nvidia/" + MODEL, revision=REVISION, local_dir=folder, token=False)
    return folder


def apply(plugin):
    """Takes the names of kimodo_generate.py and replaces what has to do with Llama."""
    from kimodo.model import registry

    if KEY not in registry.MODEL_NAMES:  # The plugin of 5.9 only knows versions up to v1.1.
        info = registry._parse_repo_id("nvidia/" + MODEL)
        info.short_key = KEY
        registry.MODEL_INFOS.append(info)
        registry.MODEL_NAMES[KEY] = "nvidia/" + MODEL
        registry.AVAILABLE_MODELS.append(KEY)

    def load(device, text_encoder_fp32, progress_cb, *_, **__):
        print(f"[Kimodo] Without Llama, model {model_folder()}", flush=True)
        model = plugin["kimodo"].load_model(modelname=KEY, device=device, text_encoder=NoText())
        if progress_cb is not None:
            progress_cb(1.0)
        return model

    plugin["_check_huggingface_token"] = lambda: (plugin["KIMODO_GENERATE_SUCCESS"], "")
    plugin["_needs_weight_download"] = lambda: False
    plugin["_kimodo_checkpoint_cached"] = lambda: True
    plugin["_load_model_with_progress"] = load
    plugin["_install_cached_text_encoder"] = lambda *a, **k: None
