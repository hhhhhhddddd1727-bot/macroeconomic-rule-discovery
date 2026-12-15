"""Offline packaging probes. Run trusted pinned author scripts only in disposable copies.
Uses inputs individually verified against v0.2.0 hashes, not a live download.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from falsify import gitblob, PIN

A = "followup/phase2/"
WDI = "src/extensions/alt/"
LOCAL_TRANSPORT = '''
import io
from pathlib import Path
import runpy
import urllib.request
from urllib.parse import parse_qs, urlsplit

def saved(url, timeout=None):
    key = parse_qs(urlsplit(url).query)["id"][0]
    if key not in {"UNEMPLOY", "CLF16OV", "LNS13023653"}:
        raise ValueError(key)
    return io.BytesIO((Path("responses") / (key + ".csv")).read_bytes())

urllib.request.urlopen = saved
runpy.run_path("collect_us.py", run_name="__main__")
'''


def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Snapshot does not match release hash")
    return data


def run(cwd, cmd, missing=None):
    s = subprocess.run([sys.executable, "-B", "-E", "-s", *cmd], cwd=cwd, text=True,
                       capture_output=True, timeout=90)
    info = {"exit_code": s.returncode}
    if missing:
        last = s.stderr.splitlines()[-1] if s.stderr else ""
        if not s.returncode or missing not in last or not any(
                e in last for e in ("OSError", "FileNotFoundError")):
            raise RuntimeError("Expected path failure not observed: " + last)
        info["error"] = last.replace(str(cwd), ".")
    elif s.returncode:
        raise RuntimeError(s.stderr[-500:])
    return info


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--wdi", type=Path, required=True)
    p.add_argument("--a-raw", type=Path, required=True)
    a = p.parse_args()
    results = {"pin": PIN, "transport": "offline archived inputs; no provider request"}
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
        root = Path(tmp)
        u = root / "A"
        z = root / "WDI"
        (u / "responses").mkdir(parents=True)
        z.mkdir()
        for name in ["collect_us.py", "discover.py", "diagnose_a.py"]:
            (u / name).write_bytes(gitblob(a.repo, A + name))
        for name in ["us_discovery.json", "a_diagnostics.json"]:
            (u / "results").mkdir(exist_ok=True)
            (u / "results" / name).write_bytes(gitblob(a.repo, A + "results/" + name))
        items = json.loads(gitblob(a.repo, A + "sources_manifest.json"))
        for rec in items:
            name = rec["series"] + ".csv"
            b = checked((a.a_raw / name).read_bytes(), rec["source_sha256"])
            (u / "responses" / name).write_bytes(b)
        results["A_clean_offline"] = run(u, ["-c", LOCAL_TRANSPORT], "raw")
        (u / "raw").mkdir()
        results["A_raw_directory_added"] = [run(u, c) for c in (
            ["-c", LOCAL_TRANSPORT], ["discover.py"], ["diagnose_a.py"])]
        hg = json.loads(gitblob(a.repo, "results/metrics/extensions/reserve_cover.json"))["hashes"]
        for name in ["before_evaluation.sha256", "protocol.md", "fetch.py", "evaluate.py",
                     "evaluate_frozen.py", "audit.py", "sources.json", "implementation_fix.diff"]:
            b = gitblob(a.repo, WDI + name)
            (z / name).write_bytes(checked(b, hg[name]) if name in hg else b)
        # First confirm that the temporary fixtures below were actually absent.
        files = subprocess.check_output(["git", "-C", str(a.repo), "ls-tree", "-r", "--name-only", PIN]).decode().splitlines()
        absent = [WDI + "implementation_fix.sha256", WDI + "protocol.sha256"]
        if any(f in files for f in absent) or any(f.startswith(A + "raw/") for f in files):
            raise ValueError("Unexpected tree layout")
        (z / "wdi.csv").write_bytes(checked(a.wdi.read_bytes(), hg["wdi.csv"]))
        results["WDI_clean_offline"] = run(z, ["evaluate.py"], "protocol.sha256")
        (z / "protocol.sha256").write_text(hg["protocol.md"] + "  protocol.md\n")
        results["WDI_protocol_sidecar_added"] = run(z, ["evaluate.py"])
        results["WDI_archived_audit"] = run(z, ["audit.py"], "implementation_fix.sha256")
        (z / "implementation_fix.sha256").write_text(hg["evaluate.py"] + "  evaluate.py\n")
        results["WDI_both_sidecars_added"] = run(z, ["audit.py"])
        # Keep every economic input and program identical; alter just one manifest timestamp.
        baseline = (z / "sources.json").read_bytes()
        manifest = json.loads(baseline)
        x = manifest["account"]["downloaded_utc"]
        if not x.endswith("+00:00"):
            raise ValueError("Timestamp format not expected")
        (z / "sources.json").write_bytes(baseline.replace(x.encode(), (x[:-6] + "Z").encode(), 1))
        s = subprocess.run([sys.executable, "-B", "-E", "-s", "audit.py"], cwd=z, text=True,
                           capture_output=True, timeout=90)
        if not s.returncode or "AssertionError" not in s.stderr or "before_evaluation" in s.stderr:
            raise ValueError("Unexpected metadata-sensitivity result")
        results["WDI_timestamp_representation_changed_only"] = {
            "exit_code": s.returncode, "error": s.stderr.splitlines()[-1],
            "line": next(i.split(", line ")[-1].split(",")[0] for i in s.stderr.splitlines() if "audit.py" in i)}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
