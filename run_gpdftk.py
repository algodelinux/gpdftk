#!/usr/bin/env python3

import sys
from pathlib import Path


def main() -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from gpdftk.ui import main as run

    run()


if __name__ == "__main__":
    main()
