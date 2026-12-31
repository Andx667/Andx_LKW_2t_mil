# Technical notes

!!! info "You do not need this page to play, to run a game or to build a mission"

    It is for people who want to change the mod or build on it, and for those who want to know how close it is to the real truck.

Sizes, sources and test results are in the [plan](https://github.com/Andx667/Andx_LKW_2t_mil/blob/main/model/PLAN.md).

## Truck and body

The truck (`Unimog_Base`) and its body, the medical box, the flatbed or the cabin, are separate models. The body sits in the slot `Body` with its own baked textures, colliders and wreck. Cab roof and rear wall are parts too: the flatbed has two rear windows, the MG3 versions a hatch. Another version of the Unimog needs only another body and one prefab. Seats and doors belong to the vehicle, not to the body.

`tools/build_addon.py` writes materials, prefabs, animations and import settings. Resource IDs come from the file path and never change.

## Components

Whatever is called `Andx_Core...` comes from **Andx Core**, the shared base of our vehicle mods.

| Component | Task |
| --- | --- |
| `Andx_UnimogAmbulanceComponent` | Healing setting, doors that open by themselves |
| `Andx_UnimogHealStationComponent` | The game's healing station, limited by that setting |
| `Andx_UnimogSeatingComponent` | Stretchers or bench on each side |
| `Andx_UnimogLoadStationComponent` | The game's station for loading casualties, uses only stretchers that are set up |
| `Andx_UnimogCanvasComponent` | Canvas with sides and flap |
| `Andx_CoreFlagComponent` | Convoy flag |
| `Andx_CoreWindowCoversComponent` | Covers on windows and headlamps, keeps the headlamps off |
| `Andx_CoreMG3Component` | Moving parts, belt and reload of the MG3 with the gunner's hands |
| `Andx_UnimogSuppliesComponent` | Burns the supplies on the bed with the truck |
| `Andx_UnimogStationComponent` | Base for what is set up while the truck stands: lamps, generator, packing up |
| `Andx_UnimogCommandPostComponent` | Command post: supports, ladder, door, masts, spawn point |
| `Andx_UnimogWorkshopComponent` | Workshop: tailgate, door, ladder |
| `Andx_UnimogLampsComponent` | Blue lights or orange beacons, siren, room light |
| `Andx_UnimogMarkingsComponent` | Emblem, number plate, tape and tactical sign. Plate, tape and sign come from `Andx_CoreMarkingsComponent`, symbols and emblem are its own |
| `Andx_CoreWarningLampsComponent` | Warning lamps on the dashboard |
| `Andx_CoreMirrorsComponent` | Live pictures in the mirrors |
| `Andx_CoreSignalsComponent` | Position of doors, steps and other moving parts |
| `Andx_CoreDoorComponent` | Cab doors |
| `Andx_CoreHitchComponent` | Coupling at the rear: where it is, which trailers fit (`JAW`) and how heavy they may be (9,500 kg) |
| `Andx_UnimogPartComponent` | Parts that disappear or burn out on a wreck, from `Andx_CorePartComponent`. Gives them the markings of their truck |

The game's own classes for patient seats, medic seat, loading and taking out are used unchanged or extended, never replaced. Other mods that build on them keep working.

## Who decides

The server decides on doors, seating, canvas, flag, window covers, lamps, siren, command post, workshop, emblem, tape and healing setting. Each machine shows the movement by itself. The blue lights turn by the clock of the world, so all players see them in the same position.

## Saved games

Emblem, tape, healing setting, seating, lamps, siren, canvas, flag, window covers, command post and workshop are stored with the vehicle.

## Differences from the real truck

- The blue lights turn about 110 times a minute, real ones about 170. The slower pace looks better in the game.
- The siren works without the blue lights. Real ones only sound together with them.
- The siren is the recording of a police car. The horn of the real ambulance may sound a little different.
- The upper stretcher disappears while the bench is up.
- The winch has no function. No photo shows it without its cover, so what is below is a guess.
- The gunner of the MG3 cocks the gun, opens the cover and swaps box and belt in 10 seconds, the time the game gives a reload.
- The MG3 versions carry five belts of 200 rounds, the real truck 500 rounds in two boxes.
- Engine and gearbox sounds come from the game's M923A1, which also has an inline six diesel.

- Building, repairing, rearming and salvaging are those of the game, with its rules and prices. The engineers truck only marks 16 objects of the game as available for the Bundeswehr.
- The maintenance truck repairs whether the workshop is set up or not.

## Estimates

No reliable public figures were available for these, so they may change:

- Gear ratios, axle ratio, engine torque curve, springs and dampers
- Camouflage on both roofs, and the inside of the cab roof
- Depth and content of cupboards and shelves, size of the benches, place of the lamps in the box
- Direction and field of view of the mirrors
- Camouflage of the canvas roof, its seams and folds, and the place where the gunner stands
- Loads of the engineers and maintenance trucks: chosen after photos of one truck each
- Cut and straps of the window covers. Caps for headlamps are documented for round lamps only, ours are a guess
- Inside of the BAT behind the doors of its cupboards
- Numbers and tactical signs are invented
