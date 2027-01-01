"""Container variants, metadata, weight and transfer conditions."""

from scene import LANDING, SOURCE


def blocks(s, names):
    for block in names:
        s.load(block)
        s.take()
        s.mass(85, block + "_held")
        s.drop()
        s.intact(block + "_moved", LANDING, SOURCE)
        facing = "up" if block.endswith("shulker_box") else "down" if block == "hopper" else "west"
        s.check(f"if block {LANDING} {block}[facing={facing}]", block + "_placement")
        s.mass(100, block + "_after")
        s.cmd(f"item replace block {LANDING} container.1 with air")
        s.cmd(f"setblock {LANDING} air")


def catalog(s):
    s.platform()
    blocks(s, ("chest", "barrel", "furnace", "smoker", "blast_furnace"))
    variants = {
        "pig": 'variant:"minecraft:cold"',
        "cow": 'variant:"minecraft:warm"',
        "sheep": "Color:14b",
        "rabbit": "RabbitType:1",
        "chicken": 'variant:"minecraft:cold"',
        "mooshroom": 'Type:"brown"',
        "goat": "HasLeftHorn:0b",
    }
    for i, (kind, visual) in enumerate(variants.items()):
        uuid = f"[I;12127,1024,501,{i + 10}]"
        s.cmd(f'summon {kind} 101.5 100 103.5 {{NoAI:1b,PersistenceRequired:1b,UUID:{uuid},Tags:["cargo"],CustomName:"Hazel",{visual}}}')
        s.wait(10)
        s.cmd('execute store result score before carry_mass run attribute @e[tag=cargo,limit=1] minecraft:movement_speed get 1000')
        s.take((101.5, 100.24, 103.5))
        s.mass(85 if kind in {"pig", "rabbit", "chicken"} else 70, kind + "_held")
        s.cmd('execute store result score frozen carry_mass run attribute @e[tag=cargo,limit=1] minecraft:movement_speed get 1000')
        s.check("if score frozen carry_mass matches 0", kind + "_still")
        s.show(kind)
        s.place_after_view_change(kind)
        s.mass(100, kind + "_released")
        s.cmd('execute store result score after carry_mass run attribute @e[tag=cargo,limit=1] minecraft:movement_speed get 1000')
        s.check("if score after carry_mass = before carry_mass", kind + "_restored")
        s.check(f'positioned 103.5 100 101.5 if entity @e[distance=..0.01,type={kind},nbt={{CustomName:"Hazel",UUID:{uuid},{visual}}}]', kind + "_unchanged")
        s.cmd("tp @e[tag=cargo,limit=1] 119.5 100 105.5")
        s.cmd("tag @e[tag=cargo] remove cargo")
        s.wait(6)


def machinery(s):
    s.platform()
    blocks(s, ("trapped_chest", "dropper", "dispenser", "hopper", "shulker_box"))


def dyes(s):
    s.platform()
    colors = ("white orange magenta light_blue yellow lime pink gray light_gray "
              "cyan purple blue brown green red black").split()
    blocks(s, (color + "_shulker_box" for color in colors))


