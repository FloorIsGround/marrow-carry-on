#!/usr/bin/env python3
"""Cross-check Fleet artifacts against the requested scenario, including every player."""

import argparse
import json
from pathlib import Path
import re
import struct


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def png(path):
    with path.open("rb") as stream:
        head = stream.read(24)
    require(head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR", f"Invalid screenshot {path.name}")
    return struct.unpack(">II", head[16:24])


def shutdowns(directory, stages, expected):
    require(len(stages) == len(expected), "Unexpected number of server stages")
    for index, (stage, (mode, flush)) in enumerate(zip(stages, expected), start=1):
        require(stage["stage"] == index and stage["stop_mode"] == mode
                and isinstance(stage["exit_code"], int) and (stage["exit_code"] == 0) == (mode == "clean"),
                "Server did not shut down as requested")
        log = (directory / f"console-stage{index}.log").read_text(errors="replace")
        require(("Stopping server" in log) == (mode == "clean"), f"Unexpected shutdown in stage {index}")
        require(not flush or "Saved the game" in log, f"No save acknowledgement in stage {index}")


def markers(log, scenes):
    text = log.read_text(errors="replace")
    expected = []
    for scene in scenes:
        for step in scene["steps"]:
            cmd = (step["action"] if step["type"] == "act" else step).get("text", "")
            marker = re.search(r"run say (CARRY_OK_[A-Z0-9_]+)$", cmd)
            if marker:
                expected.append(marker[1])
    require(expected and len(expected) == len(set(expected)), "Missing or ambiguous assertions")
    found = set(re.findall(r"\[Server\] (CARRY_OK_[A-Z0-9_]+)\b", text))
    require(set(expected) == found, f"Unexpected or missing markers {found ^ set(expected)}")
    return len(found)


def restart_checks(directory, server, scenes):
    # Restart scenarios issue the server commands from the first player only.
    # Check each stage separately so a marker before a crash cannot pass a
    # check that was meant to verify the recovered world.
    groups = [[]]
    stops = []
    for step in scenes[0]["steps"]:
        if step["type"] == "restart_server":
            flush = step.get("flush", False) or any(s.get("text") == "save-all flush" for s in groups[-1])
            stops.append((step["mode"], flush))
            groups.append([])
        else:
            groups[-1].append(step)
    require(server.get("restarts", 0) == len(stops), "Unexpected restart count")
    if not stops:
        return
    shutdowns(directory, server["stages"], stops + [("clean", False)])
    for i, steps in enumerate(groups, start=1):
        markers(directory / f"console-stage{i}.log", [{"steps": steps}])


def verify_job(path, scenarios):
    root = path.parent
    data = read(path)
    require(data["ok"] and not data["errors"], f"Fleet failed for {path}")
    binary = data["clot"]
    require(binary and binary.endswith(".clot"), "Missing game binary")
    result = dict(kind=data["kind"], checks=0, steps=0, shots=0)
    if data["kind"] == "server":
        require(not scenarios and data["ready"], "Server did not start")
        require(data["stage_clots"] == [binary, binary] and data["restart_clot"] == binary,
                "Unexpected binary after restart")
        shutdowns(root, data["stages"], [("kill", True), ("clean", False)])
        last = (root / "console-stage2.log").read_text(errors="replace")
        require("[Server] RESTART_CHECKPOINT" in last, "Missing restart proof")
        result["checks"] = 3
    elif data["kind"] == "client":
        require(len(scenarios) == 1 and data["exit_code"] == 0, "Unexpected client exit")
        report = read(root / "report.json")
        scene, = scenarios
        row, = report["scenarios"]
        require(report["ok"] and report["version"] == "26.4.1" and row["scenario"] == scene["id"],
                "Unexpected client report")
        total = len(scene["steps"]) + len(scene["assertions"]) + int(scene["strict_logs"])
        require(row["total_steps"] == row["passed"] == len(row["results"]) == total and not row["failed"]
                and not row["skipped"] and row["aborted_at"] is None and all(r["ok"] for r in row["results"]),
                "Incomplete integrated run")
        result["steps"] = total
        for step in scene["steps"]:
            if step["type"] == "screenshot":
                png(root / step["save"])
                result["shots"] += 1
        result["checks"] = markers(root / "latest.log", scenarios)
    else:
        require(data["kind"] == "multiplayer" and scenarios, "Wrong job type")
        require(not data["server_vanilla"] and data["server"]["ready"] and data["server"]["exit_code"] == 0,
                "Missing modded server")
        require(set(data["clients"]) == {s["name"] for s in scenarios}, "Missing client")
        require(data["server_clot"] == data["client_clot"] == binary, "Different server and client builds")
        for scene in scenarios:
            name = scene["name"]
            row = data["clients"][name]
            require(row["ok"] and not row["errors"] and not row["trap_count"], f"Failed client {name}")
            require(row["steps_total"] == row["steps_passed"] == len(scene["steps"]), f"Skipped steps for {name}")
            sessions = 1 + sum(s["type"] == "reconnect" for s in scene["steps"])
            require(row["joins"] == row["disconnects"] == len(row["exit_codes"]) == sessions
                    and not any(row["exit_codes"]), f"Unexpected session count or exit for {name}")
            require(row["screenshots"] == scene["expect_shots"], f"Missing shots for {name}")
            for shot in row["screenshots"]:
                size = png(root / "clients" / name / shot)
                if "lane_chest.png" in scenarios[0]["expect_shots"]:
                    require(size == (1920, 1080), f"Unexpected gallery size for {shot}")
            result["steps"] += row["steps_passed"]
            result["shots"] += len(row["screenshots"])
        restart_checks(root / "server", data["server"], scenarios)
        result["checks"] = markers(root / "server" / "console.log", scenarios)
    return result


def verify(out):
    scenarios = [read(out / file) for file in ("carry.json", "observer.json") if (out / file).exists()]
    reports = sorted((out / "job").rglob("result.json"))
    require(reports, "No Fleet report")
    return [verify_job(report, scenarios) for report in reports]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="+", help="One or more case directories produced by fleet.py")
    for folder in parser.parse_args().out:
        print(folder.name, json.dumps(verify(folder)))
