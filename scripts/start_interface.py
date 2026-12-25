"""Opens Kimodo's own interface without Llama, on this computer only: http://127.0.0.1:7860"""
import os
import pathlib
import shutil

from common import ROOT

os.environ.update(SERVER_NAME="127.0.0.1", SERVER_PORT="7860", kimodo_EMBED_CACHE_DIR=str(ROOT / "cache" / "no_text"))
import soma.assets
import torch

# The body comes from the copy of SOMA-X in third_party and is not downloaded again.
soma.assets.get_assets_dir = lambda *a, **k: ROOT / "third_party" / "soma" / "assets"
from kimodo.demo import app, config, ui

MODEL = "kimodo-soma-rp-v1.2"


class NoText:
    """Stands where Llama would be. Every text counts as empty."""
    def to(self, device=None, dtype=None):
        return self

    def __call__(self, texts):
        texts = [texts] if isinstance(texts, str) else list(texts)
        print("Note: without Llama the words are ignored:", [t[:40] for t in texts if t.strip()][:3], flush=True)
        return torch.zeros(len(texts), 1, 4096), [1] * len(texts)


ui.INIT_POSTPROCESSING = False  # The foot cleanup needs a C++ part that is not built here.
app.DEFAULT_PROMPT = "(text is ignored)"
examples = pathlib.Path(config.MODEL_EXAMPLES_DIRS[MODEL])
if not examples.exists() or not any(examples.iterdir()):
    shutil.copytree(config.MODEL_EXAMPLES_DIRS["kimodo-soma-rp"], examples, dirs_exist_ok=True)


class Demo(app.Demo):
    def load_model(self, name):
        self._text_encoder = self._text_encoder or NoText()
        return super().load_model(name)


demo = Demo(default_model_name=MODEL)
print("INTERFACE READY  http://127.0.0.1:7860   (Ctrl+C here stops it)", flush=True)
demo.run()
