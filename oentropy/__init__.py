

#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  Tool       : OEntropy — Entropy & Randomness Analyzer                     ║
# ║  Category   : OCipher / Cryptography                                       ║
# ║  Purpose    : Measure randomness quality of files, text,                   ║
# ║               byte streams, and cryptographic keys                         ║
# ║  Developer  : khaled.s.haddad                                              ║
# ║  Website    : owlsec.org                                                   ║
# ║  Version    : v1.0                                                         ║
# ║  Year       : 2026                                                         ║
# ╠══════════════════════════════════════════════════════════════════════════════╣
# ║  Features:                                                                 ║
# ║    Shannon entropy (bits/byte)                                             ║
# ║    Chi-square uniformity test                                              ║
# ║    Monte Carlo π estimation                                                ║
# ║    Serial correlation coefficient                                          ║
# ║    Runs test for independence                                              ║
# ║    Byte frequency distribution (bar chart + heat row)                     ║
# ║    Bigram N-gram heatmap (16×16)                                           ║
# ║    Entropy sliding-window timeline                                         ║
# ║    Block-by-block entropy scan                                             ║
# ║    Key quality grader (A+ → F)                                            ║
# ║    Packed / compressed / encrypted file detector                           ║
# ║    Hex viewer with entropy overlay                                         ║
# ║    Compare mode (two files / buffers)                                      ║
# ║    Export report JSON / TXT / CSV                                          ║
# ║    Session history with re-analysis                                        ║
# ║    Full OWLSec dark theme                                                  ║
# ║    NEW v1.1: compression-ratio randomness test                             ║
# ║    NEW v1.1: bit-level (binary) Shannon entropy                            ║
# ║    NEW v1.1: headless CLI (--file / --json / --help)                       ║
# ╠══════════════════════════════════════════════════════════════════════════════╣
# ║  Requires   : Python 3.8+  ·  tkinter (stdlib)  ·  no pip deps            ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

from .entry_point import main
