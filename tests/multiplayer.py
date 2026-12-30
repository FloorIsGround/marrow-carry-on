"""Two players share a server across contention, disconnects and restarts."""

from scene import ANIMAL, LANDING, PAYLOAD, PIG, SOURCE, START, both, pair, restart


def contested(a, b):
    pair(a, b)
    a.take()
    a.mass(85, "owner")
    a.turn(-35, 0)
    both(a, b, "held")
    b.look(101.5, 101.1, 101.5)
    b.wait(16)
    b.shot("observer_sees_cargo")
    b.take()
    b.mass(100, "contest_denied")
    b.mass(85, "owner_unchanged", "CarryA")
    b.intact("after_contest")
    b.click("left")
    b.wait(8)
    b.intact("mining_denied")
    both(a, b, "contested")
    b.step("disconnect")
    both(a, b, "observer_left")
    a.mass(85, "still_held")
    b.step("reconnect")
    b.look(101.5, 101.0, 101.5)
    b.wait(54)
    b.shot("late_join")
    both(a, b, "observer_back")
    a.step("disconnect")
    both(a, b, "carrier_left")
    b.wait(12)
    b.intact("left_anchor")
    b.shot("no_ghost")
    b.take()
    b.mass(85, "new_owner")
    both(a, b, "new_hold")
    a.step("reconnect")
    a.wait(30)
    a.mass(100, "old_owner_clear")
    a.mass(85, "new_owner_still_held", "CarryB")
    both(a, b, "old_owner_back")
    b.drop(99.5, 99.99, 101.5)
    b.mass(100, "released_by_second_player")
    b.intact("moved_by_second_player", "99 100 101", SOURCE)
    both(a, b, "finished")


def durability(a, b):
    pair(a, b)
    a.take()
    a.mass(85, "before_kill")
    a.intact("before_crash")
    restart(a, b, "holding", "kill", True)
    a.mass(100, "no_saved_modifier")
    a.intact("after_crash")
    a.cmd(f"tp CarryA {START}")
    a.wait(10)
    a.take()
    a.mass(85, "reacquired_after_kill")
    a.drop()
    a.mass(100, "commit_before_clean_stop")
    a.intact("placed_before_restart", LANDING, SOURCE)
    restart(a, b, "placed", "clean", False)
    a.intact("saved_once", LANDING, SOURCE)
    a.cmd(f"tp CarryA {START}")
    a.wait(12)
    a.take((103.5, 100.4, 101.5))
    a.mass(85, "return_trip")
    a.drop(101.5, 99.99, 103.5)
    a.intact("returned_before_kill")
    restart(a, b, "unflushed", "kill", False)
    a.cmd("scoreboard players set copies carry_mass 0")
    # Either full chunk save is legal. A second shell, even an empty one,
    # is not. Also require the saved slot to be the only stack in the chest.
    for pos, other in ((SOURCE, LANDING), (LANDING, SOURCE)):
        a.cmd(f"execute if block {pos} chest[type=single] if data block {pos} {PAYLOAD} "
              f"unless data block {pos} Items[1] if block {other} air "
              "run scoreboard players add copies carry_mass 1")
    a.check("if score copies carry_mass matches 1 unless entity @e[type=item]", "unflushed_conservation")
    a.mass(100, "no_saved_weight")
    a.shot("recovered")
    both(a, b, "finished")


def shared(s, b):
    pair(s, b)
    b.look(101.5, 100.4, 103.5)
    b.click()
    b.wait(12)
    b.shot("active_viewer")
    both(s, b, "menu")
    s.take()
    s.mass(100, "occupied_menu")
    s.intact("active_viewer_safe")
    both(s, b, "first_refused")
    s.reset()
    b.cmd("tp CarryB 110.5 100 110.5")
    b.wait(12)
    b.cmd("tp CarryB 99.5 100 103.5 -90 23")
    both(s, b, "closed")
    s.wait(16)
    s.take()
    s.mass(85, "after_menu")
    s.drop()
    s.mass(100, "after_close")
    s.intact("moved_after_close", LANDING, SOURCE)
    s.cmd(f"item replace block {LANDING} container.1 with air")
    s.cmd(f"setblock {LANDING} air")
    s.cmd("summon pig 101.5 100 103.5 " + PIG)
    s.wait(15)
    s.take((101.5, 100.23, 103.5))
    s.mass(85, "holds_animal")
    s.turn(0, 0)
    both(s, b, "pig_held")
    b.look(101.5, 100.98, 101.5)
    b.wait(15)
    b.shot("animal_observer")
    b.take((101.5, 100.23, 103.5))
    b.mass(100, "animal_contested")
    b.mass(85, "animal_owner", "CarryA")
    b.click("left")
    b.wait(9)
    b.check('if data entity @e[tag=cargo,limit=1] {CustomName:"Hazel",Health:7.0f}', "no_hit")
    both(s, b, "still_reserved")
    s.step("disconnect")
    both(s, b, "owner_left")
    b.wait(16)
    b.check("positioned 101.5 100 103.5 " + ANIMAL, "mob_stays_on_exit")
    b.take((101.5, 100.23, 103.5))
    b.mass(85, "pig_recovered")
    b.drop(99.5, 99.99, 101.5)
    b.mass(100, "new_holder_free")
    b.check("positioned 99.5 100 101.5 " + ANIMAL, "pig_released_by_observer")
    both(s, b, "done")


