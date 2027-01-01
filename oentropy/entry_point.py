

from __future__ import annotations
from .deps import Path, argparse, json, sys
from .constants import TOOL_NAME, VERSION
from .engine import EntropyEngine
from .deps import tk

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
    p.add_argument("--batch", metavar="DIR", help="Scan every file in a directory into one entropy table")
    p.add_argument("--min-entropy", metavar="BITS", type=float, default=None,
                   help="With --batch: exit 2 if any file's entropy >= BITS (e.g. 7.5 for packed/encrypted)")
    p.add_argument("--json", action="store_true", help="Emit JSON report (with --file/--text/--batch)")
    p.add_argument("--gui", action="store_true", help="Force GUI even if --file given")
    return p


def _cli_batch(directory: str, as_json: bool, min_entropy) -> int:
    base = Path(directory)
    if not base.is_dir():
        print(f"[\u2718] Not a directory: {directory}", file=sys.stderr)
        return 2
    files = sorted(p for p in base.iterdir() if p.is_file() and not p.name.startswith("."))
    if not files:
        print(f"[!] No files found in {directory}", file=sys.stderr)
        return 0
    results = []
    gate = 0
    for p in files:
        try:
            data = p.read_bytes()
        except OSError:
            continue
        rep = EntropyEngine.full_report(data)
        results.append((p.name, rep))
        if min_entropy is not None and rep["entropy"] >= min_entropy:
            gate = 2
    if as_json:
        out = [{"file": n, "size": r["size"], "entropy": r["entropy"], "grade": r["grade"],
                "classification": r["classification"], "sha256": r["sha256"]} for n, r in results]
        print(json.dumps({"tool": TOOL_NAME, "version": VERSION, "dir": directory, "files": out}, indent=2))
    else:
        print(f"{TOOL_NAME} {VERSION} — batch entropy scan: {directory}  ({len(results)} files)")
        print(f"  {'FILE':<28} {'SIZE':>10}  {'ENTROPY':>8}  {'GR':<3} CLASSIFICATION")
        for n, r in results:
            name = n if len(n) <= 28 else n[:27] + "\u2026"
            print(f"  {name:<28} {r['size']:>10}  {r['entropy']:>8}  {r['grade']:<3} {r['classification']}")
        if min_entropy is not None:
            hits = sum(1 for _, r in results if r["entropy"] >= min_entropy)
            print(f"\n  {hits} file(s) at or above {min_entropy} bits/byte.")
            if gate:
                print(f"  [!] --min-entropy {min_entropy}: threshold met \u2014 exiting non-zero for CI.")
    return gate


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

    if args.batch and not args.gui:
        return _cli_batch(args.batch, args.json, args.min_entropy)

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

    try:
        import tkinter
        from .gui import OEntropyApp
    except ImportError as e:
        raise SystemExit(f'OEntropy: cannot open the window, tkinter/X11 libraries are required ({e})')
    try:
        app = OEntropyApp()
        app.mainloop()
    except tkinter.TclError as ex:
        print(f"[✘] OEntropy GUI needs a graphical display: {ex}", file=sys.stderr)
        print("    Use --file PATH, --text STR or --batch DIR for command-line mode.", file=sys.stderr)
        return 1
    return 0
