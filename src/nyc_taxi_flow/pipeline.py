"""Execute the complete notebook and retain its tables, figures, and conclusions."""

import argparse
import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=3600, help="Timeout per notebook cell, in seconds")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    path = root / "notebooks/nyc_yellow_taxi_2026.ipynb"
    notebook = nbformat.read(path, as_version=4)
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

    def show_progress(cell, cell_index, **kwargs):
        if cell.cell_type == "code":
            print(f"Cell {cell_index + 1}: {cell.source.splitlines()[0][:90]}", flush=True)

    def show_output(cell, **kwargs):
        for output in cell.get("outputs", []):
            if output.get("output_type") == "stream" and output.get("name") == "stdout":
                print(output.get("text", "").strip(), flush=True)

    client = NotebookClient(
        notebook, timeout=args.timeout, kernel_name="python3",
        resources={"metadata": {"path": str(root)}}, on_cell_start=show_progress,
        on_cell_executed=show_output,
    )
    try:
        client.execute()
    finally:
        nbformat.write(notebook, path)
    print(f"Completed: {path}", flush=True)


if __name__ == "__main__":
    main()
