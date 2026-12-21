

from __future__ import annotations
from .deps import Counter, Dict, List, Tuple, hashlib, math, struct
from .constants import grade, zlib

# ──────────────────────────────────────────────────────────────────────────────
#  ANALYSIS ENGINE
# ──────────────────────────────────────────────────────────────────────────────
class EntropyEngine:

    # ── Shannon entropy ───────────────────────────────────────────────────────
    @staticmethod
    def shannon(data: bytes) -> float:
        if not data:
            return 0.0
        freq  = Counter(data)
        total = len(data)
        return -sum((c / total) * math.log2(c / total) for c in freq.values())

    # ── Chi-square uniformity test ────────────────────────────────────────────
    @staticmethod
    def chi_square(data: bytes) -> Tuple[float, str, float]:
        """Returns (chi2_value, verdict_string, p_approx)."""
        if len(data) < 256:
            return 0.0, "Insufficient data (<256 bytes)", 0.0
        expected = len(data) / 256.0
        freq  = Counter(data)
        chi2  = sum(
            (freq.get(i, 0) - expected) ** 2 / expected for i in range(256)
        )
        # Rough p-value approximation for 255 DOF
        # Accept range: ~193–317 at 99% CI (255 ± 3σ, σ≈22.6)
        if chi2 < 193:
            verdict = "Suspicious  (too uniform — possibly saturated)"
            p_approx = 0.99
        elif chi2 < 317:
            verdict = "Random  (passes chi-square at 99% CI)"
            p_approx = max(0.01, 1.0 - (chi2 - 255) / 255)
        else:
            verdict = "Non-random  (structured patterns detected)"
            p_approx = 0.0
        return chi2, verdict, p_approx

    # ── Monte Carlo π estimation ──────────────────────────────────────────────
    @staticmethod
    def monte_carlo_pi(data: bytes) -> Tuple[float, float, int]:
        """Returns (pi_estimate, error_pct, sample_count)."""
        if len(data) < 8:
            return 0.0, 100.0, 0
        inside = total = 0
        for i in range(0, len(data) - 7, 8):
            x = struct.unpack_from(">I", data, i)[0]     / 0xFFFFFFFF
            y = struct.unpack_from(">I", data, i + 4)[0] / 0xFFFFFFFF
            if x * x + y * y <= 1.0:
                inside += 1
            total += 1
        if total == 0:
            return 0.0, 100.0, 0
        pi_est = 4.0 * inside / total
        error  = abs(pi_est - math.pi) / math.pi * 100
        return pi_est, error, total

    # ── Serial correlation ────────────────────────────────────────────────────
    @staticmethod
    def serial_correlation(data: bytes) -> float:
        n = len(data)
        if n < 2:
            return 0.0
        mean  = sum(data) / n
        num   = sum((data[i] - mean) * (data[i + 1] - mean) for i in range(n - 1))
        denom = sum((b - mean) ** 2 for b in data)
        return num / denom if denom else 0.0

    # ── Runs test ─────────────────────────────────────────────────────────────
    @staticmethod
    def runs_test(data: bytes) -> Tuple[float, str]:
        """Wald-Wolfowitz runs test.  Returns (z_score, verdict)."""
        if len(data) < 20:
            return 0.0, "Insufficient data"
        median = sorted(data)[len(data) // 2]
        bits   = [1 if b >= median else 0 for b in data]
        n1     = sum(bits)
        n0     = len(bits) - n1
        if n0 == 0 or n1 == 0:
            return 0.0, "Cannot compute (no variation)"
        runs = 1 + sum(1 for i in range(1, len(bits)) if bits[i] != bits[i - 1])
        n    = n0 + n1
        mu   = (2 * n0 * n1) / n + 1
        var  = (2 * n0 * n1 * (2 * n0 * n1 - n)) / (n * n * (n - 1))
        if var <= 0:
            return 0.0, "Cannot compute (zero variance)"
        z = (runs - mu) / math.sqrt(var)
        if abs(z) < 1.96:
            verdict = "Independent  (runs test passes at 95% CI)"
        elif abs(z) < 2.576:
            verdict = "Marginally  (runs test at 99% CI boundary)"
        else:
            verdict = "Correlated  (runs test FAILS — non-random)"
        return round(z, 6), verdict

    # ── Byte frequency ────────────────────────────────────────────────────────
    @staticmethod
    def byte_freq(data: bytes) -> List[int]:
        freq = [0] * 256
        for b in data:
            freq[b] += 1
        return freq

    # ── Sliding window entropy ────────────────────────────────────────────────
    @staticmethod
    def sliding_window(
        data:   bytes,
        window: int = 256,
        step:   int = 128,
    ) -> List[Tuple[int, float]]:
        results = []
        for i in range(0, max(1, len(data) - window + 1), step):
            chunk = data[i: i + window]
            if chunk:
                results.append((i, EntropyEngine.shannon(chunk)))
        return results

    # ── Block entropy ─────────────────────────────────────────────────────────
    @staticmethod
    def block_entropy(
        data:  bytes,
        block: int = 4096,
    ) -> List[Tuple[int, float]]:
        results = []
        for i in range(0, len(data), block):
            chunk = data[i: i + block]
            if chunk:
                results.append((i, EntropyEngine.shannon(chunk)))
        return results

    # ── Bigram matrix (16×16 high-nibble pairs) ───────────────────────────────
    @staticmethod
    def bigram_matrix(data: bytes) -> List[List[int]]:
        mat = [[0] * 16 for _ in range(16)]
        for i in range(len(data) - 1):
            a = data[i]     >> 4
            b = data[i + 1] >> 4
            mat[a][b] += 1
        return mat

    # ── File type classifier ──────────────────────────────────────────────────
    @staticmethod
    def classify(entropy: float, chi2: float, serial: float) -> str:
        if entropy > 7.95:
            return "Encrypted / Compressed  (near-maximum entropy)"
        if entropy > 7.5:
            return "Likely encrypted or highly compressed binary"
        if entropy > 7.0:
            return "Compressed binary or high-entropy data"
        if entropy > 5.5:
            return "Binary executable or structured binary data"
        if entropy > 4.0:
            return "Text / source code / JSON / XML"
        if entropy > 2.5:
            return "Repetitive or low-entropy text data"
        if entropy > 1.0:
            return "Highly repetitive patterns — very low entropy"
        return "Near-zero entropy — constant / sparse data"

    # ── Detect magic bytes ────────────────────────────────────────────────────
    @staticmethod
    def detect_magic(data: bytes) -> str:
        if len(data) < 4:
            return "Unknown"
        sig = data[:8]
        magic: List[Tuple[bytes, str]] = [
            (b"\x89PNG\r\n\x1a\n",   "PNG image"),
            (b"\xff\xd8\xff",         "JPEG image"),
            (b"GIF8",                 "GIF image"),
            (b"PK\x03\x04",           "ZIP / JAR / DOCX / XLSX"),
            (b"\x1f\x8b",             "Gzip compressed"),
            (b"BZh",                  "Bzip2 compressed"),
            (b"\xfd7zXZ\x00",         "XZ compressed"),
            (b"7z\xbc\xaf'\x1c",      "7-Zip archive"),
            (b"Rar!\x1a\x07",         "RAR archive"),
            (b"\x7fELF",              "ELF binary (Linux)"),
            (b"MZ",                   "PE binary (Windows)"),
            (b"\xca\xfe\xba\xbe",     "Mach-O binary (macOS)"),
            (b"%PDF",                 "PDF document"),
            (b"OggS",                 "OGG media"),
            (b"ftyp",                 "MP4 / ISO media"),
            (b"\x00\x00\x00\x00",     "Null-padded / sparse"),
        ]
        for prefix, label in magic:
            if sig.startswith(prefix):
                return label
        printable = sum(1 for b in data[:512] if 0x20 <= b < 0x7F or b in (9, 10, 13))
        if len(data) >= 512 and printable / 512 > 0.85:
            return "Plain text"
        return "Unknown binary"

    # ── Compression-ratio randomness test — NEW v1.1 ─────────────────────────
    @staticmethod
    def compression_ratio(data: bytes) -> Tuple[float, str]:
        """zlib ratio ≈ 1.0 for random/encrypted; <<1 for structured data."""
        if not data:
            return 0.0, "Empty"
        # Cap work for huge files
        sample = data if len(data) <= 2_000_000 else data[:2_000_000]
        try:
            comp = zlib.compress(sample, 9)
        except Exception:
            return 0.0, "Compression failed"
        ratio = len(comp) / max(len(sample), 1)
        if ratio >= 0.98:
            verdict = "Incompressible  (random / encrypted / already compressed)"
        elif ratio >= 0.85:
            verdict = "Low compressibility  (high entropy binary)"
        elif ratio >= 0.50:
            verdict = "Moderately compressible  (structured binary / mixed)"
        else:
            verdict = "Highly compressible  (text / repetitive / padded)"
        return round(ratio, 6), verdict

    # ── Bit-level Shannon entropy — NEW v1.1 ─────────────────────────────────
    @staticmethod
    def bit_entropy(data: bytes) -> float:
        """Shannon entropy over individual bits (max 1.0 bit/bit)."""
        if not data:
            return 0.0
        ones = 0
        total = len(data) * 8
        for b in data:
            ones += bin(b).count("1")
        zeros = total - ones
        ent = 0.0
        for c in (zeros, ones):
            if c:
                p = c / total
                ent -= p * math.log2(p)
        return ent

        # ── SHA-256 / MD5 digest ──────────────────────────────────────────────────
    @staticmethod
    def digests(data: bytes) -> Dict[str, str]:
        return {
            "md5":    hashlib.md5(data).hexdigest(),
            "sha1":   hashlib.sha1(data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(),
        }

    # ── Full report ───────────────────────────────────────────────────────────
    @staticmethod
    def full_report(data: bytes) -> Dict:
        ent              = EntropyEngine.shannon(data)
        chi2, chi_v, chi_p = EntropyEngine.chi_square(data)
        pi_e, pi_err, pi_n = EntropyEngine.monte_carlo_pi(data)
        serial           = EntropyEngine.serial_correlation(data)
        z_runs, runs_v   = EntropyEngine.runs_test(data)
        freq             = EntropyEngine.byte_freq(data)
        g, gc, gd        = grade(ent)
        magic            = EntropyEngine.detect_magic(data)
        digs             = EntropyEngine.digests(data)

        return {
            "size":              len(data),
            "entropy":           round(ent, 8),
            "grade":             g,
            "grade_col":         gc,
            "grade_desc":        gd,
            "chi_square":        round(chi2, 6),
            "chi_verdict":       chi_v,
            "chi_p_approx":      round(chi_p, 4),
            "monte_carlo_pi":    round(pi_e, 8),
            "pi_error_pct":      round(pi_err, 6),
            "pi_samples":        pi_n,
            "serial_corr":       round(serial, 8),
            "runs_z":            z_runs,
            "runs_verdict":      runs_v,
            "byte_freq":         freq,
            "classification":    EntropyEngine.classify(ent, chi2, serial),
            "magic":             magic,
            "md5":               digs["md5"],
            "sha1":              digs["sha1"],
            "sha256":            digs["sha256"],
            "compression_ratio": EntropyEngine.compression_ratio(data)[0],
            "compression_verdict": EntropyEngine.compression_ratio(data)[1],
            "bit_entropy":       round(EntropyEngine.bit_entropy(data), 8),
        }
