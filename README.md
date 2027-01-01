# Carry On for Marrow

Move a full chest across the room or take a pig back to its pen. This is an unofficial Blood port of [Carry On 2.1.2.7](https://www.curseforge.com/minecraft/mc-mods/carry-on/files/4882500) for **Minecraft 26.4.1 and Marrow 0.3.26**. Install it on the client and the server.

<!-- release-gallery -->
![A second player sees the chest held in both arms.](docs/media/carry-chest.png)

[Download 0.1.4](https://github.com/FloorIsGround/marrow-carry-on/releases/tag/v0.1.4) · Install on both client and server · [Release checks](release/README.md)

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

1. Empty both hands. Stand within reach (about 4 blocks) of the target in Survival or Creative.
2. Hold **Left Shift** and right-click. Release Shift and walk. You can rebind **Carry (hold and use)** separately from Sneak.
3. Right-click a clear spot to set it down. A blocked placement keeps the load in your arms and displays a brief actionbar notice so you can try another spot. Use the original spot to cancel.

Containers and animals can be carried freely across loaded chunk boundaries within the same dimension (up to 128 blocks from the pickup spot), including chests placed beside beds, stairs, doors, or torches and unopened village loot chests.

While your hands are full, you move more slowly. The weight depends on the animal or on how much data the container holds. You can sprint, crouch and switch camera views. Attacking, mining, opening your inventory and changing the selected slot are blocked. Taking damage or pressing the drop key leaves your load in place.

## What you can carry

| Target | Supported in 0.1.4 |
| --- | --- |
| Storage & Block Entities | Single chests, **splitting and reconnecting double chests** (preserving all items in both halves), trapped chests, copper chests, unopened village loot chests, barrels, plain/dyed shulker boxes, furnaces (including lit/active), hoppers, dispensers, droppers, beehives, jukeboxes, chiseled bookshelves, decorated pots, and compatible modded containers/machines |
| Any Single Block (opt-in) | Set `pickup_all_blocks = "true"` in `config/carryon.bcfg` to pick up any non-unbreakable single block (skips multi-block halves like doors/beds) |
| Animals & Mobs | All passive/neutral animals, pets (including cats with exact coat previews and your own tamed pets), farm animals, babies, villagers, and compatible modded creatures up to 1.5 × 2.0 blocks |
| Passengers | Use a carried chicken on an unoccupied adult pig in the same chunk with room overhead |

Locked, open-in-use, or waterlogged containers are excluded. Animals must be alive, non-hostile, unmounted, free of passengers and leashes, not owned by another player, and within size limits. Saddled pigs, hostile mobs, bosses, players and ender chests are excluded.

The original stays reserved until the move succeeds and is hidden while carried. On player death, Carry On attempts to set the carried block, container, or animal safely down on solid ground at or beside your death spot; if no safe cell exists (such as lava, void, or cramped rock), the carry cancels cleanly and leaves the load intact at its original spot. Quitting, teleporting, switching dimensions, or filling either hand also cancels safely back to source. Animals keep their UUIDs and can still age.

## Using a modpack

Carry On works out of the box alongside other Marrow mods while honoring vanilla permissions and server-side deny tags (`carryon:block_blacklist`, `carryon:entity_blacklist`, `c:immovable`, `c:relocation_not_supported`). Servers running third-party land-claim mods can optionally enable strict companion pinning via `carryon.require_reviewed_handlers = "true"` and `carryon.reviewed_handlers = "id@version,..."` in `config/carryon.bcfg`; see [server configuration](docs/safety.md).

## Build and test

The playable source lives in [mod](mod). Use Blood **0.0.26**, Marrow **0.3.26** and its matching SDK and native library. Set `MARROW_SDK` and `MARROW_LIB` for that installation and put both CLIs on your path. Set `BLOOD_CC` to your supported Clang compiler if necessary.

```sh
python3 tools/verify.py build/local
```

Use a new output directory for each build. The command runs the compiler, linter, tests and wiring checks, then verifies both archives in `build/local/layers`. It also assembles a local game binary from those archives. Use the matching code and assets together on both sides. The test fixtures and screenshots stay outside the playable pack.

See [verification and replay](docs/verification.md) for commands, live checks and failure cases. This is a fresh Marrow installation. It does not import a Forge world or an in-progress carry.

## Credits

Tschipp, Purplicious_Cow and cy4n created [Carry On](https://www.curseforge.com/minecraft/mc-mods/carry-on). FloorIsGround independently implemented this community port. [Reference behavior](docs/reference.md) describes what carries over and what differs.

Licensed under **MIT**. See [LICENSE](LICENSE) and [NOTICE](NOTICE). The game supplies the models and sounds. This project is unaffiliated with the original developers, Mojang and Microsoft.
