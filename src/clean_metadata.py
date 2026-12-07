import base64
import io
from pathlib import Path

import nbformat
from PIL import Image


def clean_png(data):
    with Image.open(io.BytesIO(data)) as image:
        output = io.BytesIO()
        image.save(output, format="PNG")
    return output.getvalue()


def main():
    root = Path(__file__).resolve().parents[1]
    path = root / "notebooks/eda_place_laurier.ipynb"
    notebook = nbformat.read(path, as_version=4)
    notebook.metadata = {
        "kernelspec": {"display_name": "python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    }
    for cell in notebook.cells:
        cell.metadata = {}
        for output in cell.get("outputs", []):
            if "metadata" in output:
                output.metadata = {}
            if "image/png" in output.get("data", {}):
                data = base64.b64decode(output.data["image/png"])
                output.data["image/png"] = base64.b64encode(clean_png(data)).decode("ascii")
    nbformat.write(notebook, path)
    for path in (root / "docs/figures").glob("*.png"):
        path.write_bytes(clean_png(path.read_bytes()))
    print("removed optional notebook and image metadata")


if __name__ == "__main__":
    main()
