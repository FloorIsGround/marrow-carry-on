# Carry On for Marrow

Move a full chest across the room or take a pig back to its pen. This is an unofficial Blood port of [Carry On 2.1.2.7](https://www.curseforge.com/minecraft/mc-mods/carry-on/files/4882500) for **Minecraft 26.4.1 and Marrow 0.3.26**. Install it on the client and the server.

<!-- release-gallery -->
![A second player sees the chest held in both arms.](docs/media/carry-chest.png)

[Download 0.1.0](https://github.com/FloorIsGround/marrow-carry-on/releases/tag/v0.1.0) · Install on both client and server · [Release checks](release/README.md)

<details>
<summary>More gameplay screenshots</summary>

![Carrying a pig past the sheep pen.](docs/media/carry-pig.png)

Carrying a pig past the sheep pen.

![The chest sits low in first person so you can see the path ahead.](docs/media/first-chest.png)

The chest sits low in first person so you can see the path ahead.

![Looking over the pig’s ears toward the barn.](docs/media/first-pig.png)

Looking over the pig’s ears toward the barn.

![Walking with a barrel in both hands.](docs/media/walking.png)

Walking with a barrel in both hands.

![The chest moves down with you when you sneak.](docs/media/crouching.png)

The chest moves down with you when you sneak.

![A chicken fits between your arms in third person.](docs/media/chicken.png)

A chicken fits between your arms in third person.

![Before the move, the chest stands beside the lane on the right.](docs/media/before.png)

Before the move, the chest stands beside the lane on the right.

![After the move, the same named chest sits by the wheat on the left.](docs/media/after.png)

After the move, the same named chest sits by the wheat on the left.

</details>

<!-- /release-gallery -->

## Pick up and set down

1. Empty both hands. Stand within about two blocks of the target in Survival or Creative.
2. Hold **Left Shift** and right-click. Release Shift and walk. You can rebind **Carry (hold and use)** separately from Sneak.
3. Right-click a clear spot on solid ground. A blocked placement keeps the load in your arms so you can try again. Use the original spot to cancel.

**Keep containers in their original 16 × 16 chunk.** For a first try, use a closed single chest with open space above it and a plain floor underneath. Leave space around redstone, hoppers, fluids, torches and other containers. A message appears if you try to cross a chunk boundary with a container.

While your hands are full, you move more slowly. The weight depends on the animal or on how much data the container holds. You can sprint, crouch and switch camera views. Attacking, mining, opening your inventory and changing the selected slot are blocked. Taking damage or pressing the drop key leaves your load in place.

## What you can carry

| Target | Supported in 0.1.0 |
| --- | --- |
| Storage | Single chests and trapped chests, barrels, plain shulker boxes and all sixteen dyed variants |
| Machines | Idle furnaces, blast furnaces, smokers, droppers, dispensers and hoppers on stable sites |
| Animals | Pigs, cows, sheep, chickens, rabbits, goats and mooshrooms, including babies |
| Passengers | Use a carried chicken on an unoccupied adult pig in the same chunk with room overhead |

Locked, open, double, unlooted, active or waterlogged containers are excluded. There is a 32 KiB limit on the serialized block entity. Animals must be alive, unowned, unmounted, free of passengers and leashes, and small enough for the landing. Saddled pigs, hostile mobs, players, villagers, horses, ender chests and blocks from other mods are outside this version’s scope.

The original stays in the world until the move succeeds. It is hidden while carried, so **its old position can still block your path**. Animals can cross loaded chunk boundaries within the same dimension. Stay within 48 blocks of the source and finish within two minutes at normal tick speed. Death, quitting, a teleport, switching dimensions, or filling either hand cancels the move. A restart leaves a pending load at its source. Animals keep their UUIDs and can still age.

## Using a modpack

Carry On checks vanilla permissions and server-side deny tags. It also declines moves when another mod might veto the interaction. On a large pack this can disable pickup entirely. [Server configuration and transfer limits](docs/safety.md) explain how to review specific companion versions and what to leave disabled. No configuration is needed when playing with Carry On alone.

## Build and test

The playable source lives in [mod](mod). Use Blood **0.0.26**, Marrow **0.3.26** and its matching SDK and native library. Set `MARROW_SDK` and `MARROW_LIB` for that installation and put both CLIs on your path. Set `BLOOD_CC` to your supported Clang compiler if necessary.

```sh
python3 tools/verify.py build/local
```

Use a new output directory for each build. The command runs the compiler, linter, tests and wiring checks, then verifies both archives in `build/local/layers`. It also assembles a local game binary from those archives. Use the matching code and assets together on both sides. The test fixtures and screenshots stay outside the playable pack.

See [verification and replay](docs/verification.md) for commands, live checks and failure cases. This is a fresh Marrow installation. It does not import a Forge world or an in-progress carry.

## Credits

Tschipp, Purplicious_Cow and cy4n created [Carry On](https://www.curseforge.com/minecraft/mc-mods/carry-on). FloorIsGround independently implemented this community port. [Reference behavior](docs/reference.md) describes what carries over and what differs.

Licensed under **LGPL-3.0-only**. See [LICENSE](LICENSE), [GPL version 3](LICENSE-GPLv3) and [NOTICE](NOTICE). The game supplies the models and sounds. This project is unaffiliated with the original developers, Mojang and Microsoft.
