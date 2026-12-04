#!/usr/bin/env python3
"""Copy the bundled 4 December 2026 front page to the output directory."""

import os
import shutil
from pathlib import Path


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / source.name
    shutil.copyfile(source, destination)


if __name__ == "__main__":
    main()
