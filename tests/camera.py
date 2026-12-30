"""First- and third-person pose checks in different camera conditions."""

from scene import LANDING, SOURCE, START


def perspectives(s):
    s.platform()
    for kind in ("chest", "pig"):
        if kind == "chest":
            s.load()
        else:
            s.cmd('summon pig 101.5 100 103.5 {NoAI:1b,Tags:["cargo"],variant:"minecraft:temperate"}')
            s.wait(12)
        s.take((101.5, 100.3, 103.5))
        s.mass(85, kind + "_visible")
        s.turn()
        for key, fov in (("j", 70), ("k", 90), ("u", 110)):
            s.key(key)
            s.wait(16)
            s.shot(f"{kind}_{fov}")
            for _ in range(2):
                s.key("f5")
                s.wait(7)
            s.shot(f"{kind}_front_{fov}")
            s.key("f5")
            s.wait(8)
        s.turn(0, 60)
        s.shot(kind + "_looking_down")
        s.turn(0, -55)
        s.shot(kind + "_looking_up")
        s.cmd("fill 100 100 100 102 102 100 oak_planks")
        s.turn(180, 0)
        s.key("w", ticks=14)
        s.wait(12)
        s.shot(kind + "_wall_wide")
        s.key("j")
        s.wait(16)
        s.shot(kind + "_wall")
        s.cmd("fill 100 100 100 102 102 100 air")
        s.wait(12)
        s.turn(0, 0)
        s.key("f5")
        s.wait(10)
        s.key("f5")
        s.wait(8)
        s.key("left_shift", "down")
        s.wait(16)
        s.shot(kind + "_crouching")
        s.key("left_shift", "up")
        s.wait(15)
        s.shot(kind + "_standing")
        s.key("f5")
        s.wait(10)
        s.drop()
        s.mass(100, kind + "_finished")
        if kind == "chest":
            s.intact("set_down", LANDING, SOURCE)
            s.cmd(f"item replace block {LANDING} container.1 with air")
            s.cmd(f"setblock {LANDING} air")
            s.reset()
    s.check("positioned 103.5 100 101.5 if entity @e[tag=cargo,distance=..0.01]", "after_wall")
    s.shot("normal_hand")


def closeups(s, *, walls=False):
    s.platform()
    # Calibrate every shape, including the younger models with large heads.
    s.cmd("tp CarryA " + START)
    for kind in ("pig", "rabbit", "goat", "cow", "chicken", "sheep", "mooshroom"):
        for age in ("adult", "baby"):
            label = kind + "_" + age
            extra = ',variant:"minecraft:temperate"' if kind in ("pig", "chicken", "cow") else ""
            data = '{Tags:["model"],NoAI:1b,PersistenceRequired:1b' + extra
            if age == "baby":
                data += ",Age:-12000"
            s.cmd(f"summon {kind} 101.5 100 103.5 " + data + "}")
            s.wait(11)
            s.take((101.5, 100.13, 103.5))
            heavy = age == "adult" and kind in {"cow", "sheep", "mooshroom", "goat"}
            s.mass(70 if heavy else 85, label + "_held")
            if walls:
                s.cmd("fill 100 100 100 102 102 100 oak_planks")
                s.turn(180, 0)
                s.key("w", ticks=14)
                s.wait(12)
                for key, fov in (("u", 110), ("j", 70)):
                    s.key(key)
                    s.wait(15)
                    s.shot(f"{label}_wall_{fov}")
                s.mass(70 if heavy else 85, label + "_touching")
                s.cmd("fill 100 100 100 102 102 100 air")
                s.wait(10)
                s.drop()
            else:
                s.show(label)
                s.place_after_view_change(label)
            s.mass(100, label + "_down")
            s.check(f"positioned 103.5 100 101.5 if entity @e[type={kind},tag=model,distance=..0.01]", label + "_live")
            s.cmd("tp @e[tag=model] 120.5 100 100.5")
            s.cmd("tag @e[tag=model] remove model")
            s.wait(8)
            if walls:
                s.cmd("tp CarryA " + START)
                s.wait(10)