def stacks(s):
    s.platform()
    # Both the visible name and opaque stacked contents must survive. Include
    # nested item data, nonstackable equipment and realistic loads.
    for occupied, weight in ((7, 70), (8, 70), (18, 55), (19, 55), (27, 40)):
        label = f"load_{occupied}_"
        slots = [
            '{Slot:0b,id:"minecraft:diamond_sword",count:1,components:{"minecraft:damage":51,'
            '"minecraft:custom_name":"Blade","minecraft:enchantments":{"minecraft:sharpness":3}}}',
            '{Slot:1b,id:"minecraft:blue_shulker_box",count:1,components:{"minecraft:container":'
            '[{slot:8,item:{id:"minecraft:emerald",count:61,components:{"minecraft:custom_data":'
            '{marker:78,detail:{label:"Inside",array:[I;1,-2,3]}}}}}]}}',
            '{Slot:2b,id:"minecraft:bundle",count:1,components:{"minecraft:bundle_contents":'
            '[{id:"minecraft:paper",count:11,components:{"minecraft:custom_name":"Notes"}}]}}',
        ]
        for i in range(3, occupied):
            slots.append(f'{{Slot:{i}b,id:"minecraft:redstone",count:{i + 2}}}')
        payload = '{CustomName:"Potluck",Items:[' + ",".join(slots) + "]}"
        s.cmd(f"setblock {SOURCE} barrel[facing=north]" + payload)
        s.wait(10)
        s.check(f"if data block {SOURCE} {payload}", label + "fixture")
        s.take()
        s.mass(weight, label + "weight")
        s.drop()
        s.mass(100, label + "released")
        s.check(f"if data block {LANDING} {payload} if block {SOURCE} air unless entity @e[type=item]", label + "all_slots")
        s.cmd(f"execute store result score slots carry_mass run data get block {LANDING} Items")
        s.check(f"if score slots carry_mass matches {occupied}", label + "count")
        s.cmd(f"data remove block {LANDING} Items")
        s.cmd(f"setblock {LANDING} air")
        s.wait(10)


def weights(s):
    s.platform()

    def check(kind, label, payload, speed):
        s.cmd(f"setblock {SOURCE} {kind}[facing=north]" + payload)
        s.wait(9)
        s.check(f"if data block {SOURCE} {payload}", label + "_fixture")
        s.take()
        s.mass(speed, label + "_weight")
        s.drop()
        s.check(f"if data block {LANDING} {payload} if block {SOURCE} air unless entity @e[type=item]", label + "_delivered")
        s.mass(100, label + "_unloaded")
        s.cmd(f"data remove block {LANDING} Items")
        s.cmd(f"setblock {LANDING} air")
        s.wait(8)

    # Equal stacks in different block types and different amounts per slot.
    for block, n, count, speed in [
        ("barrel", 7, 1, 85), ("barrel", 8, 64, 70), ("chest", 18, 1, 70),
        ("barrel", 19, 64, 70), ("chest", 19, 64, 55), ("shulker_box", 19, 1, 70),
        ("shulker_box", 20, 1, 55), ("barrel", 27, 1, 55),
        ("hopper", 5, 1, 85), ("dispenser", 9, 1, 70), ("dropper", 8, 1, 70),
        ("trapped_chest", 27, 1, 55),
    ]:
        slots = [f'{{Slot:{i}b,id:"minecraft:redstone",count:{count}}}' for i in range(n)]
        check(block, f"{block}_{n}", "{Items:[" + ",".join(slots) + "]}", speed)

    # Only one occupied slot. Vary information on the same stack.
    for n, speed in [(2, 85), (3, 70), (7, 70), (8, 55), (13, 40), (17, 40), (18, 25), (26, 25)]:
        pad = ",".join(['"' + "e" * 100 + '"'] * n)
        payload = ('{Items:[{Slot:0b,id:"minecraft:dirt",count:1,'
                   'components:{"minecraft:custom_data":{pad:[' + pad + ']}}}]}')
        check("barrel", f"single_{n}", payload, speed)


