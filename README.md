<h1 align="center">🦉 OEntropy</h1>

<p align="center"><b>Entropy & Randomness Analyzer</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCipher"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OEntropy/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OEntropy measures randomness quality of files, text, byte streams, and cryptographic key material. It helps analysts spot compressed/encrypted regions, weak keys, and low-entropy secrets during forensics or crypto review. Headless file/text modes and optional GUI cover both automation and interactive inspection.


## ✨ Features

- Entropy analysis for files and UTF-8 text strings
- Headless --file / --text modes for pipelines
- **Batch scan** — `--batch DIR` rates every file in a folder in one table, with
  `--min-entropy BITS` as a CI gate (exit 2 when a packed/encrypted file is found)
- JSON report emission for machine-readable results
- Optional GUI for interactive randomness inspection
- Useful for spotting encrypted/compressed blobs in artefacts
- Supports defensive crypto and forensics triage


## ⚙️ Requirements

- **Linux** with a desktop session (GUI); headless `--file` / `--text` modes need no display
- **Python 3.8+** with `tkinter` (on some distributions install the `python3-tk` package); no pip dependencies

## 📥 Install

```bash
git clone https://github.com/owlsecx/OEntropy.git
cd OEntropy
pip install .          # installs the `OEntropy` command
# or run it without installing:
python3 -m oentropy
```

## 🚀 Usage

```bash
OEntropy                     # launch the GUI
OEntropy --file sample.bin --json
OEntropy --text 'password123'
OEntropy --gui
OEntropy --version
OEntropy --help

# without installing:
python3 -m oentropy --help
```

## 🗂️ Project layout

A Python package (`oentropy/`): `constants`, `deps`, `engine`, `entry_point`, `gui`, `widgets`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OEntropy/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
