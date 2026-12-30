# Building and testing Carry On 0.1.0

The game target is Minecraft 26.4.1 on Marrow 0.3.26 with Blood 0.0.26. The tests use independent game worlds. Only [mod](../mod) is playable source. Keep [test companions](../tests/fixtures) out of normal play.

## Verify the distribution

Start from the repository root with Python 3.11 or newer, the matching release CLIs, SDK, native library and a supported Clang toolchain. Set `MARROW_SDK` to the SDK directory, `MARROW_LIB` to the matching native library, and `BLOOD_CC` if you need to select a compiler. The commands below use a POSIX shell.

```sh
blood --version
marrow --version
python3 tools/verify.py build/check
cat build/check/verification.json
marrow inspect build/check/carryon.clot --content --json
marrow inspect build/check/carryon.clot --bindings --json
```

[The verifier](../tools/verify.py) makes a temporary workspace to run Blood check and lint. It runs the Blood tests with Marrow, compares both copies of every license and notice, stages just the game code and English language file, then runs the strict wiring, texture, animation and sandbox checks. A new output directory is required.

`marrow pack --no-shrink` produces one editable code archive and one hash-named assets ZIP. The verifier compares the members with the staged sources, checks the layer sizes and names and records BLAKE3 and SHA-256 digests. If `b3sum` is on the path it also recomputes both BLAKE3 digests independently. It extracts those exact members into `build/check/mod` and runs the equivalent of

```sh
cd build/check
marrow fuse --compile mod --mc 26.4.1 --release --no-export-content --sandbox --check-sides -o carryon.clot
marrow inspect carryon.clot --content --json
```

Inspection must report a valid digest, one mod named `carryon`, one language asset and exactly one key binding, `carryon:carry`. The manifest declares Left Shift. The verifier checks that this maps to the native Left Shift key without modifiers. There are no exported custom blocks, items, recipes or entities and no executable content exporter. The binary is for local testing. The two source layers are the distributable files.

To modify a downloaded pack, extract the matching code and asset archives into one empty directory, edit the Blood sources, and run `marrow check . --blood --sandbox --strict-wiring` and `marrow pack . --no-shrink -o ../dist` there. Keep the licenses and notice with the sources. Rebuild the same version of your changes on both sides.

## What the tests establish

The 21 [Blood tests](../mod/tests) check registry and packet input, malformed data, size and depth restrictions, movement bands, reservation limits, simultaneous owners, key expiry and invalidated world views. They mutate each of the 40 message bytes through all 256 values. They also exercise 256 catalog fault combinations, 512 combinations of failed or misleading transfer writes, and additional cases for missing slots, different component handles and a disappearing player. A separate simulation denies only the landing cell while allowing the clicked support. It checks three repeated refusals and rejects any attempt to stage a block or write its inventory.

See [failure boundaries](safety.md) for what a synthetic host that persistently refuses recovery can leave behind. Game tests verify the supported cases on the stock runtime. Finite tests cannot prove arbitrary storage failures safe.

### Release candidate results

On December 30, 2026, the following checks passed with the same two source layers in three disposable environments. Each row used the native binary for that platform on both sides. The three builds reported the same required pack hash.

| Environment | Dedicated server | Integrated client | Two-player contest | Denied landing and retry |
| --- | --- | --- | --- | --- |
| Linux x86-64-v2 | Recovered the flushed barrel | 100/100 steps | 130/130 steps | 95/95 steps |
| Linux x86-64-v3 | Recovered the flushed barrel | 100/100 steps | 130/130 steps | 95/95 steps |
| Windows x64 | Recovered the flushed barrel | 100/100 steps | 130/130 steps | 95/95 steps |

The integrated game checked the named chest and its custom item data, a blocked release and retry, and the pig’s name, health and UUID. In the two-player contest either player could win. The test required one carrier, one free player and exactly one delivered load. After both a world border refusal and a hopper obstruction, the player could place the same load, take the named stack out through the inventory screen, return it and carry the chest home. These runs used separate worlds. They did not test clients on different operating systems connected to the same server.

