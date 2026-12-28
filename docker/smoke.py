"""Offline command and file checks. All records are synthetic."""
import gzip
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def run(*args):
    proc = subprocess.run(args, capture_output=True)
    if proc.returncode:
        print(args, "exit", proc.returncode, file=sys.stderr)
        sys.stderr.buffer.write(proc.stdout[-3000:] + proc.stderr[-3000:])
        raise SystemExit(proc.returncode if proc.returncode > 0 else 128 - proc.returncode)
    return proc.stdout + proc.stderr


def cli():
    check(run("fastplong", "--version").strip() == b"fastplong 0.7.1", "program version")
    check(b"--ont_summary" in run("fastplong", "--help"), "program help")
    check(run("parallel.py", "--version").strip() == b"0.0.1", "script version")
    check(b"--input_dir" in run("parallel.py", "-h"), "script help")


def files(batch):
    with TemporaryDirectory(prefix="fpl-", dir="/tmp") as work:
        root = Path(work)
        folder = root / "in"
        folder.mkdir()
        path = folder / "demo.fq"
        data = b"@placeholder\n" + b"ACGT" * 10 + b"\n+\n" + b"I" * 40 + b"\n"
        path.write_bytes(data)
        if batch:
            run("parallel.py", "-p", "1", "-i", folder, "-o", root, "-a", "-w 1")
            result = root / "demo.clean.fastq.gz"
            report = root / "demo.fq.json"
            check(b"demo.fq" in (root / "overall.html").read_bytes(), "aggregate report")
        else:
            result = root / "out.fq.gz"
            report = root / "out.json"
            run("fastplong", "-i", path, "-o", result, "-j", report,
                "-h", root / "out.html", "-w", "1")
        check(path.read_bytes() == data, "input changed")
        check(gzip.decompress(result.read_bytes()) == data, "gzip round trip")
        summary = json.loads(report.read_bytes())["summary"]
        check(summary["fastplong_version"] == "0.7.1", "report version")
        for side in ["before_filtering", "after_filtering"]:
            check(summary[side]["total_reads"] == 1, "record count")
            check(summary[side]["total_bases"] == 40, "field length")
        check(b"fastplong" in report.with_suffix(".html").read_bytes(), "HTML report")


mode, = sys.argv[1:]
if mode == "cli":
    cli()
elif mode in {"files", "batch"}:
    files(mode == "batch")
else:
    raise SystemExit("expected cli, files or batch")
print("fastplong", mode, "OK")
