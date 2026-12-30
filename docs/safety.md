# Running Carry On on a server

Carry On 0.1.0 targets Marrow 0.3.26 on Minecraft 26.4.1. The server decides who can pick something up and where it can land. All players need the matching client mod to see and control carries.

## When nothing moves

Try a closed single chest on a bare stone platform, with both hands empty, in Survival. Face the chest from two blocks away, hold the carry key, and use the chest once. If that works, check the support, target and destination in your build. If it works in a world with only Carry On, check the other installed handlers before allowing it on the server.

### Companion mods

By default, a second mod subscribing to block use, placement, breaking or attacks prevents Carry On from moving containers **and animals**. An entity interaction handler or any additional mod with `WorldWrite` also prevents animal moves. This includes some mods that never protect land. The live mod catalog lacks the extended hook list needed to distinguish every teleport veto.

There is a reason for this conservative default. Direct world writes do not ask each other mod for a break and placement decision. A mod-initiated teleport during another event also bypasses the nested teleport hook in this runtime. A successful right-click alone cannot prove that a move is permitted.

An operator can identify an exact companion version that has been checked and does **not** enforce a relevant restriction. For example, the included test counter merely observes clicks. Its disposable server configuration in `config/carryon.bcfg` is

```toml
reviewed_handlers = "carrytest-counter@0.1.0"
```

The default is an empty string. Leave the file absent for normal standalone play. In a pack, use a comma-separated list of exact `id@version` pairs with no spaces. Use the IDs and versions from the deployed pack. Restart the server after a change and test a private copy of the world with a non-operator player. Test every protected area and player role that matters to your server.

- Never list a claim, ownership, access control or teleport protection mod. If you cannot confirm what a mod does, leave it out. A mistaken entry can bypass that mod’s restrictions.
- Matching uses names and versions. It cannot detect a replacement binary with the same version. Review the files again after any pack change.
- Missing, stale, repeated or malformed entries stop pickup. There are no wildcards. The limits are 64 entries, 4,096 bytes and a 256-record runtime catalog.
- Every other relevant handler still blocks the move. The server also checks its live catalog when setting down a load. A client cannot grant an exception.
- This mechanism only covers the Marrow hooks described here. External protection layers without an observable Marrow handler require independent compatibility testing. Keep Carry On out of a protected environment where the server cannot enforce these checks.

### Deny tags

The server honors `carryon:block_blacklist` on blocks and `carryon:entity_blacklist` on entity types. For examples, see the test [block](../tests/fixtures/deny/data/carryon/tags/block/block_blacklist.json) and [animal](../tests/fixtures/deny/data/carryon/tags/entity_type/entity_blacklist.json) tags. The [common block and entity tags](../tests/fixtures/deny/data/c/tags) also support `c:immovable` and `c:relocation_not_supported`. Tags can narrow the supported list. They cannot add new targets.

When porting a blacklist, copy its approved entries into a matching `carryon` or `c` tag. Marrow 0.3.26 skips files under the loader-only `data/forge` namespace. A legacy tag check in the code cannot compensate for a missing tag in the game. Confirm the tag in a disposable world before relying on it.

## What happens during a carry

The client sends a two-byte modifier message. Its only choice is pressed or released. Vanilla interaction events identify the player and the hit. The server checks hands, game mode, reach, aim, loaded chunks, the world border and vanilla interaction and block restrictions. It checks the source again at release. One player can have one load. At most 32 can be active at once.

The world keeps the original. Nearby clients receive a short description for rendering the object and hiding its source. The description omits inventories, arbitrary entity data, player and animal UUIDs and custom names. The original block remains solid. Avoid building, automating or fighting around the source while someone is carrying it. Normal world changes can affect the source. Carry On will never put back an old inventory over a changed one.

The temporary speed changes are attribute modifiers. They are removed on release or cancellation and do not require a saved effect. The key state expires without a refresh. A disconnected observer’s visual state is cleared on a world change, and a missing refresh expires a displayed load after seven seconds.

### Containers

The destination must be air, unoccupied, on a full stable floor, with air above it. Horizontal neighbors must be clear or stable solid blocks. A double chest, an open menu, an unresolved loot table, a lock, a fluid or an active mechanism can prevent a move. The original and destination must share one chunk. The size, depth and node limits on serialized data are 32 KiB, 32 levels and 4,096 nodes respectively.

At release, a single server callback reads the current components and checks the pickup fingerprint. It places an empty container, loads that exact payload, reads both copies back, and compares all live slots, including component handles and counts. It removes the original with drops and block-entity side effects disabled only after those checks succeed. The mod keeps no saved inventory, recovery item or delayed deletion. A failed validation discards only the new staging container. Both cells belong to the same chunk save.

**Failure boundary.** This protocol relies on the stock synchronous, server-thread block writes of 0.3.26. It does not provide a general transaction across arbitrary server implementations. In fault injection, a host that accepted a new block but permanently refused both removal of the original and all attempts to remove the new block left an extra empty container. The code cleared the staged inventory and reported the failure. A host that refuses even that clear cannot be repaired safely by this mod. Do not deploy with a host that interrupts or selectively replaces these writes.

If the server reports a rejected rollback, an unverified clear or an uncertain source removal, stop interaction with the area and compare both positions against a backup before resuming. Do not replay a saved payload or automatically delete either cell. No such failure occurred in the stock runtime checks.

### Animals

Failed pickups leave the normal use action available. For example, right-clicking a leashed pig can detach its lead even though the pig cannot be picked up.

An animal stays live. The mod identifies it by handle and UUID, slows its movement, and blocks ordinary damage to it while reserved. It can still age, be displaced, or be removed by an administrator. If it moves out of its starting cell or becomes ineligible the carry can end. For normal release the server requires a clear two-block space on a safe floor. It teleports that same animal within the dimension. It never despawns and recreates it.

The one passenger action seats a chicken on an unoccupied adult pig. Both must be in the same chunk, with a clear footprint and room overhead. The server reserves the two handles while the mount request is pending. Existing riders, leashes, saddles, passenger chains and forced mounts are excluded.

## Implementation

- [Server interactions and cleanup](../mod/server.blood)
- [Companion checks](../mod/compatibility.blood) and [world checks](../mod/authority.blood)
- [Container validation and transfer](../mod/containers.blood)
- [Animal and mount handling](../mod/animals.blood)
- [Network records](../mod/protocol.blood) and [client presentation](../mod/client.blood)
- [Test and reproduce these limits](verification.md)
