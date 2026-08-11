# -*- coding: utf-8 -*-
print("Running shared quality fixture for pydriller")
from pathlib import Path
ROOT = Path(__file__).resolve().parent
print("Root:", ROOT)
print("Files:", len(list(ROOT.glob("*"))))
