"""Helpers for writing Jupyter notebooks from the generator scripts."""
from __future__ import annotations

import json
from pathlib import Path

# Every generated notebook starts with this cell so it can import `fi_models`
# whether Jupyter was launched from the project root or from `notebooks/`.
SETUP_CELL = """import sys
from pathlib import Path

SRC = next(p for p in (Path('../src'), Path('src')) if p.exists())
sys.path.insert(0, str(SRC.resolve()))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import fi_models as fm

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_context('talk')"""


def write_notebook(filename: str | Path, cells: list[tuple[str, str]]) -> None:
    """Write a list of (cell_type, source) tuples as an nbformat 4 notebook."""
    nb = {
        "cells": [],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    for i, (cell_type, content) in enumerate(cells):
        lines = content.split("\n")
        cell = {
            "id": f"cell-{i:02d}",
            "cell_type": cell_type,
            "metadata": {},
            "source": [line + "\n" for line in lines[:-1]] + [lines[-1]],
        }
        if cell_type == "code":
            cell["execution_count"] = None
            cell["outputs"] = []
        nb["cells"].append(cell)

    filename = Path(filename)
    filename.parent.mkdir(parents=True, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"Notebook generated at {filename}")
