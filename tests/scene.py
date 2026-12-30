"""Vanilla inputs, server assertions and synchronization shared by Fleet scenarios."""

import json

ERRORS = ["<--[HERE]", "TRAP_", "QUARANTINE", "SVC_ERR_", "CMD_EXEC_FAIL",
          "Could not verify the cleared staging", "world rejected container rollback",
          "Could not confirm source retirement"]
PROOF_STACK = 'minecraft:diamond[minecraft:custom_name="Moon",minecraft:custom_data={proof:2127}] 5'
PAYLOAD = ('{CustomName:"Lunch",Items:[{Slot:1b,id:"minecraft:diamond",count:5,'
           'components:{"minecraft:custom_name":"Moon","minecraft:custom_data":{proof:2127}}}]}')
SOURCE = "101 100 103"
LANDING = "103 100 101"
START = "101.5 100 101.5 0 24"
PIG = ('{NoAI:1b,PersistenceRequired:1b,Health:7.0f,Age:-12000,CustomName:"Hazel",'
       'Tags:["cargo"],UUID:[I;12127,512,891,17]}')
ID = "{UUID:[I;12127,512,891,17]}"
ANIMAL = 'if entity @e[type=pig,tag=cargo,distance=..0.01,nbt=' + ID + ']'


class Scene:
    def __init__(self, player="CarryA", *, solo=False, size=(960, 540)):
        self.name = player
        self.actor = "@p" if solo else player
        self.solo = solo
        self.center = tuple(n // 2 for n in size)
        self.steps = []
        self.markers = []
        self.shots = []

    def step(self, kind, **fields):
        self.steps.append(dict(type=kind, **fields))

    def wait(self, ticks=8):
        if self.solo:
            self.step("wait", ticks=ticks)
        else:
            self.step("wait", ms=50 * ticks)

    def cmd(self, text, *, expect=None, ms=100):
        if self.solo:
            self.step("cmd", text="/" + text)
        else:
            extra = {"expect_log": expect, "timeout_ms": 6000} if expect else {}
            self.step("server_cmd", text=text, wait_ms=ms, **extra)

    def check(self, condition, label):
        marker = "CARRY_OK_" + label.upper()
        if marker in self.markers:
            raise ValueError("Every assertion must have a unique marker")
        self.markers.append(marker)
        self.cmd(f"execute {condition} run say {marker}", expect="[Server] " + marker)

    def mass(self, value, label, who=None):
        target = who or self.actor
        self.cmd(f"execute store result score probe carry_mass run attribute {target} minecraft:movement_speed get 1000")
        self.check(f"if score probe carry_mass matches {value}", label)

    def control(self, kind, **fields):
        if self.solo:
            self.step("act", action=dict(type=kind, **fields))
        else:
            self.step(kind, **fields)

    def key(self, key, action="tap", ticks=2):
        self.control("key", key=key, action=action, hold_ticks=ticks)

    def click(self, button="right"):
        self.control("click", button=button, action="tap", hold_ticks=2,
                     x=self.center[0], y=self.center[1])
        self.wait(5)

    def look(self, x, y, z):
        self.control("look", at=[x, y, z])
        self.wait(7)

    def turn(self, yaw=0, pitch=0):
        self.control("look", yaw=yaw, pitch=pitch)
        self.wait(9)

    def shot(self, name):
        f = name + ".png"
        self.shots.append(f)
        if self.solo:
            self.step("screenshot", save=f, non_blank=True)
        else:
            self.step("screenshot", file=f)

    def take(self, xyz=(101.5, 100.4, 103.5), key="left_shift"):
        self.key(key, "down")
        self.wait(11)
        self.look(*xyz)
        self.wait(4)
        self.click()
        self.key(key, "up")
        self.wait(8)

    def drop(self, x=103.5, y=99.99, z=101.5):
        self.look(x, y, z)
        self.click()
        self.wait(7)

    def barrier(self, name):
        self.step("barrier", name=name, timeout_ms=180000)

    def platform(self):
        self.cmd("time set 2300")
        self.cmd("weather clear")
        self.cmd("difficulty peaceful")
        self.cmd("scoreboard objectives add carry_mass dummy")
        self.cmd("forceload add 96 96 127 111", ms=600)
        self.cmd("fill 96 99 96 127 99 111 smooth_stone")
        self.cmd(f"tp {self.actor} {START}")
        self.cmd(f"gamemode survival {self.actor}")
        self.wait(18)
        self.mass(100, "baseline")

    def reset(self):
        # Close any vanilla menu without dropping or replacing an inventory.
        self.cmd(f"tp {self.actor} 110.5 100 110.5 0 0", ms=280)
        self.wait(6)
        self.cmd(f"tp {self.actor} {START}", ms=250)
        self.wait(7)

    def load(self, block="chest", pos=SOURCE):
        self.cmd(f'setblock {pos} minecraft:{block}[facing=north]{{CustomName:"Lunch"}}')
        self.cmd(f"item replace block {pos} container.1 with {PROOF_STACK}")
        self.wait(8)

    def intact(self, label, source=SOURCE, dest=LANDING):
        self.check(f"if data block {source} {PAYLOAD} if block {dest} air unless entity @e[type=item]", label)

    def show(self, name):
        self.turn()
        self.shot(name + "_first")
        for _ in range(2):
            self.key("f5")
            self.wait(6)
        self.wait(7)
        self.shot(name + "_front")
        self.key("f5")
        self.wait(6)

    def place_after_view_change(self, label):
        # A timed pause can end before the first new camera frame on a slow
        # client. Confirm both the aim and the free landing before one click.
        self.step("wait", frames=4)
        self.look(103.5, 99.99, 101.5)
        self.step("wait", frames=3)
        self.cmd("data get entity CarryA Rotation")
        self.check("if entity @a[name=CarryA,y_rotation=-95..-85,x_rotation=25..50] "
                   "positioned 103 100 101 unless entity @e[dx=0,dy=1,dz=0]", label + "_clear_landing")
        self.click()
        self.wait(10)

    def write(self, path):
        if self.solo:
            body = dict(id="carryon_play", mc_versions=["26.4.1"], timeout_ms=240000,
                        strict_input=True, strict_logs=True,
                        allow_log_patterns=["Failed to fetch user properties",
                                            "Failed to fetch Realms feature flags", "MinecraftClientHttpException"],
                        world=dict(name="carryon_play", preset="superflat", mode="creative",
                                   cheats=True, time="noon", weather="clear", difficulty="peaceful"),
                        steps=self.steps, assertions=[dict(type="ring_counters", dropped_commands=0),
                                                    dict(type="logs_absent", patterns=ERRORS)])
        else:
            body = dict(name=self.name, expect_shots=self.shots, forbid_logs=ERRORS, steps=self.steps)
        path.write_text(json.dumps(body, indent=2) + "\n")


def both(a, b, name):
    a.barrier(name)
    b.barrier(name)


def pair(a, b):
    both(a, b, "online")
    a.platform()
    a.cmd("gamemode survival CarryB")
    a.cmd("tp CarryB 99.5 100 103.5 -90 23")
    a.load()
    both(a, b, "ready")
    b.wait(12)


def restart(a, b, label, mode, flush):
    both(a, b, "stop_" + label)
    a.step("restart_server", mode=mode, flush=flush, timeout_ms=120000)
    both(a, b, "reboot_" + label)
    for c in (a, b):
        c.step("reconnect")
        c.wait(18)
    both(a, b, "rejoined_" + label)
