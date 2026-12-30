"""Check the revised edition and replay all associated tests from the repository."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(path):
    return subprocess.run([sys.executable, "-I", "-B", path.name], cwd=path.parent,
                          check=True, stdout=subprocess.PIPE, encoding="utf-8").stdout


def main():
    manifest = HERE / "SHA256SUMS"
    listed = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in listed or Path(name).name != name:
            raise ValueError("Expected distinct local filenames")
        listed.add(name)
        data = (HERE / name).read_bytes()
        if not name.endswith(".pdf"):
            data = data.replace(b"\r\n", b"\n")
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")
    if len([x for x in listed if x.endswith(".pdf")]) != 13:
        raise ValueError("Expected thirteen revised preprints")
    print("Revised checksums match.", flush=True)
    for name in ("verify.py", "verify_v2.py"):
        print(f"Running the original checks in {name}", flush=True)
        print(run(ROOT / name).strip().splitlines()[-1], flush=True)
    results = "".join(run(HERE / name) for name in
                      ("check_frontiers.py", "check_observations.py"))
    if results != (HERE / "expected.txt").read_text(encoding="utf-8"):
        raise ValueError("Output differs from the revised check record")
    print(results, end="")
    print("All check records match.")


if __name__ == "__main__":
    main()
