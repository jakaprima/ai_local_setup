import os, sys, shutil
import huggingface_hub, transformers, datasets
from huggingface_hub import whoami, constants

print("Python       :", sys.version.split()[0], "| venv:", sys.prefix)
print("hub          :", huggingface_hub.__version__)
print("transformers :", transformers.__version__)
print("datasets     :", datasets.__version__)
print("HF_HOME      :", os.environ.get("HF_HOME", "(default)"))
print("Cache hub    :", constants.HF_HUB_CACHE)

total, used, free = shutil.disk_usage("C:\\")
print(f"Disk C: free : {free/1e9:.1f} GB")

try:
    print("Login sebagai:", whoami()["name"], "✅")
except Exception as e:
    print("Belum login ❌ ->", e)
