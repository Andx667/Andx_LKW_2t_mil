# Contributing

Bug reports, corrections from people who know the real truck, and pull requests are welcome.

## Reporting a problem

Say what you did, what happened, and whether it was Workbench, single player or a server. A screenshot helps. Check the [known limits](docs/known-limits.md) first.

## Making a change

1. Set up the project as described in the [README](README.md#quick-start).
2. Work on a branch and keep each pull request to one topic.
3. **Do not edit generated files.** `tools/build_addon.py` with its parts in `tools/unimog/` overwrites materials, prefabs, animations and import settings. Change the script instead.
4. Test in Workbench: `python tools/workbench.py import` must finish without errors, then drive the truck and try what you changed.
5. Update the guide in `docs` if players will notice the change.

The Blender scripts that build the model are in `model`; [CLAUDE.md](CLAUDE.md#build) lists the steps. For changes to the shape of the truck, open an issue first.

Only contribute work you made yourself or may pass on. List material from others in [ORIGIN.md](ORIGIN.md). Contributions are published under the [Arma Public License](LICENSE). Do not add files from the game or from other mods, and no reference photos.

## Folders

| Folder | Content |
| --- | --- |
| `addon` | The mod itself, the only part that gets published |
| `addon/Assets/Vehicles/Wheeled/Unimog` | Models, materials and textures |
| `addon/Prefabs/Vehicles/Wheeled/Unimog` | The nine vehicles, `VehParts` and `Lights` |
| `addon/PrefabsEditable` | Objects of the game that the engineers truck may build, with one label more |
| `addon/Scripts/Game/Andx_Unimog` | Ambulance, seating, canvas, command post, workshop, doors, lights, mirrors, plates and signs. `Andx_UnimogSignTable.c` is generated |
| `model` | Blender scripts, texture scripts, [plan and data](model/PLAN.md), sources of the reference pictures |
| `tools` | Generator (`build_addon.py`, `unimog/`) and Workbench tools. They need only Python 3.9 or newer |
| `docs` | User guide. `model/game_pictures.py` takes its pictures in the game |
| `workshop` | Texts and pictures for the Workshop page |

## Test commands

While Workbench runs, `tools/workbench.py tool <command>` controls it. `addon/Scripts/WorkbenchGame/Andx_Unimog/Andx_UnimogNetApi.c` lists all commands. The most useful ones:

| Command | Effect |
| --- | --- |
| `open <world>`, `play`, `stop` | Load a world, start and end the game |
| `spawn "<prefab> x z"` | Place a truck on the ground |
| `drive "gear throttle steering brake"` | Drive it. Gear 0 is reverse, 1 neutral |
| `crew N` | Put a soldier in seat N |
| `actions`, `act N` | List all actions of the truck, run one |
| `cam "x y z tx ty tz fov"`, `shot name` | Set the camera, save a picture |
| `seating 0` to `3`, `room 0` to `2`, `beacons 1`, `mark "emblem 1"` | Seating, room light, blue or orange lights, emblem |
| `station 1`, `canvas 0` to `3` | Set up command post or workshop, canvas |

## User guide

```
pip install zensical==0.1.8
zensical serve
```

The workflow "User guide" publishes it on GitHub Pages. It only runs when started by hand.

## Releases

A GitHub release is mandatory and comes first. The Workshop then gets the same release.

1. Put the version and its changes at the top of `workshop/changelog.txt`, merge into `main` and push.
2. Create the GitHub release on that commit: tag `v1.2.3`, title `1.2.3`, text from the changelog.
3. Check out the tag in the folder the release is uploaded from. Run `python tools/workbench.py start`, then `python tools/workbench.py import`. Opening the project is not enough: git holds no built models and textures, and Workbench publishes an empty mod without a warning.
4. Run `python tools/workbench.py check`. Go on only if it says `ready to publish`.
5. Publish on the Workshop under the same version number, with the texts from `workshop/`. As soon as Workbench has made the package, `python tools/workbench.py check package` compares its size with the models and textures.
6. Compare version and size on the Workshop page with the GitHub release and with the size from step 4. A page that shows only a few MB is an empty mod. If the upload failed, repeat it from the same tag. If something had to change, make a new version.
