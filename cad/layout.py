"""Load measured key positions without external photographs or network access."""
import csv
import math
import os
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'exports'
FONT = os.getenv('SHINOBI_FONT', '/System/Library/Fonts/Supplemental/Arial.ttf')
W, D = 328, 252
tp = (149.713, 116.825)
with open(DATA / 'keymap.csv', newline='', encoding='utf-8') as source:
    keys = {
        row['key']: tuple(float(row[k]) for k in ('X', 'T', 'width', 'depth'))
        for row in csv.DictReader(source)
    }
if len(keys) != 92:
    raise ValueError('Expected 92 ANSI key positions')
