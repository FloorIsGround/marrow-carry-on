#!/usr/bin/env python3
"""Check the source, pack it, and compile a game binary from just the two layers."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"
MC = "26.4.1"
MARROW = "0.3.26"
BLOOD = "0.0.26"
VERSION = "0.1.0"
NOTICES = ("LICENSE", "LICENSE-GPLv3", "NOTICE")
CAPS = {"Render", "WorldRead", "WorldWrite", "Input", "Hud", "Net"}
SDK_DEPS = """
    core/abi_vtable core/bcfg core/manifest core/math core/nbt core/pack core/prim
    core/semver core/wire core/zip engine/chunk engine/theme engine/world_mirror
    game/ai game/combat game/content game/resource sdk
""".split()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def capture(*args, cwd=None):
    return subprocess.check_output(args, text=True, cwd=cwd).strip()


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True)


def blood_checks(tmp):
    """Use a separate workspace. Never change the SDK or the checked-out manifest."""
    sdk = Path(os.environ["MARROW_SDK"]).resolve()
    for package in SDK_DEPS:
        shutil.copytree(sdk / "packages" / package, tmp / "packages" / package)
    members = [f"packages/{p}" for p in SDK_DEPS] + ["mod"]
    (tmp / "workspace.blood").write_text("Workspace { members: " + json.dumps(members) + " }\n")
    target = tmp / "mod"
    shutil.copytree(MOD, target)
    pkg = target / "package.blood"
    pkg.write_text(pkg.read_text().replace('"marrow.blood"', '"mod/marrow.blood"'))
    for verb in ("check", "lint"):
        run("blood", verb, "mod", "--db", tmp / "compiler-db", cwd=tmp)


def stage(target):
    target.mkdir()
    for notice in NOTICES:
        source = ROOT / notice
        require(source.read_bytes() == (MOD / notice).read_bytes(), f"Inconsistent {notice}")
        shutil.copyfile(source, target / notice)
    for path in MOD.glob("*.blood"):
        shutil.copyfile(path, target / path.name)
    language = Path("assets/carryon/lang/en_us.json")
    (target / language).parent.mkdir(parents=True)
    shutil.copyfile(MOD / language, target / language)
    text = (target / "marrow.blood").read_text()
    for key, value in (("license", "LGPL-3.0-only"), ("sdk", "^" + MARROW), ("version", VERSION)):
        require(f'{key}: "{value}"' in text, f"Unexpected {key}")
    keys = re.findall(r'\bKeybind\s*\{\s*id:\s*"([^"]+)"', text)
    require(keys == ["carryon:carry"], "Review key bindings")
    require(re.search(r"\bdeps:\s*\[\s*\]", text), "Review external dependencies")


def unpack(source, archives, layers, dest):
    """Only extract exact matches for files allowed in this distribution."""
    allowed = {p.relative_to(source).as_posix(): p for p in source.rglob("*") if p.is_file()}
    require(sorted(layer["kind"] for layer in layers) == ["assets", "code"], "Unexpected layer set")
    dest.mkdir()
    for layer in layers:
        name = layer["file"]
        code = layer["kind"] == "code"
        pattern = r"carryon-0\.1\.0\.marrow" if code else r"carryon-assets-[0-9a-f]+\.zip"
        require(re.fullmatch(pattern, name), f"Unexpected archive name {name}")
        path = archives / name
        size = path.stat().st_size
        require(size == layer["size"] and size <= (64 if code else 128) * 1024**2, "Invalid size")
        require(re.fullmatch(r"[a-f0-9]{64}", layer["blake3"]), "Missing BLAKE3 digest")
        if shutil.which("b3sum"):
            require(capture("b3sum", path).split()[0] == layer["blake3"], "BLAKE3 mismatch")
        layer["sha256"] = sha256(path.read_bytes()).hexdigest()
        with ZipFile(path) as archive:
            require(len(archive.namelist()) == layer["entries"] <= (4096 if code else 65534),
                    "Invalid member count")
            for member in archive.infolist():
                key = member.filename
                require(key in allowed and key.startswith("assets/") != code, f"Unexpected member {key}")
                expected = allowed.pop(key).read_bytes()
                require(member.file_size == len(expected) and archive.read(member) == expected,
                        f"Packed bytes changed for {key}")
                archive.extract(member, dest)
        if code:
            inspected = json.loads(capture("marrow", "inspect", path, "--content", "--json"))
            require(inspected["ok"] and inspected["blake3"] == layer["blake3"], "Code digest mismatch")
            require(not inspected.get("content_mcnt"), "Review exported game definitions")
            m = inspected["manifest"]
            require(m["id"] == "carryon" and m["version"] == VERSION and m["mc"] == [MC]
                    and m["side"].lower() == "both" and set(re.findall(r"\.(\w+)", m["caps"])) == CAPS,
                    "Unexpected manifest")
        else:
            require(name == "carryon-assets-" + layer["blake3"][:8] + ".zip", "Asset hash mismatch")
    require(not allowed, f"Missing members {sorted(allowed)}")


def verify(out, tmp):
    for name, version in [("blood", BLOOD), ("marrow", MARROW)]:
        require(capture(name, "--version").split()[:2] == [name, version], f"Use {name} {version}")
    blood_checks(tmp)
    report = json.loads(capture("marrow", "test", MOD, "--db", tmp / "test-db", "--json", cwd=tmp))
    require(report["ok"] and report["passed"] == report["picked"] >= 21
            and not any(report[k] for k in ("failed", "refused", "skipped")), "Incomplete test run")
    source = tmp / "source"
    stage(source)
    db = tmp / "pack-db"
    run("marrow", "check", source, "--blood", "--sandbox", "--strict-wiring", "--check-textures",
        "--check-animations", "--db", db, cwd=tmp)
    archives = out / "layers"
    archives.mkdir()
    packed = json.loads(capture("marrow", "pack", source, "--no-shrink", "--db", db,
                                "-o", archives, "--json", cwd=tmp))
    require(packed["ok"], "Pack failed")
    unpack(source, archives, packed["layers"], out / "mod")
    run("marrow", "fuse", "--compile", "mod", "--mc", MC, "--release", "--no-export-content",
        "--sandbox", "--check-sides", "--db", tmp / "fuse-db", "-o", "carryon.clot", cwd=out)
    info = json.loads(capture("marrow", "inspect", "carryon.clot", "--content", "--json", cwd=out))
    require(info["ok"] and info["digest_ok"] and info["mc"] == MC and info["marrow_version"] == MARROW
            and info["mod_count"] == 1 and info["mods"][0]["id"] == "carryon" and info["assets"] == 1,
            "Bad fused pack")
    definitions = {t["name"]: t["ids"] for t in info["content"]["tables"] if t["count"]}
    require(definitions == {"keybind": ["carryon:carry"]}, "Unexpected fused definitions")
    keys = json.loads(capture("marrow", "inspect", "carryon.clot", "--bindings", "--json", cwd=out))
    require(keys["ok"] and not keys["truncated"] and keys["sources"][0]["digest_ok"]
            and len(keys["bindings"]) == 1, "Missing or extra controls")
    key = keys["bindings"][0]
    require(key["id"] == "carryon:carry" and key["sdk_key"] == 340
            and key["native_key"] == "key.keyboard.left.shift" and key["mod_mask"] == 0,
            "Unexpected default carry key")
    result = {"id": "carryon", "version": VERSION, "mc": MC, "marrow": MARROW, "blood": BLOOD,
              "tests": report["passed"], "layers": packed["layers"], "definitions": definitions}
    (out / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"{report['passed']} tests passed. Verified both source layers and the fused game pack.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Fresh directory for the layers and local replay")
    args = parser.parse_args()
    require(os.environ.get("MARROW_SDK"), "Point MARROW_SDK at the installed 0.3.26 SDK")
    output = args.out.resolve()
    require(not output.is_relative_to(MOD), "Keep build outputs outside mod/")
    output.mkdir(exist_ok=False, parents=True)
    with tempfile.TemporaryDirectory(prefix="carryon-") as directory:
        verify(output, Path(directory))
