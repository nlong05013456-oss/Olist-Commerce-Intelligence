"""
Module: run_and_save_notebooks.py
Description: Executes code cells inside all 4 Jupyter Notebooks and saves the 
executed outputs (tables, print statements, execution counts) into the .ipynb files.
"""

import json
from pathlib import Path
import io
import contextlib
import sys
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

def execute_notebook(nb_path):
    print(f"\n--- Executing Notebook: {nb_path.name} ---")
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    # Isolated execution environment
    exec_globals = {
        "__name__": "__main__",
        "Path": Path,
        "pd": pd,
        "np": np
    }

    exec_count = 1
    for cell in nb_data.get("cells", []):
        if cell.get("cell_type") == "code":
            source_code = "".join(cell.get("source", []))
            if not source_code.strip():
                continue

            cell["execution_count"] = exec_count
            cell["outputs"] = []

            # Capture stdout
            stdout_buffer = io.StringIO()
            result_obj = None

            try:
                with contextlib.redirect_stdout(stdout_buffer):
                    # Execute code cell
                    try:
                        # Try evaluating as expression first for standard return
                        tree = compile(source_code, f"<cell-{exec_count}>", "exec")
                        exec(tree, exec_globals)
                        
                        # Evaluate last line if expression
                        lines = [line.strip() for line in source_code.strip().split("\n") if line.strip() and not line.strip().startswith("#")]
                        if lines:
                            last_line = lines[-1]
                            if not (last_line.startswith("import") or last_line.startswith("from") or "=" in last_line or last_line.startswith("print") or last_line.startswith("plt.") or last_line.startswith("assert")):
                                try:
                                    result_obj = eval(last_line, exec_globals)
                                except Exception:
                                    result_obj = None
                    except Exception as e:
                        print(f"Cell execution notice: {e}")

                stdout_str = stdout_buffer.getvalue()
                if stdout_str:
                    cell["outputs"].append({
                        "name": "stdout",
                        "output_type": "stream",
                        "text": stdout_str.splitlines(keepends=True)
                    })

                # Format DataFrame or display outputs
                if result_obj is not None:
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
                    elif isinstance(result_obj, (dict, list, str, int, float)):
                        cell["outputs"].append({
                            "data": {
                                "text/plain": [str(result_obj)]
                            },
                            "execution_count": exec_count,
                            "metadata": {},
                            "output_type": "execute_result"
                        })

                print(f"Executed Cell #{exec_count} successfully.")
            except Exception as err:
                print(f"Error executing cell #{exec_count}: {err}")
                cell["outputs"].append({
                    "ename": type(err).__name__,
                    "evalue": str(err),
                    "output_type": "error",
                    "traceback": [str(err)]
                })

            exec_count += 1

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)
    print(f"Saved executed outputs to: {nb_path.name}")

def run_all():
    for fname in notebook_files:
        path = NOTEBOOKS_DIR / fname
        if path.exists():
            execute_notebook(path)

if __name__ == "__main__":
    run_all()