### Live scenarios

[The Fleet driver](../tests/fleet.py) creates a fresh directory and scenario JSON for each run. It uses normal client controls, server commands for setup and assertions, and disposable worlds. It invokes [the report checker](../tests/verify_run.py) after Fleet succeeds. That checker compares all expected server markers, client step counts, starts and exits, screenshots and restart modes with the saved reports.

Set `FLEET_HOST` to a configured disposable Marrow Fleet host. Run from the repository root. Recent Fleet versions can build the extracted layers for that host with `--registry-build`. This requests `--compile --release --no-export-content --sandbox --check-sides`. You can also supply the already verified binary with `--mod build/check/carryon.clot` on a compatible operating system and CPU. Omit `--registry-build` for a prebuilt binary.

```sh
python3 tests/fleet.py server --hosts "$FLEET_HOST" --mod build/check/mod --registry-build --out build/server
python3 tests/fleet.py client --hosts "$FLEET_HOST" --mod build/check/mod --registry-build --out build/client
python3 tests/fleet.py race --hosts "$FLEET_HOST" --mod build/check/mod --registry-build --out build/race
python3 tests/fleet.py denied --hosts "$FLEET_HOST" --mod build/check/mod --registry-build --out build/denied
python3 tests/verify_run.py build/server build/client build/race build/denied
```

To generate a scenario without a Fleet installation, run `python3 tests/fleet.py denied --hosts local --generate-only --out build/example` and read `build/example/carry.json`.

The server case restarts a disposable JVM abruptly. The `crash`, `bulk`, `sections`, `animal-restart` and `stack` cases also restart their own dedicated servers. The report checker verifies each server stage separately so assertions made before a shutdown cannot count as evidence of recovery. Use a Fleet version with the `restart_server` step and hard-restart support. Never run these scenarios against a persistent game world. Use `--render software` for a software slot with the OpenGL fallback.

| Cases | Checks |
| --- | --- |
| `server`, `client`, `play` | A forced restart after a named barrel is flushed, an integrated game, and dedicated play. The player picks up a named chest and a baby pig, tries an occupied landing, changes view, then places each one. |
| `all`, `mechanisms`, `dyes`, `empty` | The basic storage and furnace group, seven species with their appearance data, five more container types, sixteen dyed boxes and empty containers. The filled cases check placement orientation, the source and destination, a named stack with custom data, speed and stray drops. |
| `menu`, `denied` | Open a moved chest, take and return the exact stack through the inventory screen, close it and move the chest home. The denial case first tries the same target outside a world border and beside a hopper. Each refusal must preserve the source, weight and ability to try again without another pickup. |
| `weights`, `stacks`, `bulk` | All five movement bands, a full inventory, nested shulker and bundle contents, enchantments, damage and custom data. A stack with over 30 KiB of custom data is compared with the original after a flushed hard restart. |
| `guards`, `boundaries`, `sites` | Occupied hands, excessive reach, Adventure, locked or connected containers, passengers, chunk borders, lost permissions, blocked space, unsafe supports, active furnaces, unresolved loot, fluids and oversized data. |
| `sections` | In a chunk with negative coordinates, refuse a horizontal chunk crossing and retry the same carry one block higher. Flush, hard-stop and reload the two vertical sections, then move the chest back down. |
| `actions`, `effects`, `expiry`, `interrupt` | Sprint, damage, drop key, busy hands, cancel, interaction with a separate speed effect, expiration after 2,400 ticks, teleport, dimension change, death, external inventory modification and rejoin. |
| `duel`, `shared`, `race`, `landing-race` | A second client sees the carry, another player’s open menu prevents pickup, a late join gets the correct state, two simultaneous attempts have one winner, and two loads targeting the same spot retain two distinct inventories. |
| `animals`, `livestock`, `animal-restart`, `stack` | Live AI, vanilla lead and saddle use, carrier death, a newly added passenger, low clearance, movement across a chunk edge, rider and vehicle identity, and recovery of the same live animal after a restart. |
| `crash` | Two players reconnect after a hard stop during a hold, a clean stop after delivery and an unflushed hard stop after a return move. The last check accepts either complete saved position and requires one single chest, its single original stack, air at the other position and no loose items. |
| `closeups` | Front and first-person views of adults and babies for all seven species. |

