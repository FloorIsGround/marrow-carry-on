#!/usr/bin/env python3
"""Drive independent vanilla inputs against the port in disposable Fleet jobs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

import camera
import compatibility
import containers
import farm
import multiplayer
import play
from scene import ERRORS, Scene, both
from verify_run import verify

RUNTIME = "0.3.26"
ROOT = Path(__file__).resolve().parents[1]
ONE_PLAYER = {
    "client": play.interactive,
    "play": play.interactive,
    "actions": play.actions,
    "effects": play.effects,
    "animals": play.animals,
    "livestock": play.livestock,
    "boundaries": play.boundaries,
    "expiry": play.expiry,
    "guards": play.guards,
    "interrupt": play.interruptions,
    "all": containers.catalog,
    "dyes": containers.dyes,
    "mechanisms": containers.machinery,
    "sites": containers.sites,
    "stacks": containers.stacks,
    "weights": containers.weights,
    "bulk": containers.bulk,
    "sections": containers.sections,
    "empty": containers.empty,
    "double-chest": containers.double_chest,
    "menu": containers.menu,
    "denied": lambda s: containers.menu(s, deny_first=True),
    "claims": compatibility.claims,
    "deny": compatibility.deny,
    "rebind": compatibility.rebind,
    "teleports": compatibility.teleports,
    "unreviewed": compatibility.unreviewed,
    "lens": camera.perspectives,
    "closeups": camera.closeups,
    "walls": lambda s: camera.closeups(s, walls=True),
}
TWO_PLAYERS = {
    "duel": multiplayer.contested,
    "race": multiplayer.race,
    "landing-race": multiplayer.landing_race,
    "crash": multiplayer.durability,
    "animal-restart": multiplayer.animal_restart,
    "shared": multiplayer.shared,
    "stack": multiplayer.stack,
    "gallery": lambda a, b: farm.gallery(a, b, both),
}


def expectations(case):
    args = []
    if case == "stack":
        args += ["--server-forbid-log", "ENTITY_MOUNT_FAIL"]
    elif case in {"lens", "walls"}:
        angles = (70, 110)
        if case == "lens":
            args += ["--expect-log", "Main Hand: Left", "--expect-log", "Main Hand: Right"]
            angles = (70, 90, 110)
        for fov in angles:
            args += ["--expect-log", f"CARRY_TEST_FOV_{fov}"]
    elif case == "claims":
        for kind in ("PLACE", "BREAK", "ENTITY"):
            args += ["--server-expect-log", "CARRY_TEST_VETO_" + kind]
    elif case == "teleports":
        args += ["--server-expect-log", "CARRY_TEST_TELEPORT_ACTIVE",
                 "--server-forbid-log", "CARRY_TEST_VETO_TELEPORT"]
    elif case == "rebind":
        args += ["--expect-log", "CARRY_TEST_REBIND_H"]
    return args


def standalone():
    payload = '{CustomName:"Keepsake",Items:[{Slot:19b,id:"minecraft:emerald",count:7,components:{"minecraft:custom_name":"Lake","minecraft:custom_data":{proof:2127}}}]}'
    # Give slower worlds time to complete the explicit flush before SIGKILL.
    # Still require its acknowledgement in stage one and the full payload in stage two.
    return ["--kind", "server", "--cmd-delay", "2", "--post-cmd-wait", "12",
            "--server-cmd", "forceload add 104 104",
            "--server-cmd", 'setblock 104 125 104 minecraft:barrel{CustomName:"Keepsake"}',
            "--server-cmd", 'item replace block 104 125 104 container.19 with minecraft:emerald[minecraft:custom_name="Lake",minecraft:custom_data={proof:2127}] 7',
            "--server-cmd", "save-all flush", "--stage1-expect-log", "Saved the game",
            "--stage1-forbid-log", "Stopping server", "--restart-hard",
            "--restart-cmd", "forceload add 104 104", "--restart-cmd", "data get block 104 125 104",
            "--restart-cmd", f"execute if data block 104 125 104 {payload} run say RESTART_CHECKPOINT",
            "--restart-expect-log", "[Server] RESTART_CHECKPOINT"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted({"server", *ONE_PLAYER, *TWO_PLAYERS}))
    parser.add_argument("--timeout", type=int, default=1200)
    parser.add_argument("--mod", type=Path, default=ROOT / "mod")
    parser.add_argument("--hosts", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--render", choices=["auto", "software", "gpu", "headless"], default="auto")
    parser.add_argument("--handler-test", choices=["empty", "approved", "wrong-version", "wildcard"])
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--registry-build", action="store_true",
                        help="Ask Fleet to compile an extracted source directory with registry flags")
    args = parser.parse_args()
    if args.registry_build and not args.mod.is_dir():
        parser.error("--registry-build requires extracted source layers")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    command = ["marrow-fleet", "run", "--marrow-runtime", RUNTIME, "--hosts", args.hosts,
               "--mod", str(args.mod.resolve()), "--out-dir", str(out / "job"), "--timeout", str(args.timeout)]
    if args.registry_build:
        command.append("--registry-build")
    if args.case != "client":
        command += ["--level-type", "flat", "--level-seed", "2127026"]
    if args.handler_test:
        command += ["--server-expect-log", "CARRY_TEST_COUNTER_ACTIVE"]
        if args.handler_test != "empty":
            pin = {"approved": "carrytest-counter@0.1.0", "wrong-version": "carrytest-counter@0.1.1",
                   "wildcard": "carrytest-counter@*"}[args.handler_test]
            config = out / "carryon.bcfg"
            config.write_text(f'reviewed_handlers = "{pin}"\n')
            command += ["--mod-config", str(config)]
    if args.case == "server":
        command += standalone()
    else:
        solo = args.case == "client"
        size = (1280, 720) if solo else (960, 540)
        if args.case == "gallery":
            size = (1920, 1080)
        scene = Scene(solo=solo, size=size)
        partner = None
        if args.case in TWO_PLAYERS:
            partner = Scene("CarryB", size=size)
            TWO_PLAYERS[args.case](scene, partner)
        else:
            ONE_PLAYER[args.case](scene)
        command += expectations(args.case)
        path = out / "carry.json"
        scene.write(path)
        command += ["--render", args.render]
        if solo:
            command += ["--kind", "client", "--scenario", str(path)]
            if args.render == "software":
                # This host has no Vulkan device in software slots. Check
                # that the renderer actually falls back to working OpenGL.
                body = json.loads(path.read_text())
                body["allow_log_patterns"].append("Failed to create backend Vulkan")
                path.write_text(json.dumps(body, indent=2) + "\n")
                command += ["--expect-log", "Using graphics backend OpenGL"]
            for marker in scene.markers:
                command += ["--expect-log", "[Server] " + marker]
            for shot in scene.shots:
                command += ["--expect-shot", shot]
        else:
            command += ["--kind", "multiplayer", "--client", f"{scene.name}={path}",
                        "--mp-width", str(size[0]), "--mp-height", str(size[1])]
            if partner:
                path = out / "observer.json"
                partner.write(path)
                command += ["--client", f"{partner.name}={path}"]
            for error in ERRORS:
                command += ["--server-forbid-log", error]
    for error in ERRORS:
        command += ["--forbid-log", error]
    if not args.generate_only:
        subprocess.run(command, check=True)
        print(json.dumps(verify(out)))


if __name__ == "__main__":
    main()