def animal_restart(a, b):
    both(a, b, "online")
    a.platform()
    a.cmd("tp CarryB 99.5 100 103.5 -90 23")
    a.cmd("summon pig 101.5 100 103.5 " + PIG)
    a.wait(30)
    a.cmd("execute store result score initial carry_mass run attribute @e[tag=cargo,limit=1] minecraft:movement_speed get 1000")
    a.take((101.5, 100.23, 103.5))
    a.mass(85, "mob_before_failure")
    a.check("positioned 101.5 100 103.5 " + ANIMAL, "mob_before_crash")
    restart(a, b, "animal", "kill", True)
    a.mass(100, "mob_owner_recovered")
    a.cmd("execute store result score recovered carry_mass run attribute @e[tag=cargo,limit=1] minecraft:movement_speed get 1000")
    a.check("if score initial carry_mass = recovered carry_mass", "no_saved_mob_modifiers")
    a.check("positioned 101.5 100 103.5 " + ANIMAL, "mob_after_failure")
    a.cmd("tp CarryA " + START)
    a.wait(24)
    a.take((101.5, 100.23, 103.5))
    a.mass(85, "mob_held_again")
    a.drop()
    a.mass(100, "mob_returned")
    a.check("positioned 103.5 100 101.5 " + ANIMAL, "mob_placed")
    restart(a, b, "released", "clean", False)
    a.check("positioned 103.5 100 101.5 " + ANIMAL, "mob_saved_once")
    a.cmd("execute store result score live carry_mass if entity @e[tag=cargo]")
    a.check("if score live carry_mass matches 1", "one_after_restart")
    both(a, b, "finished")


def stack(s, b):
    both(s, b, "online")
    s.platform()
    s.cmd("tp CarryB 99.5 100 102.5 -90 15")
    s.cmd('summon chicken 101.5 100 103.5 {NoAI:1b,Tags:["rider"],PersistenceRequired:1b,CustomName:"Wren",UUID:[I;2201,0,0,1]}')
    s.cmd('summon pig 103.5 100 101.5 {NoAI:1b,Tags:["taxi"],PersistenceRequired:1b,CustomName:"Loam",UUID:[I;2201,0,0,2]}')
    s.wait(24)
    s.take((101.5, 100.3, 103.5))
    s.mass(85, "chicken_hold")
    s.cmd("setblock 103 102 101 stone")
    s.wait(10)
    s.drop(103.5, 100.4, 101.5)
    s.mass(85, "low_ceiling")
    s.check("positioned 101.5 100 103.5 if entity @e[tag=rider,distance=..0.01]", "blocked_rider_safe")
    s.cmd("setblock 103 102 101 air")
    s.wait(13)
    s.drop(103.5, 100.4, 101.5)
    s.wait(8)
    s.shot("pig_and_chicken")
    s.mass(100, "mounted")
    for i in ("now", "reloaded"):
        s.cmd("scoreboard players set mounted carry_mass 0")
        s.cmd("execute as @e[tag=rider,limit=1] on vehicle if entity @s[tag=taxi] run scoreboard players set mounted carry_mass 1")
        s.check("if score mounted carry_mass matches 1", i + "_passenger")
        for tag, kind, uuid in (("rider", "chicken", 1), ("taxi", "pig", 2)):
            s.cmd(f"execute store result score live carry_mass if entity @e[tag={tag}]")
            s.check(f"if score live carry_mass matches 1 if entity @e[type={kind},tag={tag},nbt={{UUID:[I;2201,0,0,{uuid}]}}]", i + "_" + kind)
        if i == "now":
            s.take((103.5, 100.3, 101.5))
            s.mass(100, "cannot_take_vehicle")
            restart(s, b, "mounted", "kill", True)
    both(s, b, "finished")