def sites(s):
    s.platform()
    # Vanilla handles unaccepted clicks. The test clears each temporary
    # fixture only after checking its source and closing any vanilla menu.
    s.cmd(f"setblock {SOURCE} furnace[facing=north]")
    s.cmd(f"item replace block {SOURCE} container.0 with raw_iron 9")
    s.cmd(f"item replace block {SOURCE} container.1 with coal 4")
    s.wait(12)
    s.check(f"if block {SOURCE} furnace[lit=true]", "active_fixture")
    s.take()
    s.mass(100, "no_lit_furnace")
    s.check(f"if block {SOURCE} furnace[lit=true] if items block {SOURCE} container.0 raw_iron if block {LANDING} air",
            "active_furnace_safe")
    s.reset()
    s.cmd(f"setblock {SOURCE} air")
    s.cmd("kill @e[type=item]")
    s.cmd(f'setblock {SOURCE} barrel{{LootTable:"minecraft:chests/simple_dungeon"}}')
    s.check(f"if data block {SOURCE} LootTable", "loot_fixture")
    s.take()
    s.mass(100, "unopened_loot")
    s.check(f"if block {SOURCE} barrel if block {LANDING} air", "loot_stays")
    s.reset()
    s.cmd(f"setblock {SOURCE} air")
    s.cmd("kill @e[type=item]")
    s.cmd(f"setblock {SOURCE} chest[waterlogged=true]")
    s.wait(8)
    s.check(f"if block {SOURCE} chest[waterlogged=true]", "wet_fixture")
    s.take()
    s.mass(100, "waterlogged")
    s.check(f"if block {SOURCE} chest[waterlogged=true]", "wet_stays")
    s.reset()
    s.cmd("fill 96 100 96 111 101 111 air")
    s.cmd("kill @e[type=item]")
    s.wait(15)
    s.load()
    s.cmd('data modify storage carrytest:pad text set value ["' + 'q' * 96 + '"]')
    for _ in range(9):
        s.cmd("data modify storage carrytest:pad text append from storage carrytest:pad text[]")
    path = 'Items[0].components."minecraft:custom_data".payload'
    s.cmd(f"data modify block {SOURCE} {path} set from storage carrytest:pad text")
    s.check(f"if data block {SOURCE} {path}[511]", "large_fixture")
    s.take()
    s.mass(100, "no_truncation")
    s.check(f"if data block {SOURCE} {path}[511] if block {LANDING} air", "large_intact")
    s.reset()
    s.cmd(f"data remove block {SOURCE} {path}")
    s.wait(10)
    s.intact("after_removing_padding")
    s.take()
    s.mass(85, "retry_normal_size")
    s.drop()
    s.intact("small_after_large", LANDING, SOURCE)
    s.mass(100, "released_after_rejection")


def menu(s, *, deny_first=False):
    """Use the relocated inventory through the normal player menu in both directions."""
    s.platform()
    s.load()
    s.take()
    s.mass(85, "menu_held")
    if deny_first:
        # The east edge is x=103. The player and the original are inside.
        # Keep the same aim through both refusals and the final placement.
        s.cmd("worldborder center 101.0 102.5")
        s.cmd("worldborder set 4")
        s.wait(16)
        s.look(103.5, 99.99, 101.5)
        s.check("if entity @a[name=CarryA,y_rotation=-95..-85,x_rotation=25..50]", "facing_denied_site")
        s.click()
        s.wait(10)
        s.mass(85, "denied_still_held")
        s.intact("denied_stack_unchanged")
        s.shot("denied")
        s.cmd("worldborder set 1024")
        s.cmd("setblock 104 100 101 hopper")
        s.wait(12)
        s.click()
        s.wait(10)
        s.mass(85, "unsafe_still_held")
        s.intact("unsafe_stack_unchanged")
        s.check("if block 104 100 101 hopper unless data block 104 100 101 Items[0]", "hopper_still_empty")
        s.cmd("setblock 104 100 101 air")
        s.wait(12)
        s.click()
        s.wait(10)
    else:
        s.drop()
    s.mass(100, "before_open")
    s.intact("menu_arrived", LANDING, SOURCE)
    s.check(f"if block {LANDING} chest[facing=west,type=single]", "menu_facing")
    s.look(103.5, 100.4, 101.5)
    s.click()
    s.wait(14)
    s.shot("open_destination")
    # A single chest has 27 slots, followed by the player's main inventory.
    owned = ('{Inventory:[{Slot:9b,id:"minecraft:diamond",count:5,'
             'components:{"minecraft:custom_name":"Moon","minecraft:custom_data":{proof:2127}}}]}')
    for i in (1, 27):
        s.step("click_menu_slot", slot=i)
        s.wait(8)
    s.check(f"if data entity CarryA {owned} unless data block {LANDING} Items[0] "
            f"if block {SOURCE} air unless entity @e[type=item]", "retrieved_exact_stack")
    for i in (27, 1):
        s.step("click_menu_slot", slot=i)
        s.wait(8)
    s.key("escape")
    s.wait(18)
    s.intact("returned_stack", LANDING, SOURCE)
    s.check("unless items entity CarryA inventory.* diamond", "no_extra_in_player_inventory")
    s.take((103.5, 100.4, 101.5))
    s.mass(85, "menu_reacquired")
    s.drop(101.5, 99.99, 103.5)
    s.intact("moved_back", SOURCE, LANDING)
    s.mass(100, "menu_free")


