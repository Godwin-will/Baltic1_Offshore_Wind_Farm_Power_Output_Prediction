import sys, yaml, pathlib
print("Python:", sys.version.split()[0])
print("NumPy OK")
import numpy as np
print("Pandas OK")
import pandas as pd

cfg_path = pathlib.Path("configs/base.yaml")
with cfg_path.open("r") as f:
    cfg = yaml.safe_load(f)
print("Config loaded:", cfg["site"]["name"], cfg["site"]["lat"], cfg["site"]["lon"])
print("All good ✅")
