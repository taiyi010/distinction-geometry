"""Run the second collection checks and compare their output with the release record."""
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RUNS = (
    ("check_algebra.py",),
    ("check_cuts.py",),
    ("check_distortion.py",),
    ("check_geometry.py",),
    ("check_grammar.py",),
    ("check_growth.py",),
    ("check_labels.py",),
    ("check_languages.py",),
    ("check_queries.py",),
    ("check_rectangles.py",),
    ("check_sampling.py",),
)


def verify_files():
    # Git may check out text with CRLF. The release records LF line endings.
    for line in (ROOT / "SHA256SUMS-v2").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name != Path(name).name:
            raise SystemExit("Expected a local filename.")
        path = ROOT / name
        data = path.read_bytes()
        if path.suffix not in (".pdf", ".zip"):
            data = data.replace(b"\r\n", b"\n")
        if sha256(data).hexdigest() != digest:
            raise SystemExit(f"Checksum mismatch for {name}")
    print("Release checksums match.", flush=True)


def main():
    verify_files()
    expected = (ROOT / "expected-v2.txt").read_text(encoding="utf-8")
    outputs = []
    for args in RUNS:
        print("Running", *args, flush=True)
        # -I ignores PYTHONOPTIMIZE and excludes user packages and local imports.
        completed = subprocess.run(
            [sys.executable, "-I", "-B", *args],
            cwd=ROOT, stdout=subprocess.PIPE, encoding="utf-8", check=True,
        )
        outputs.append(completed.stdout)
    result = "".join(outputs)
    if result != expected:
        sys.stderr.writelines(unified_diff(
            expected.splitlines(True), result.splitlines(True),
            fromfile="expected-v2.txt", tofile="recomputed",
        ))
        raise SystemExit(1)
    print(result, end="")
    print("All second collection checks match the release record.")


if __name__ == "__main__":
    main()