def bulk(s):
    """Carry a stack with over 30 KiB of data, then check it after a server crash."""
    s.platform()
    s.load("barrel")
    s.cmd('data modify storage carrytest:pad text set value ["' + 'z' * 122 + '"]')
    for _ in range(8):
        s.cmd("data modify storage carrytest:pad text append from storage carrytest:pad text[]")
    field = 'Items[0].components."minecraft:custom_data".payload'
    s.cmd(f"data modify block {SOURCE} {field} set from storage carrytest:pad text")
    s.cmd(f"data modify storage carrytest:pad expected set from block {SOURCE} Items")
    s.check(f"if data block {SOURCE} {field}[255]", "bulk_fixture")
    s.wait(12)
    s.take()
    s.mass(25, "bulk_held")
    s.drop()
    s.mass(100, "bulk_released")
    s.intact("bulk_moved", LANDING, SOURCE)
    s.cmd("save-all flush", expect="Saved the game")
    s.step("restart_server", mode="kill", flush=False, timeout_ms=120000)
    s.step("reconnect")
    s.wait(18)
    s.mass(100, "bulk_rejoined")
    s.intact("bulk_persisted", LANDING, SOURCE)
    s.check(f"if data block {LANDING} {field}[255]", "bulk_complete")
    # A data replacement only succeeds when it makes a change. Prove that the
    # comparison has two non-empty inputs first, then require matching NBT values.
    s.check(f"if data storage carrytest:pad expected[0].components.\"minecraft:custom_data\".payload[255] "
            f"if data block {LANDING} Items[0]", "both_exist")
    s.cmd(f"execute store success score changed carry_mass run data modify storage carrytest:pad expected "
          f"set from block {LANDING} Items")
    s.check("if score changed carry_mass matches 0", "bulk_equal")


def sections(s):
    """A section boundary inside a negative chunk is legal. Its east edge is not."""
    s.platform()
    origin, high, east = "-98 111 -103", "-100 112 -105", "-96 111 -105"
    start = "-97.5 111 -104.5 0 24"
    s.cmd("forceload add -112 -112 -81 -97", ms=700)
    s.cmd("fill -112 110 -112 -81 110 -97 smooth_stone")
    s.cmd("setblock -100 111 -105 smooth_stone")
    s.cmd(f"tp CarryA {start}")
    s.wait(30)
    s.load("chest", origin)
    s.take((-97.5, 111.4, -102.5))
    s.mass(85, "negative_held")
    s.drop(-95.5, 110.99, -104.5)
    s.mass(85, "negative_edge_denied")
    s.intact("negative_edge_unchanged", origin, east)
    s.drop(-99.5, 111.99, -104.5)
    s.mass(100, "placed_above_seam")
    s.intact("higher_section", high, origin)
    s.check(f"if block {high} chest[type=single] if block {east} air", "no_spare_shell")
    s.step("restart_server", mode="kill", flush=True, timeout_ms=120000)
    s.step("reconnect")
    s.wait(20)
    s.intact("both_sections_persisted", high, origin)
    s.cmd(f"tp CarryA {start}")
    s.wait(18)
    s.take((-99.5, 112.4, -104.5))
    s.mass(85, "higher_pickup")
    s.drop(-97.5, 110.99, -102.5)
    s.mass(100, "lower_release")
    s.intact("negative_round_trip", origin, high)
    s.check(f"if block {origin} chest[type=single] if block {east} air", "no_crossing")


