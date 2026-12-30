"""Build a small set in a disposable flat world, entirely from game blocks."""

from random import Random

X, Y, Z = 104, -60, 104
STAND = f"{X + 0.5} {Y} {Z + 0.5} 0 8"
SOURCE = f"{X} {Y} {Z + 2}"
DEST = f"{X + 2} {Y} {Z}"


def at(x, y, z):
    return f"{X+x} {Y+y} {Z+z}"


class Farm:
    def __init__(self, scene):
        self.scene = scene
        self.random = Random(2127)

    def box(self, x, y, z, u, v, w, block, replace=""):
        self.scene.cmd(f"fill {at(x,y,z)} {at(u,v,w)} {block}{replace}", ms=4)

    def block(self, x, y, z, block):
        self.scene.cmd(f"setblock {at(x,y,z)} {block}", ms=4)

    def oak(self, x, z, height, species="oak"):
        leaf = species + "_leaves[persistent=true]"
        for y, radius in ((height - 2, 2), (height - 1, 2), (height, 1), (height + 1, 1)):
            r = radius
            self.box(x-r, y, z-r+1, x+r, y, z+r-1, leaf)
            self.box(x-r+1, y, z-r, x+r-1, y, z+r, leaf)
        self.box(x, 0, z, x, height-1, z, species + "_log")
        if species == "oak":
            self.block(x+1, height-3, z, "oak_log[axis=x]")
            self.box(x+2, height-3, z-1, x+3, height-2, z+1, leaf)

    def cottage(self, x, z, front, barn):
        # The door faces the centre of the farm. All dimensions are relative
        # to the centre of its threshold.
        def box(a, b, c, d, e, f, material):
            self.box(x+a, b, z-c*front, x+d, e, z-f*front, material)

        def block(a, b, c, material):
            self.block(x+a, b, z-c*front, material)

        facing = "south" if front > 0 else "north"
        frame = "stripped_spruce_log" if barn else "oak_log"
        wall = "red_terracotta" if barn else "smooth_sandstone"
        roof = "deepslate_tile" if barn else "spruce"
        box(-4, 0, 0, 4, 3, 6, wall)
        box(-3, 0, 1, 3, 3, 5, "air")
        box(-4, 0, 0, 4, 0, 0, "cobblestone")
        box(-4, 3, 0, 4, 3, 0, frame + "[axis=x]")
        for side in (-1, 1):
            box(4*side, 0, 0, 4*side, 3, 0, frame)
            box(4*side, 0, 6, 4*side, 3, 6, frame)
            box(4*side, 1, 2, 4*side, 2, 4, "glass_pane")
            box(2*side, 1, 0, 3*side, 2, 0, "glass_pane")
            box(2*side, 0, -1, 3*side, 0, -1, "spruce_slab[type=top]")
            block(3*side, 1, -1, "potted_poppy" if side == 1 else "potted_blue_orchid")
            block(2*side, 1, -1, "potted_fern")
        for i in range(5):
            h = 4 + i
            box(-4+i, h, 0, 4-i, h, 6, wall)
            for side, direction in ((-1, "east"), (1, "west")):
                a = (5 - i) * side
                box(a, h, -1, a, h, 7, f"{roof}_stairs[facing={direction}]")
                if i > 0:
                    block(a, h-1, -1, f"{roof}_stairs[half=top,facing={direction}]")
        box(0, 9, -1, 0, 9, 7, roof + "_slab")
        box(-1, 4, 0, 1, 4, 0, "dark_oak_log[axis=x]")
        box(0, 5, 0, 0, 6, 0, "glass_pane")
        block(0, 5, -1, "lantern")
        if barn:
            box(-1, 0, 0, 1, 2, 0, "dark_oak_planks")
            box(0, 0, 0, 0, 2, 0, "air")
            for k in (-1, 1):
                box(k, 0, -1, k, 2, -1, "stripped_birch_log")
            box(-1, 3, -1, 1, 3, -1, "stripped_birch_log[axis=x]")
        else:
            box(0, 0, 0, 0, 1, 0, "air")
            block(0, 0, 0, f"oak_door[facing={facing},half=lower]")
            block(0, 1, 0, f"oak_door[facing={facing},half=upper]")
            block(0, 2, -1, "spruce_slab[type=top]")
            box(-2, 6, 4, -2, 9, 4, "bricks")
            block(-2, 10, 4, "campfire")
        block(0, 2, 2, "glowstone")

    def patch(self, x, z, width, length):
        x1, z1 = x+width-1, z+length-1
        self.box(x, -1, z, x1, -1, z1, "farmland[moisture=7]")
        self.box(x+width//2, -1, z, x+width//2, -1, z1, "water")
        self.box(x, 0, z, x1, 0, z1, "wheat[age=7]")
        for i in range(width):
            if i != width//2:
                self.block(x+i, 0, self.random.randint(z, z1), "wheat[age=5]")

    def prepare(self):
        s = self.scene
        s.cmd("time set 2800")
        s.cmd("weather clear")
        s.cmd("scoreboard objectives add carry_mass dummy")
        s.cmd("forceload add 72 72 136 136", ms=1400)
        s.cmd("team add Orchard")
        s.cmd("team modify Orchard nametagVisibility never")
        s.cmd("team join Orchard @a")
        s.cmd("gamemode spectator CarryB")
        s.cmd("tp CarryB 104.5 -59 108.5 180 20")
        s.cmd("tp CarryA " + STAND)
        s.cmd("gamemode survival CarryA")
        # Framing trees and irregular low hedges hide the flat-world horizon.
        for edge in (-1, 1):
            for i in range(-32, 33, 4):
                height = self.random.randint(1, 4)
                j = self.random.randint(20, 26) * edge
                self.box(i, 0, j, i+5, height, j+3, "oak_leaves[persistent=true]")
                self.box(j, 0, i, j+2, height, i+4, "birch_leaves[persistent=true]")
        for x, z, h, kind in [
            (-12, 10, 7, "birch"), (-16, 5, 6, "oak"), (-10, 15, 6, "oak"),
            (-12, -5, 7, "oak"), (8, -12, 6, "oak"), (11, -7, 7, "birch"),
            (14, 3, 7, "oak"), (12, 12, 6, "oak"), (5, -8, 5, "birch"),
            (-3, 11, 5, "oak"), (2, -16, 6, "oak"), (-17, -12, 5, "birch"),
        ]:
            self.oak(x, z, h, kind)
        self.cottage(4, 12, -1, True)
        self.cottage(-4, -9, 1, False)
        self.patch(-11, 3, 7, 6)
        self.patch(5, -7, 5, 8)
        # A forked lane. The two landing cells rest on full, stable blocks.
        self.box(-1, -1, -8, 1, -1, 9, "coarse_dirt")
        self.box(-3, -1, -8, -1, -1, -5, "dirt_path")
        self.box(1, -1, 7, 4, -1, 11, "dirt_path")
        self.box(0, -1, -1, 4, -1, 1, "coarse_dirt")
        for z in range(-7, 9):
            if abs(z) > 2:
                self.block(self.random.randint(-1, 1), -1, z, "dirt_path")
            self.block(self.random.choice((-2, 2)), -1, z, "rooted_dirt")
            if z % 3 == 0:
                self.block(-1, -1, z, "gravel")
        for x, z, u, w in [(-4, -3, -4, 9), (-11, 2, -4, 2), (4, 2, 4, 6),
                           (4, 6, 11, 6), (4, -7, 4, -2), (4, -2, 10, -2),
                           (-11, -4, -4, -4)]:
            self.box(x, 0, z, u, 0, w, "oak_fence")
        for x, z in [(-4, 2), (4, 6), (4, -2), (-4, -4)]:
            self.block(x, 0, z, "spruce_log")
            self.block(x, 1, z, "lantern")
        for x, z in [(-7, -2), (6, 3), (7, 4), (5, 10), (-9, -6)]:
            self.box(x, 0, z, x+1, 0, z+1, "hay_block")
            self.block(x+1, 1, z, "hay_block[axis=x]")
        for x, z in [(3, 4), (-3, -2), (3, -4), (-3, 6), (-6, -3), (8, 1)]:
            for dz, flower in enumerate(["poppy", "oxeye_daisy", "cornflower"]):
                self.block(x, 0, z+dz, flower)
        for x, z in [(-5, 0), (-6, -1), (3, -6), (9, 5)]:
            self.block(x, 0, z, "short_grass")
        for x, z in [(8, 2), (8, 4), (-9, 0), (5, 5), (6, -9), (-3, 8)]:
            self.block(x, 0, z, "pumpkin")
        for x, z, animal in [(6, 2, "chicken"), (-8, 1, "sheep"), (10, 4, "pig")]:
            s.cmd(f'summon {animal} {at(x + .5, 0, z + .5)} {{NoAI:1b,Rotation:[{ -100 if animal == "sheep" else 80 }f,0f]}}')
        s.cmd("time set 3200")
        # Discard construction debris before measuring drops from gameplay.
        s.wait(12)
        s.cmd("kill @e[type=item]")
        s.wait(55)
        s.mass(100, "farm_ready")
        s.check("unless entity @e[type=item]", "clean_ground")
        s.check(f"if block {SOURCE} air if block {DEST} air", "clear_farm")


def compare(a, label):
    a.cmd("tp CarryA " + at(-1.45, 0, -1.45))
    a.wait(12)
    a.look(X + 1.45, Y + 0.45, Z + 1.45)
    a.wait(20)
    a.shot(label)
    a.cmd("tp CarryA " + STAND)
    a.wait(14)


def gallery(a, b, sync):
    sync(a, b, "both_here")
    a.cmd("seed", expect="[2127026]")
    Farm(a).prepare()
    a.load("chest", SOURCE)
    compare(a, "before")
    sync(a, b, "farm_ready")
    b.key("f1")
    for kind in ("chest", "pig", "chicken"):
        if kind != "chest":
            a.cmd(f'summon {kind} {at(0.5,0,2.5)} {{NoAI:1b,PersistenceRequired:1b,Tags:["subject"],variant:"minecraft:temperate"}}')
            a.wait(15)
        a.take((X+0.5, Y+0.24, Z+2.5))
        a.mass(85, kind + "_up")
        a.turn(0, 6)
        a.wait(22)
        a.shot("holding_" + kind)
        a.turn(-30, 3)
        a.wait(10)
        a.shot("lane_" + kind)
        a.turn(-15, -4)
        a.wait(12)
        a.shot("barn_" + kind)
        a.turn(0, 0)
        a.wait(22)
        sync(a, b, "actor_" + kind)
        for label, x, z, eye in [("three_quarter", 1.82, 2.23, 1.45), ("orchard", 2.22, 2.70, 1.53), ("front", 0.42, 2.70, 1.30),
                                  ("side", -1.42, 1.75, 1.44)]:
            b.cmd("tp CarryB " + at(x, eye - 1.62, z), ms=450)
            b.look(X+0.5, Y+0.95, Z+0.65)
            b.wait(10)
            b.shot(kind + "_" + label)
        sync(a, b, "crouch_" + kind)
        a.key("left_shift", "down")
        b.wait(16)
        b.shot(kind + "_sneaking")
        sync(a, b, "sneaking_" + kind)
        a.key("left_shift", "up")
        b.cmd("tp CarryB 104.5 -59 109.5 180 20")
        sync(a, b, "observed_" + kind)
        a.turn(0, 0)
        a.wait(15)
        a.key("f5")
        a.wait(8)
        a.key("f5")
        a.wait(20)
        a.shot("portrait_" + kind)
        a.turn(-15, 0)
        a.wait(12)
        a.shot("portrait_turn_" + kind)
        a.key("f5")
        a.wait(12)
        if kind == "pig":
            a.turn(0, 60)
            a.wait(8)
            a.shot("pig_down")
        a.drop(X+2.5, Y-0.01, Z+0.5)
        a.mass(100, kind + "_down")
        if kind == "chest":
            a.intact("farm_moved", DEST, SOURCE)
            compare(a, "after")
            a.cmd(f"item replace block {DEST} container.1 with air")
            a.cmd(f"setblock {DEST} air")
        else:
            a.check(f"positioned {at(2.5,0,0.5)} if entity @e[type={kind},tag=subject,distance=..0.01]", kind + "_delivered")
            a.cmd("tp @e[tag=subject] 116.5 -60 111.5")
            a.cmd("tag @e[tag=subject] remove subject")
            a.wait(10)
    a.load("barrel", SOURCE)
    a.take((X + 0.5, Y + 0.35, Z + 2.5))
    a.mass(85, "barrel_held")
    a.turn(180, 0)
    a.wait(14)
    b.cmd("tp CarryB " + at(2.8, 1.45 - 1.62, -1.55), ms=450)
    b.look(X + 0.5, Y + 0.98, Z - 0.65)
    sync(a, b, "walk_start")
    a.key("w", "down")
    a.wait(14)
    a.key("w", "up")
    b.wait(6)
    b.shot("walk_start")
    b.wait(3)
    b.shot("walk_middle")
    b.wait(3)
    b.shot("walk_end")
    sync(a, b, "walk_end")
    a.wait(8)
    a.check(f"positioned {at(0.5,0,0.5)} if entity @a[name=CarryA,distance=1.0..5.0]", "walking")
    a.mass(85, "still_carrying")
    a.cmd("tp CarryA " + STAND)
    a.wait(12)
    a.mass(100, "returned")
    a.intact("barrel_unchanged", SOURCE, DEST)
    sync(a, b, "farm_complete")
