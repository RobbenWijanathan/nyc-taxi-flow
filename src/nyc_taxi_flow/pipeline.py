"""Run the notebook and keep its executed outputs, including the Typst PDF."""

import os
import sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient


def main():
    root = Path(__file__).resolve().parents[2]
    path = root / "notebooks/nyc_yellow_taxi_2026.ipynb"
    notebook = nbformat.read(path, as_version=4)
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

    def progress(cell, cell_index, **kwargs):
        if cell.cell_type == "code":
            print(f"Cell {cell_index + 1}: {cell.source.splitlines()[0]}", flush=True)

    client = NotebookClient(
        notebook,
        timeout=3600,
        kernel_name="python3",
        resources={"metadata": {"path": str(root)}},
        on_cell_start=progress,
    )
    try:
        client.execute()
    finally:
        nbformat.write(notebook, path)
    print(f"Finished. Report: {root / 'reports/report.pdf'}", flush=True)


if __name__ == "__main__":
    main()
