"""
Module: render_notebook_plots.py
Description: Executes code cells inside Jupyter Notebooks, intercepts Matplotlib/Seaborn
plots, converts them to Base64 PNG images, and embeds them directly into cell display_data.
"""

import json
from pathlib import Path
import io
import base64
import sys
import contextlib

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server rendering
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
sys.path.append(str(BASE_DIR / "src"))

notebook_files = [
    "01_data_profiling.ipynb",
    "02_data_cleaning.ipynb",
    "03_feature_engineering.ipynb",
    "04_eda.ipynb"
]

def execute_and_embed_plots(nb_path):
    print(f"\n--- Rendering & Embedding Plots for: {nb_path.name} ---")
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    # Context setup
    exec_globals = {
        "__name__": "__main__",
        "Path": Path,
        "pd": pd,
        "np": np,
        "plt": plt
    }

    exec_count = 1
    for cell in nb_data.get("cells", []):
        if cell.get("cell_type") == "code":
            source_code = "".join(cell.get("source", []))
            if not source_code.strip():
                continue

            cell["execution_count"] = exec_count
            cell["outputs"] = []

            # Custom show interceptor to capture PNG base64
            captured_pngs = []
            
            def custom_show(*args, **kwargs):
                fig = plt.gcf()
                if fig:
                    buf = io.BytesIO()
                    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
                    buf.seek(0)
                    b64_str = base64.b64encode(buf.read()).decode('utf-8')
                    captured_pngs.append(b64_str)
                    plt.close(fig)

            # Override plt.show in exec environment
            exec_globals["plt"].show = custom_show
            stdout_buffer = io.StringIO()

            try:
                with contextlib.redirect_stdout(stdout_buffer):
                    tree = compile(source_code, f"<cell-{exec_count}>", "exec")
                    exec(tree, exec_globals)
                    
                    # Capture return object if last line expression
                    lines = [line.strip() for line in source_code.strip().split("\n") if line.strip() and not line.strip().startswith("#")]
                    if lines:
                        last_line = lines[-1]
                        if not (last_line.startswith("import") or last_line.startswith("from") or "=" in last_line or last_line.startswith("print") or last_line.startswith("plt.") or last_line.startswith("assert")):
                            try:
                                result_obj = eval(last_line, exec_globals)
                                if isinstance(result_obj, pd.DataFrame):
                                    cell["outputs"].append({
                                        "data": {
                                            "text/html": [result_obj.to_html()],
                                            "text/plain": [result_obj.to_string()]
                                        },
                                        "execution_count": exec_count,
                                        "metadata": {},
                                        "output_type": "execute_result"
                                    })
                            except Exception:
                                pass
            except Exception as err:
                print(f"Cell execution notice #{exec_count}: {err}")

            # Embed stdout stream
            stdout_str = stdout_buffer.getvalue()
            if stdout_str:
                cell["outputs"].append({
                    "name": "stdout",
                    "output_type": "stream",
                    "text": stdout_str.splitlines(keepends=True)
                })

            # Embed PNG Base64 plots
            for b64_img in captured_pngs:
                cell["outputs"].append({
                    "data": {
                        "image/png": b64_img,
                        "text/plain": ["<Figure size 1000x500 with Axes>"]
                    },
                    "metadata": {},
                    "output_type": "display_data"
                })
                print(f"Cell #{exec_count}: Intercepted & embedded 1 PNG Plot!")

            exec_count += 1

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)
    print(f"Successfully embedded all plots into: {nb_path.name}")

def run_all():
    for fname in notebook_files:
        path = NOTEBOOKS_DIR / fname
        if path.exists():
            execute_and_embed_plots(path)

if __name__ == "__main__":
    run_all()