### Test companions

Build each companion separately from the previously verified layers. The first command below adds a test-only claim listener. The second uses normal inputs to prove that the listener can veto ordinary placements, breaks and entity use, and that the protected objects stay in place.

```sh
python3 tests/fuse_fixture.py build/check claims build/with-claims
python3 tests/fleet.py claims --hosts "$FLEET_HOST" --mod build/with-claims/carryon.clot --out build/claims
python3 tests/fuse_fixture.py build/check counter build/with-counter
python3 tests/fleet.py play --handler-test approved --hosts "$FLEET_HOST" --mod build/with-counter/carryon.clot --out build/reviewed
```

| Fixture | Case and options |
| --- | --- |
| `claims`, `earlier` | `claims` with both mod orders |
| `counter` | `unreviewed --handler-test empty`, `unreviewed --handler-test wrong-version`, `unreviewed --handler-test wildcard`, and `play --handler-test approved` |
| `counter-first`, `counter-last` | `claims --handler-test approved` to check that the reviewed counter cannot authorize the unreviewed listener |
| `teleports` | `teleports` to confirm an extended teleport listener prevents animal pickup while allowing an unrelated chest move |
| `deny` | `deny` for blacklists on blocks and entity types, including common relocation tags |
| `rebind` | `rebind` for an H binding with the original Shift binding disabled |
| `lens` | `lens` and `walls` for different fields of view, handedness and wall clearance |
| `camera` | `gallery` for the two-player set below |

Only the rebind and lens test companions request input writes. Use their prebuilt test binaries because the regular registry sandbox disallows this capability. The playable mod reads its binding and blocks conflicting controls. It does not change saved settings.

## Release gallery

The nine release images use the farm and camera positions below. The release run used only the unpacked Carry On layers, with two non-operator players. The observer hid the HUD with F1. The carrier used F1 for the two views of the lane and kept the HUD visible in the other views. To keep the assertions out of chat, each conditional `say` in the farm scenario was replaced by `scoreboard players set <marker> carry_mass 1` and the server log was checked for the corresponding score. All 758 steps passed.

### Recreate the original camera test

```sh
python3 tests/fuse_fixture.py build/check camera build/with-camera
python3 tests/fleet.py gallery --hosts "$FLEET_HOST" --render software --mod build/with-camera/carryon.clot --out build/gallery
```

[The farm generator](../tests/farm.py) builds the lane, barn, garden and pens from vanilla blocks in a flat world with seed `2127026`. It uses the scene seed `2127`. Two clients, `CarryA` and `CarryB`, play and observe at 1920 × 1080. The [camera companion](../tests/fixtures/camera/lib.blood) suppresses the HUD, toasts and selection outline. The observer uses the normal hide-GUI key. The game renders the objects, players and surroundings. No reference images, overlays or post-processing are used. Movement timing, background animals and lighting can vary between runs.

| Gallery file | Original game capture |
| --- | --- |
| `carry-chest.png` | `CarryB/chest_three_quarter.png` |
| `carry-pig.png` | `CarryB/pig_three_quarter.png` |
| `first-chest.png` | `CarryA/lane_chest.png` |
| `first-pig.png` | `CarryA/holding_pig.png` |
| `walking.png` | `CarryB/walk_middle.png` |
| `crouching.png` | `CarryB/chest_sneaking.png` |
| `chicken.png` | `CarryA/portrait_chicken.png` |
| `before.png`, `after.png` | `CarryA/before.png`, `CarryA/after.png` |
