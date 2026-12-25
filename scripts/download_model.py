"""Downloads the model (1.1 GB) from Hugging Face into models/. No account and no key.

It takes Kimodo-SOMA-RP-v1.2, or the version that is named in KIMODO_MODEL.
"""
import os
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("KIMODO_MODEL", "Kimodo-SOMA-RP-v1.2")
# Exactly the files that were tested. Other versions come as they are today.
TESTED = {"Kimodo-SOMA-RP-v1.1": "6c9233af1180b8151e3c4703477104af5dce9dd5",
          "Kimodo-SOMA-RP-v1.2": "0e3c89024d896064b6851201373f7834784a386b"}
path = snapshot_download(f"nvidia/{MODEL}", revision=TESTED.get(MODEL), local_dir=ROOT / "models" / MODEL, token=False)
print("Model ready:", path)