def empty(s):
    """Check empty containers, which can omit the inventory list entirely."""
    s.platform()
    for kind in ("chest", "trapped_chest", "barrel", "furnace", "smoker", "blast_furnace",
                 "hopper", "dropper", "dispenser", "shulker_box", "red_shulker_box"):
        s.cmd(f"setblock {SOURCE} {kind}[facing=north]")
        s.wait(10)
        s.take()
        s.mass(85, kind + "_empty_held")
        s.drop()
        s.mass(100, kind + "_empty_free")
        s.check(f"if block {LANDING} {kind} if block {SOURCE} air unless data block {LANDING} Items[0] "
                f"unless data block {LANDING} CustomName unless entity @e[type=item]", kind + "_empty_delivered")
        s.cmd(f"setblock {LANDING} air")
        s.wait(6)


def double_chest(s):
    """Verify real MC 26.4.1 double-chest split, side-click reconnect, floor reconnect, sneak-single, and mismatch safety."""
    s.platform()
    left_item = 'minecraft:diamond[minecraft:custom_name="LeftGem",minecraft:custom_data={half:1}] 5'
    right_item = 'minecraft:emerald[minecraft:custom_name="RightGem",minecraft:custom_data={half:2}] 7'
    left_nbt = '{Items:[{Slot:0b,id:"minecraft:diamond",count:5,components:{"minecraft:custom_name":"LeftGem","minecraft:custom_data":{half:1}}}]}'
    right_nbt = '{Items:[{Slot:0b,id:"minecraft:emerald",count:7,components:{"minecraft:custom_name":"RightGem","minecraft:custom_data":{half:2}}}]}'

    # 1. Start with a real 54-slot double chest facing north: left at (101,100,103), right at (102,100,103).
    s.cmd("setblock 101 100 103 chest[facing=north,type=left]")
    s.cmd("setblock 102 100 103 chest[facing=north,type=right]")
    s.cmd(f"item replace block 101 100 103 container.0 with {left_item}")
    s.cmd(f"item replace block 102 100 103 container.0 with {right_item}")
    s.wait(10)
    s.check(f"if block 101 100 103 chest[facing=north,type=left] if block 102 100 103 chest[facing=north,type=right] "
            f"if data block 101 100 103 {left_nbt} if data block 102 100 103 {right_nbt}", "double_fixture")

    # 2. Pick up the left half and set it down away at (100,100,101).
    s.take((101.5, 100.4, 103.5))
    s.mass(85, "left_half_held")
    s.drop(100.5, 99.99, 101.5)
    s.mass(100, "left_half_split_placed")
    s.check(f"if block 101 100 103 air if block 102 100 103 chest[facing=north,type=single] "
            f"if block 100 100 101 chest[type=single] if data block 102 100 103 {right_nbt} "
            f"if data block 100 100 101 {left_nbt} unless entity @e[type=item]", "split_preserved_both")

    # 3. Stand west of (102,100,103) at (100.0,100,103.5), pick up (100,100,101), then look EAST
    #    (perpendicular to north!) and right-click the WEST side face of (102,100,103) WITHOUT sneaking!
    s.cmd(f"tp {s.actor} 100.0 100 103.5 180 24")
    s.wait(12)
    s.take((100.5, 100.4, 101.5))
    s.mass(85, "re_carried")
    s.look(102.0625, 100.44, 103.5)
    s.click()
    s.wait(10)
    s.mass(100, "side_click_placed")
    s.check(f"if block 100 100 101 air if block 101 100 103 chest[facing=north,type=left] "
            f"if block 102 100 103 chest[facing=north,type=right] "
            f"if data block 101 100 103 {left_nbt} if data block 102 100 103 {right_nbt} "
            f"unless entity @e[type=item]", "side_click_reconnected")

    # 4. Open the reconnected 54-slot double chest menu in real Minecraft and verify BOTH halves are accessible!
    s.cmd(f"tp {s.actor} 101.5 100 101.5 0 24")
    s.wait(10)
    s.look(101.5, 100.4, 103.5)
    s.click()
    s.wait(14)
    # In a 54-slot double chest facing north, right half (102,100,103) is top 27 slots (0..26),
    # left half (101,100,103) is bottom 27 slots (27..53), and player inventory starts at slot 54.
    s.step("click_menu_slot", slot=0)
    s.wait(6)
    s.step("click_menu_slot", slot=54)
    s.wait(6)
    s.step("click_menu_slot", slot=27)
    s.wait(6)
    s.step("click_menu_slot", slot=55)
    s.wait(6)
    s.key("escape")
    s.wait(14)
    owned_both = ('{Inventory:['
                  '{id:"minecraft:diamond",count:5,components:{"minecraft:custom_name":"LeftGem","minecraft:custom_data":{half:1}}},'
                  '{id:"minecraft:emerald",count:7,components:{"minecraft:custom_name":"RightGem","minecraft:custom_data":{half:2}}}'
                  ']}')
    s.check(f"if data entity CarryA {owned_both} "
            "unless data block 101 100 103 Items[0] unless data block 102 100 103 Items[0]", "double_menu_both_halves")

    # 5. Mismatched type safety: carried chest placed on side of trapped_chest stays single.
    s.cmd("clear CarryA")
    s.cmd("setblock 101 100 103 air")
    s.cmd("setblock 102 100 103 air")
    s.cmd("setblock 103 100 101 chest[facing=north,type=single]")
    s.cmd(f"item replace block 103 100 101 container.0 with {left_item}")
    s.cmd("setblock 105 100 103 trapped_chest[facing=north,type=single]")
    s.cmd(f"item replace block 105 100 103 container.0 with {right_item}")
    s.cmd(f"tp {s.actor} 103.0 100 103.5 180 24")
    s.wait(12)
    s.take((103.5, 100.4, 101.5))
    s.mass(85, "mismatch_held")
    s.look(105.0625, 100.44, 103.5)
    s.click()
    s.wait(10)
    s.mass(100, "mismatch_placed")
    s.check(f"if block 104 100 103 chest[type=single] if block 105 100 103 trapped_chest[type=single] "
            f"if data block 104 100 103 {left_nbt} if data block 105 100 103 {right_nbt}", "mismatch_stays_single")

    # 6. Sneak floor placement beside a matching single chest stays single; normal floor placement auto-connects.
    s.cmd("setblock 105 100 103 air")
    s.cmd("setblock 105 100 103 chest[facing=north,type=single]")
    s.cmd(f"item replace block 105 100 103 container.0 with {right_item}")
    s.cmd(f"tp {s.actor} 105.5 100 101.5 0 24")
    s.wait(12)
    s.take((104.5, 100.4, 103.5))
    s.mass(85, "floor_held")
    s.key("left_shift", "down")
    s.wait(10)
    s.look(106.5, 99.99, 103.5)
    s.click()
    s.key("left_shift", "up")
    s.wait(10)
    s.mass(100, "sneak_floor_placed")
    s.check(f"if block 105 100 103 chest[facing=north,type=single] if block 106 100 103 chest[facing=north,type=single] "
            f"if data block 105 100 103 {right_nbt} if data block 106 100 103 {left_nbt}", "sneak_floor_stays_single")

    s.take((106.5, 100.4, 103.5))
    s.mass(85, "normal_floor_held")
    s.drop(104.5, 99.99, 103.5)
    s.mass(100, "normal_floor_placed")
    s.check(f"if block 104 100 103 chest[facing=north,type=left] if block 105 100 103 chest[facing=north,type=right] "
            f"if data block 104 100 103 {left_nbt} if data block 105 100 103 {right_nbt} "
            f"unless entity @e[type=item]", "normal_floor_reconnected")
