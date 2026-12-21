

from __future__ import annotations
from .deps import Path, argparse, json, sys
from .constants import TOOL_NAME, VERSION
from .engine import EntropyEngine
from .gui import OEntropyApp

# ──────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────────────────────────────────────
def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="OEntropy",
        description="OEntropy — Entropy & Randomness Analyzer (owlsec.org)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  OEntropy                     # launch GUI
  OEntropy --file key.bin      # headless analysis
  OEntropy --file key.bin --json
  OEntropy --text 'AAAA' --json
        """,
    )
    p.add_argument("--version", action="version", version=f"{TOOL_NAME} {VERSION}")
    p.add_argument("--file", metavar="PATH", help="Analyze a file headlessly (no GUI)")
    p.add_argument("--text", metavar="STR", help="Analyze a UTF-8 string headlessly")
    p.add_argument("--json", action="store_true", help="Emit JSON report (with --file/--text)")
    p.add_argument("--gui", action="store_true", help="Force GUI even if --file given")
    return p


def _cli_analyze(data: bytes, label: str, as_json: bool) -> int:
    report = EntropyEngine.full_report(data)
    report["source"] = label
    report["tool"] = TOOL_NAME
    report["version"] = VERSION
    # Drop bulky byte_freq for CLI unless JSON wants it compact
    freq = report.pop("byte_freq", None)
    if as_json:
        report["byte_freq_top"] = sorted(
            ((i, c) for i, c in enumerate(freq or []) if c),
            key=lambda x: -x[1],
        )[:16]
        print(json.dumps(report, indent=2))
    else:
        print(f"{TOOL_NAME} {VERSION} — {label}")
        print(f"  size            : {report['size']} bytes")
        print(f"  shannon         : {report['entropy']} bits/byte  grade={report['grade']}")
        print(f"  bit_entropy     : {report['bit_entropy']} bits/bit")
        print(f"  chi_square      : {report['chi_square']}  ({report['chi_verdict']})")
        print(f"  serial_corr     : {report['serial_corr']}")
        print(f"  runs_z          : {report['runs_z']}  ({report['runs_verdict']})")
        print(f"  compression     : {report['compression_ratio']}  ({report['compression_verdict']})")
        print(f"  monte_carlo_pi  : {report['monte_carlo_pi']}  err={report['pi_error_pct']}%")
        print(f"  classification  : {report['classification']}")
        print(f"  magic           : {report['magic']}")
        print(f"  sha256          : {report['sha256']}")
    return 0


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    if (args.file or args.text) and not args.gui:
        if args.file:
            path = Path(args.file)
            if not path.is_file():
                print(f"[✘] File not found: {args.file}", file=sys.stderr)
                return 2
            try:
                data = path.read_bytes()
            except OSError as ex:
                print(f"[✘] Cannot read file: {args.file} ({ex.strerror or ex})", file=sys.stderr)
                return 2
            label = str(path)
        else:
            data = args.text.encode("utf-8")
            label = "<text>"
        return _cli_analyze(data, label, args.json)

    app = OEntropyApp()
    app.mainloop()
    return 0