def race(a, b):
    """Let either client win. The next input and the assertions are symmetric."""
    pair(a, b)
    goal = "99 100 101"
    for subject, height in [("chest", 100.4), ("pig", 100.23)]:
        if subject == "pig":
            a.cmd("summon pig 101.5 100 103.5 " + PIG)
            a.wait(12)
        both(a, b, subject + "_ready")
        for client in (a, b):
            client.key("left_shift", "down")
            client.wait(12)
            client.look(101.5, height, 103.5)
        both(a, b, subject + "_race")
        for client in (a, b):
            client.click()
            client.key("left_shift", "up")
            client.wait(10)
        both(a, b, subject + "_settled")
        a.cmd("scoreboard players set owners carry_mass 0")
        a.cmd("scoreboard players set others carry_mass 0")
        for client in (a, b):
            a.cmd("execute store result score carrier carry_mass run attribute "
                  + client.name + " minecraft:movement_speed get 1000")
            for score, bucket in ((85, "owners"), (100, "others")):
                a.cmd(f"execute if score carrier carry_mass matches {score} run scoreboard players add {bucket} carry_mass 1")
        a.check("if score owners carry_mass matches 1 if score others carry_mass matches 1", subject + "_one_winner")
        if subject == "chest":
            a.intact("race_kept_inventory", SOURCE, goal)
        else:
            a.check("positioned 101.5 100 103.5 " + ANIMAL, "race_kept_uuid")
        for client in (a, b):
            client.look(99.5, 99.99, 101.5)
        both(a, b, subject + "_release")
        for client in (a, b):
            client.click()
            client.wait(10)
        both(a, b, subject + "_done")
        for client in (a, b):
            a.mass(100, subject + "_" + client.name + "_free", client.name)
        if subject == "chest":
            a.intact("race_one_inventory", goal, SOURCE)
            a.cmd(f"item replace block {goal} container.1 with air")
            a.cmd(f"setblock {goal} air")
        else:
            a.cmd("execute store result score mobs carry_mass if entity @e[tag=cargo]")
            a.check("if score mobs carry_mass matches 1 positioned 99.5 100 101.5 " + ANIMAL, "race_one_pig")
    both(a, b, "finished")


def landing_race(a, b):
    """Both owners release over the same floor cell. Conserve two distinct inventories."""
    both(a, b, "online")
    a.platform()
    a.cmd("gamemode survival CarryB")
    a.cmd("tp CarryB 105.5 100 101.5 0 24")
    second = "105 100 103"
    inventories = {
        "stoneware": (SOURCE, "chest", "diamond", 23),
        "woodwork": (second, "barrel", "emerald", 45),
    }
    for name, (pos, kind, item, count) in inventories.items():
        a.cmd(f'setblock {pos} {kind}[facing=north]{{CustomName:"{name}"}}')
        a.cmd(f"item replace block {pos} container.1 with {item}[minecraft:custom_data={{proof:{count}}}] {count}")
    both(a, b, "ready")
    a.take()
    b.take((105.5, 100.4, 103.5))
    both(a, b, "both_held")
    a.mass(85, "holds_chest")
    a.mass(85, "holds_barrel", "CarryB")
    for c in (a, b):
        c.look(103.5, 99.99, 101.5)
    both(a, b, "place")
    for c in (a, b):
        c.click()
        c.wait(10)
    both(a, b, "settled")
    a.cmd("scoreboard players set waiting carry_mass 0")
    for c in (a, b):
        a.cmd(f"execute store result score carrier carry_mass run attribute {c.name} minecraft:movement_speed get 1000")
        a.cmd("execute if score carrier carry_mass matches 85 run scoreboard players add waiting carry_mass 1")
    a.check("if score waiting carry_mass matches 1", "one_was_blocked")
    a.check(f"unless block {LANDING} air unless entity @e[type=item]", "one_landing")
    # This cancels the pending request without making another placement.
    a.cmd("tp CarryA 110.5 100 110.5")
    a.cmd("tp CarryB 109.5 100 110.5")
    a.wait(12)
    a.mass(100, "race_no_chest_weight")
    a.mass(100, "race_no_barrel_weight", "CarryB")
    for name, (pos, kind, item, count) in inventories.items():
        payload = (f'{{CustomName:"{name}",Items:[{{Slot:1b,id:"minecraft:{item}",count:{count},'
                   f'components:{{"minecraft:custom_data":{{proof:{count}}}}}}}]}}')
        a.cmd(f"scoreboard players set {name} carry_mass 0")
        for site in (pos, LANDING):
            a.cmd(f"execute if block {site} {kind} if data block {site} {payload} "
                  f"run scoreboard players add {name} carry_mass 1")
        a.check(f"if score {name} carry_mass matches 1", name + "_only_once")
    a.cmd("scoreboard players set blocks carry_mass 0")
    for site in (SOURCE, LANDING, second):
        a.cmd(f"execute unless block {site} air run scoreboard players add blocks carry_mass 1")
    a.check("if score blocks carry_mass matches 2 unless entity @e[type=item]", "two_containers")
    both(a, b, "finished")
