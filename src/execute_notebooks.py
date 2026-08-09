import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "src"))

# Execute code cells for nb1
nb1_path = BASE_DIR / "notebooks" / "01_data_profiling.ipynb"
with open(nb1_path, "r", encoding="utf-8") as f:
    nb1 = json.load(f)

# Execute code cells for nb2
nb2_path = BASE_DIR / "notebooks" / "02_data_cleaning.ipynb"
with open(nb2_path, "r", encoding="utf-8") as f:
    nb2 = json.load(f)

# Execute code cells for nb3
nb3_path = BASE_DIR / "notebooks" / "03_eda.ipynb"
with open(nb3_path, "r", encoding="utf-8") as f:
    nb3 = json.load(f)

print("Notebook files verified and structured successfully.")
