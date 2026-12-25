"""Loads Kimodo without Llama. Everything stays inside the folder of this repository."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIMODO = ROOT / "third_party" / "kimodo"
MODEL = os.environ.get("KIMODO_MODEL", "Kimodo-SOMA-RP-v1.2")
EXAMPLES = KIMODO / "kimodo/assets/demo/examples/kimodo-soma-rp"
RESULTS = ROOT / "results"

if not KIMODO.exists():
    sys.exit("Kimodo is not installed yet. Run install.ps1 first, see docs/INSTALL.md")
os.environ.update(CHECKPOINT_DIR=str(ROOT / "models"), HF_HUB_OFFLINE="1", HF_HOME=str(ROOT / "cache" / "hf"))
sys.path.insert(0, str(KIMODO))

import torch  # noqa: E402


class NoText(torch.nn.Module):
    """Stands where Llama 3 would be. Kimodo itself sets the numbers of an empty prompt to zero, so this does the same."""

    def forward(self, texts):
        if any(t.strip() for t in texts):
            raise ValueError("Without Llama the prompt must stay empty. Use key poses to describe the motion.")
        return torch.zeros(len(texts), 1, 4096), [1] * len(texts)


def load():
    """The model and the device it runs on."""
    from kimodo.model.load_model import load_model

    if not (ROOT / "models" / MODEL / "model.safetensors").exists():
        sys.exit("The model is missing. Run scripts/download_model.py first, see docs/INSTALL.md")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Runs on", torch.cuda.get_device_name(0) if device == "cuda" else "the processor (slow)", flush=True)
    return load_model(MODEL, device=device, text_encoder=NoText()), device


def save_page(clips, file, heading):
    """Writes a web page that plays the clips as moving stick figures. A clip has a title, parents and joints."""
    page = (ROOT / "scripts" / "viewer.html").read_text(encoding="utf-8")
    page = page.replace("Kimodo without Llama", heading).replace("/*DATA*/null", json.dumps({"clips": clips}))
    file.write_text(page, encoding="utf-8")
