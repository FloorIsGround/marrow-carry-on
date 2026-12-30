# Reference behavior and scope

This community port targets [Carry On 2.1.2.7 for Forge 1.20.1](https://www.curseforge.com/minecraft/mc-mods/carry-on/files/4882500), by Tschipp, Purplicious_Cow and cy4n. The reference is CurseForge project 274259, file 4882500. The recorded SHA-256 of the test archive is `d7470921fc5ff988788d43409083f62478aecc91f4b81d7e6b63c80c933d4613`.

The reference was run in a disposable, network-isolated Forge 47.4.10 game. Observations came from playing the game, reading command results, changing controls and comparing views. The only archive metadata used was the mod declaration. No original implementation source, bytecode, logo, audio, textures or private captures are distributed. All code, tests and English messages here were written independently. The gallery shows this port running in Minecraft 26.4.1.

## What was measured

| Experiment in the reference | Observation | Marrow behavior |
| --- | --- | --- |
| Change hands, controls, distance and game mode | Empty hands, Left Shift and use worked. A separate binding worked without sneak. A chest at 2.4 blocks worked. At 2.6 and 3 it stayed put. Adventure refused pickup. | The server requires empty hands in Survival or Creative. Pickup has a 2.5-block distance and sight check. The control can be rebound. |
| Try a blocked landing, Q, damage and a sprint | The load stayed held. A light load reduced sprint speed from about 0.1300 to 0.1105. | The player can retry. Sprinting uses the weighted speed. The modifier leaves the other speed effects alone. |
| Move storage | Names, stacks and custom item data followed the object. Ordinary stone and a locked chest stayed put. A double chest could move one half. | The 26 supported container types are listed in the [README](../README.md). Connected chests, ender chests and unsafe or uncertain transfers are excluded. |
| Move living creatures | A pig kept its UUID. A chicken could ride a pig. Picking up a pig that already carried a passenger left the passenger behind. Villagers and horses could be picked up. | Seven farm species and their babies use the same live entity throughout. Chicken onto pig is supported. Occupied vehicles, player-owned animals, other species and longer stacks are excluded. |
| Quit while carrying and die while carrying | The reference retained a load through a save and rejoin. On death the object appeared near the player. | Pending moves cancel at the source. Committed moves persist through the world save. The port keeps no detached inventory or animal to restore. |
| Compare first-person and front-facing camera views | The object fills the lower foreground, without extra first-person arms. An observer sees the player holding the object with both arms. | The chest and pig were aligned against those views. Small animals sit a little lower to keep the aiming point clear. The gallery uses vanilla resources and an independent pose renderer. |

## Movement measurements

The table reports the walking speed attribute for a player starting at 0.100. A stack’s count alone did not explain the result. Inserting custom data in just one stack could produce all five bands.

| Speed | Examples in the reference |
| --- | --- |
| 0.085 | A light chest, an adult pig, chicken or rabbit, or one of the seven tested babies |
| 0.070 | An adult cow, sheep, goat or mooshroom, or a barrel with eight redstone stacks |
| 0.055 | A chest with nineteen redstone stacks, or a barrel with twenty |
| 0.040 | A single stack with thirteen 100-character strings in its custom data |
| 0.025 | The same test with eighteen strings |

The Blood implementation uses serialized container size as an approximation. A chest and a barrel did not always change bands at the same point. Cross-version data encodings differ, so arbitrary modded data and every boundary value may differ. The port uses a temporary movement attribute modifier. It does not add a potion icon.

## Repeating the observations

Use a separate disposable world with a legally obtained copy of the reference. Do not mix installs or saves. On a bare platform, stand two blocks from a single chest. Give it a custom name, put five named diamonds in the second slot and note the output of `/data get block X Y Z`. Try both hands empty, then put an item in each hand in turn. Repeat with the carry key reassigned. Check the walking speed before, during and after the move with `/attribute @s minecraft:generic.movement_speed get 10000` on 1.20.1.

For the animal test, give a pig a name, set a known health value and note its UUID. Compare the pig before and after placing it. Repeat with a chicken already riding the pig, then carry an unattached chicken and use it on an unoccupied adult pig. Compare first person and the front-facing third-person camera at the same field of view.

The [Marrow test procedure](verification.md) uses its own worlds, inputs and assertions. It does not require the reference game or archive.

## Licensing

The reference mod declaration identifies GNU LGPLv3 (see the [matching license snapshot](https://github.com/Tschipp/CarryOn/blob/0d9e6cf32e9fef32e4b5af1eb317da432dd60c7b/LICENSE)). Because this clean-room Marrow port bundles zero upstream code, textures, audio, or logos, it is licensed under the [`MIT`](../LICENSE) license. Its [notice](../NOTICE) records the independent implementation details and upstream attribution, and both `LICENSE` and `NOTICE` accompany the editable code in the repository root, `mod/`, and the distributable `.marrow` archive. No original game resources are extracted into the package.
