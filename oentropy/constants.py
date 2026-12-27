

from __future__ import annotations
from .deps import List, Tuple

zlib = __import__('zlib')

# ──────────────────────────────────────────────────────────────────────────────
#  METADATA
# ──────────────────────────────────────────────────────────────────────────────
TOOL_NAME = "OEntropy"
VERSION   = "2.0.0"
DEV       = "khaled.s.haddad"
SITE      = "owlsec.org"
YEAR      = "2026"

# ──────────────────────────────────────────────────────────────────────────────
#  PALETTE
# ──────────────────────────────────────────────────────────────────────────────
BG      = "#0d1117"
SB      = "#161b22"
SB2     = "#1c2128"
BORDER  = "#30363d"
BORDER2 = "#21262d"
CY      = "#39c5cf"
CY2     = "#1f6e73"
MG      = "#c678dd"
GR      = "#3fb950"
GR2     = "#1a4225"
RD      = "#f85149"
RD2     = "#4a1519"
YL      = "#e3b341"
OR      = "#d29922"
DM      = "#8b949e"
WH      = "#e6edf3"
BL      = "#58a6ff"
PK      = "#ff7b72"

FONT_MONO   = ("Consolas", 10)
FONT_MONO_S = ("Consolas", 9)
FONT_BOLD   = ("Consolas", 10, "bold")
FONT_LABEL  = ("Consolas", 10)
FONT_SMALL  = ("Consolas", 8)
FONT_LARGE  = ("Consolas", 14, "bold")
FONT_TITLE  = ("Consolas", 22, "bold")
FONT_BADGE  = ("Consolas", 54, "bold")

ASCII_OWL = (
    "   /\\___/\\\n"
    "  ( o   o )\n"
    "  (  =^=  )\n"
    "   )     (\n"
    "  (_______)"
)

# ──────────────────────────────────────────────────────────────────────────────
#  GRADE THRESHOLDS
# ──────────────────────────────────────────────────────────────────────────────
GRADES: List[Tuple[float, str, str, str]] = [
    (7.95, "A+", GR,  "Exceptional  —  cryptographically strong randomness"),
    (7.75, "A",  GR,  "Excellent    —  high entropy, encrypted or compressed"),
    (7.25, "B+", CY,  "Very Good    —  above-average entropy"),
    (6.50, "B",  CY,  "Good         —  moderate-to-high entropy"),
    (5.50, "C",  YL,  "Fair         —  structured binary data"),
    (4.00, "D",  OR,  "Low          —  repetitive patterns detected"),
    (2.00, "E",  PK,  "Very Low     —  highly predictable data"),
    (0.00, "F",  RD,  "Negligible   —  near-zero entropy"),
]

def grade(entropy: float) -> Tuple[str, str, str]:
    for threshold, letter, col, desc in GRADES:
        if entropy >= threshold:
            return letter, col, desc
    return "F", RD, "Negligible — near-zero entropy"
