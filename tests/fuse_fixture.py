#!/usr/bin/env python3
"""Fuse a fresh test pack from the verified layers and an isolated test fixture."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

FIXTURES = Path(__file__).resolve().parent / "fixtures"
CHOICES = ("claims", "earlier", "counter-first", "counter-last", "counter",
           "teleports", "deny", "camera", "rebind", "lens")


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def copy_base(build, target):
    manifest = json.loads((build / "verification.json").read_text())
    check(manifest["id"] == "carryon" and manifest["marrow"] == "0.3.26", "Use a verified 0.3.26 build")
    base = build / "mod"
    members = {p.relative_to(base).as_posix(): p for p in base.rglob("*") if p.is_file()}
    for record in manifest["layers"]:
        layer = build / "layers" / record["file"]
        check(sha256(layer.read_bytes()).hexdigest() == record["sha256"], "Archive changed")
        with ZipFile(layer) as archive:
            for name in archive.namelist():
                check(name in members and members.pop(name).read_bytes() == archive.read(name), f"Changed {name}")
    check(not members, "Unexpected files in build")
    shutil.copytree(base, target)


def claims(pack, name):
    dest = pack / name
    shutil.copytree(FIXTURES / "claims", dest)
    for path in dest.glob("*.blood"):
        body = path.read_text().replace("carrytest_claims", name)
        path.write_text(body.replace("carrytest-claims", name.replace("_", "-")))


def prepare(pack, fixture):
    if fixture in {"counter-first", "counter-last"}:
        shutil.copytree(FIXTURES / "counter", pack / "carrytest-counter")
        claims(pack, "zzz_claims" if fixture == "counter-first" else "aaa_claims")
        return 3
    if fixture == "deny":
        shutil.copytree(FIXTURES / "deny" / "data", pack / "carryon" / "data")
        return 1
    if fixture == "earlier":
        claims(pack, "aaa_claims")
    else:
        shutil.copytree(FIXTURES / fixture, pack / "fixture")
    return 2


def fuse(build, fixture, out):
    out.mkdir(parents=True, exist_ok=False)
    pack = out / "mod"
    copy_base(build, pack / "carryon")
    count = prepare(pack, fixture)
    flags = ["--allow-input-write"] if fixture in {"rebind", "lens"} else []
    with tempfile.TemporaryDirectory(prefix="carryon-fixture-") as db:
        subprocess.run(["marrow", "fuse", "--compile", "mod", "--mc", "26.4.1", "--release",
                        "--no-export-content", "--sandbox", "--check-sides", *flags,
                        "-o", "carryon.clot", "--db", db], cwd=out, check=True)
    report = subprocess.check_output(["marrow", "inspect", "carryon.clot", "--content", "--json"], cwd=out)
    info = json.loads(report)
    check(info["ok"] and info["digest_ok"] and info["mod_count"] == count, "Invalid test build")
    ids = [m["id"] for m in info["mods"]]
    check("carryon" in ids, "Missing Carry On")
    (out / "binary.json").write_bytes(report)
    print("Test pack includes " + ", ".join(ids))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="Output directory of tools/verify.py")
    parser.add_argument("fixture", choices=CHOICES)
    parser.add_argument("out", type=Path, help="New directory outside the base build")
    args = parser.parse_args()
    source, target = args.build.resolve(), args.out.resolve()
    check(not target.is_relative_to(source), "Use a separate output directory")
    fuse(source, args.fixture, target)
