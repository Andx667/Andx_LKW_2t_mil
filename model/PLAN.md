# Andx' Unimog: plan

Lkw 2 t tmil gl, Unimog 435 (U1300L). First release: the whole family on the same truck, see Decisions.

State 2026-12-28: all six versions are built: ambulance, flatbed, BAT, command post, engineers, maintenance. The whole mod was reviewed, guide, Workshop texts and pictures cover all nine vehicles. Tested in the Workbench and on a local server with one client: setting up, joining later, getting in and out, beacons, canvas, driving off, building, MG3, saved games; repairing only in the Workbench. An evening with several players and the release are left. How the scripts fit together and the lessons are in `../CLAUDE.md`. Points marked **test** are read from files or photos and not tried yet.

## Decisions

| Topic | Decision |
| --- | --- |
| Emblem | Red Crystal is the default and the only one on public pictures. The red cross is an option in the Workbench and in the Game Master |
| ACE | development version (ACE Dev) |
| Paint | Flecktarn only |
| Winch | only on the flatbed and the engineers truck. BAT, command post and maintenance truck have the generator in its place, the KrKw has neither. No source names or shows one on them: none on the fronts in the overview of about 80 photos of the KrKw, and the data list winch weights apart from KrKw and BAT. This rests on missing evidence, not on a statement |
| First release | 1.0.0 has everything: ambulance, flatbed, BAT, command post, engineers and maintenance (Andx, 2026-12-28) |
| Conflict | depots offer ambulance, BAT, troops, supplies and command post. MG3 versions, engineers and maintenance only from the Game Master and in missions |
| Siren | none |
| Engineers | the 16 objects of the trial, no foreign machine guns or mortars, no headquarters |
| GitHub repository | public: https://github.com/Andx667/Andx_LKW_2t_mil. The guide is online: https://andx667.github.io/Andx_LKW_2t_mil/. Once the mod is on the Workshop, take the note "Not on the Workshop yet" out of `docs/getting-started.md` and "the Workshop follows" out of the README, and link the Workshop page |
| Name | `Andx_Unimog`, title "Andx' Unimog" (suggested, not objected) |

**BWmod:** whether the team plans a Unimog of its own was answered with no (Andx, 2026-12-28). Nobody needs to be asked.

## Results and estimates

| Measured in the game | Unimog | Data |
| --- | --- | --- |
| Turning circle | 14.1 m | 13.8 m |
| Speed held in top gear, 6.5 t, flat | between 71 and 81 km/h | 82 km/h |

**Estimates:** gears (7, evenly spaced, top gear direct), axle ratio 6.5, springs and dampers, torque 363 Nm, rolling drag, seat height, roof of the cab inside (headlining, visors, lamp), left half of the combined gauge, unread labels, middle of the spare wheel, everything behind the wheels that no photo shows from the side. Engine sound is that of the game's M923A1, also an inline six diesel; nobody has listened to it yet.

**Trailer load 9,500 kg** with continuous brake: from a [forum thread](https://multi-board.com/board/forum/index.php?thread%2F67589-u1300l-ex-bw-ahk-fahrtenschreiber%2F=) about a former Bundeswehr U1300L, not from a data sheet. Height of the coupling measured on the model, not on a truck.

**Estimates of the surfaces:** camouflage of both roofs (no photo shows them), number Y-435 207 and the 2 on the sign are invented.

**Estimates of the close-up parts** (`cab_closeup.py`): depth of the lamp bowls, bulb and its shade, depth of the bowl behind the door handle, height of the pressed lines (2 to 3 mm), number of slats in the vent. Shapes come from trucks that are no longer or never were in the Bundeswehr, colours from those that are. Wheels and chassis (`wheel_closeup.py`, `chassis_closeup.py`): ball joints, brake discs and calipers with their hoses, straps and end of the silencer, tensioners and cap of the tank, inside of the rear lamps, all weld seams, depth of the tyre profile.

**Estimates of the flatbed's close-up parts** (`flatbed_closeup.py`): places and sizes from the coarse parts, the photos of the flatbed were not at hand. Guessed: section of the chain links, heads of rivets and bolts, course of the weld seams. Sheet `Bed` 358 pixels per metre, not the 400 aimed at: thousands of small pieces, almost half of the sheet is margin, other packing settings gain 2 to 4 %.

**Estimates of the close-up parts of medical box and command post cabin** (`bodies_closeup.py`): places and sizes from the coarse parts. Guessed: heads of rivets and bolts, depth of the openings in the cabin's castings (36 mm). The treads' teeth stay coarse, finer ones cost 17,000 triangles and do not show. Sheets: `KrKw` 447 pixels per metre, `Fm1` 389.

**Estimates of the lights:** inside of the blue domes, switch for the room light at the rear right. Real blue lights turn about 170 times a minute, ours 110 (Andx finds that better to look at).

**Siren:** recording of a German police car (CC BY 4.0, `third_party/siren_workwithsounds`), 457 and 606 Hz, a round of low and high lasts 1.46 s. [DIN 14610](https://de.wikipedia.org/wiki/Folgetonhorn) asks for a perfect fourth between 360 and 630 Hz. Estimates: that the KrKw sounds like this, heard up to 900 m, place at the two round horns on the bumper.

**Estimates in the box:** depth of cupboard, shelf and cabinet, what lies on the shelves, middle of the roof hatches, place of the lamps, side locker doors, size of the bench. The upper stretcher vanishes while the bench is up.

**Estimates of the BAT:** weight with driver's kit, what stands behind the doors of the cupboard wall, rear of the air conditioner.

**Estimates of the command post:** weight of the equipped cabin (1.45 t), camouflage of its front and roof, arrangement of the room and its radios. The cabin is 7 cm narrower than the real one (2.05 m): the bed of the model leaves less room beside it than the photos show.

**Estimates of engineers and maintenance:** weight of the load (1.3 t), supply numbers printed on some crates, what the canvas hides in the photos, inside of the tool boxes on the wreck, engine of the generator under its cover.

**Known flaws:** radiator guard is provisional. Closed doors of the box stop bullets but not people. AI soldiers leave the box with the game's animation and may end inside it. Air pressure needles stand still, the game has no signal for it.

## Results of the trial

Boxes in real size, local server with one client, driven by a script in place of a player. Without ACE and with the complete ACE Dev 1.5.44/45. The game's M997 ran as a control for taking out.

| Question | Result |
| --- | --- |
| Modules or one piece? | **Modules.** The body sits in the slot `Body`, its colliders join the truck, nothing jumps, the truck drives (25 km/h over a meadow). Seats belong to the vehicle prefab, healing and loading to the body |
| Four stretchers or two? | **Four.** All four are filled one after the other, the lower ones first |
| Medic seat | Reaches all four patients: chest 1.2 to 1.4 m, furthest leg 2.2 m, the game allows 2.5 m. Bandaging worked |
| Taking out | Works from the medic seat and from outside |
| ACE Dev: bandage, vitals | Work from the medic seat |
| ACE Dev: taking out, carrying | The patient lands on the shoulder. A carried one can be loaded into any free seat, also the driver's |
| ACE Dev: CPR and airway | Not offered in the vehicle, as read in the scripts |
| Add-on or not? | **Add-on**, only for CPR, airway care and the healing limit. Everything else needs no code |

Not tried: whether edges of the real interior block the view of the lower patients, chest seal, medicines, the healing station together with ACE, several players.

## The family

Order, winch, BAT and command post decided by Andx on 2026-12-27, the rest is suggested. Read on 2026-12-27 on the nine version pages of Ulrichs Referenzbilder and from about 150 sample photos; nothing measured, nothing tried. Points marked **test** or **trial** are open.

**What the photos show:** maintenance, engineer and cable trucks are the same flatbed with canvas and other equipment. The generator (SEA) under its grey cover on the front bumper is on BAT, cabin and maintenance trucks. So the flatbed and the generator are built once and used by all.

| Version | What only it can do |
| --- | --- |
| **KrKw** | carries four patients lying or six seated |
| **BAT** | two medics on two patients, 200 supplies |
| **Flatbed** | carries a squad or supplies, MG3, winch |
| **Command post** | small respawn point |
| **Engineers** | builds fortifications |
| **Maintenance** | repairs, salvages, hands out repair kits |

### Flatbed

- **In the game:** `Unimog 435` (troops) and `Unimog 435 (supplies)`, each with and without MG3: four entries. The canvas is put up and taken down in the game and in the Game Master's settings, so it needs no entries of its own. Fewer entries than on the KAT1, where open and canvas stand side by side
- **Seats:** driver, co-driver (gunner in the MG3 versions) and 8 on the bed, 10 together. Not benches: padded seats with belts, back to back along the middle, looking outwards, on two frames of square tube (photos 389 to 423). The label on the front wall allows 8 people
- **Supplies:** 400, two of the game's stacks side by side. The KAT1 has 1000 at 5 t, the Unimog carries 2 t
- **MG3:** ring over the hatch at the rear of the cab roof, ring and hood after photos 133 to 139 and 187 to 197. The gun with cradle, bracket and box is the model of kingstonlee96 (CC BY 4.0, `third_party/`), wanted by Andx instead of our own. The gun rest of the real ring is left out: it had no use in the game. Five belts of 200 rounds as on the KAT1 (the real truck: 500 rounds in two boxes). Estimates: stand of the gunner, inside of the hood, order and times of the reload, recoil (between the game's mounted M60 and its M2)
- **Gunner:** swings round the mount with the gun. More than 5 degrees to the right the hips go through the ring, so `LimitsHoriz` is -20 5; seat `Offset 0.05 0 0.01`. Aiming does not turn the ring, A and D do.
- **KAT1:** has our earlier gun, with cradle, box and gunner's place, on its branch `better-mg3`, not merged. The new one is only on the Unimog. Its own ring, lid and stand stay
- **Winch:** Werner F 64 under its tarpaulin, only to look at (Andx): no photo shows it uncovered. On every flatbed, can be left out in the Workbench. Photos show it on some only. Estimate: everything below the tarpaulin, seen only on the wreck
- **Bed:** 3.15 x 2.20 m, side boards with their rails and the gate fold down (a model of its own each), two bows with five poles, canvas olive or Flecktarn, two windows in its front wall. Measured with five photos (`measure_flatbed.py`)
- **Canvas:** put up and taken down at the rear in 10 s while the truck stands; each side and the flap roll up and down in 2 s, from outside or from the seats. Olive by default, Flecktarn in the Workbench or by the Game Master. Estimates: camouflage of the roof and of the front wall, seams, the folds
- **Cab:** the flatbed has two large rear windows and a round hatch in the roof, the KrKw one small window and none: exchangeable parts
- **Window covers:** windscreen, door windows and headlamps, on every truck. Estimates: places of straps and hooks, colours, the rectangular caps (only round ones are documented). No covers for windows of box and cabins
- **Also here:** convoy flag, coupling at the rear for trailers of other mods (`Andx_CoreHitchComponent`, jaw, pin 0.865 m high). Tested with the MiV 85 of the KAT1 mod (2.9 t): up to 27 km/h, bends and reverse, gap at most 2.6 mm, it leans 2.6° forward. Hitched to every body; not tried: the two MG3 flatbeds, a server, laying mines

### BAT

- The box is that of the KrKw. New are the generator (1.9 kW) in front of the grille, the number plate below it, the air conditioner at the rear edge of the roof with a guard rail, and the right half of the room: cupboard wall with drawers, monitor, ventilator, oxygen
- **Seats:** driver, co-driver, medic, doctor; left side 2 lying or 3 seated. `Andx_UnimogSeatingComponent` works with one side
- **More than the KrKw:** a second treating seat beside the patients, 200 instead of 100 supplies. The healing area stays as on the KrKw and the generator is only for show: a larger area was turned down (Andx)
- **Limits:** two patients less. So it is a treatment place, the KrKw the transporter

### Command post

- FM I cabin, clearly shorter than the FM2 of the KAT1 (4.25 m): it stands on the 3.15 m bed between lowered rails, the tailgate is stowed between cabin and cab. Two operators
- **Set up** in 9 s while the truck stands: cover off the generator, supports down, ladder to the ground, two masts up. Only then the spawn point works and the cabin can be entered. Packs up by itself when the truck drives off. While packed up there are no antennas (Andx)
- Both trucks have a command post (Andx). **Difference to the KAT1's:** faster, shorter, fits under trees; no store. Price like the game's command trucks (420, sergeant)

### Engineers and maintenance

- Both are the flatbed with canvas and a fixed load after the photos of one truck each, no seats on the bed
- **Maintenance (GSI-Trupp):** two orange beacons on poles, generator, rear wall with a door, benches with tools. Repairs, salvages and arsenal are the game's own (`Vehicle_RepairBox_Base.et`), store 200 instead of 350. "Set up workshop" folds the gate down, opens the door, slides the ladder out and runs light and generator: only for the eye, the truck repairs in either state (playability)
- **Engineers (Pioniergerätesatz 2):** winch, chain saws, generator, pump, lights, barriers. Sides of the canvas rolled up at the start, so that the load shows. Store 300, four spades
- **Building** is the game's own, no script of ours: `SCR_CampaignBuildingProviderComponent` and `SCR_CampaignBuildingStartUserAction` on the truck, values as in the game's `Vehicle_EngineerBox_Base.et`
  - the menu only offers objects with the faction's label and the Bundeswehr has none. Its label `FACTION_BWAR` is added to neutral objects of the game (`tools/engineer_objects.json`, `change()`). No objects of our own, so the game's list, numbers and building sites stay as they are
  - supplies come out of the truck only in Conflict (seen with the truck set to US: 300, minus 10, 15 and 100). In Game Master the game only checks that there are enough
- Not tried: digging with the spade itself (the test called its function), taking down and the refund, two players, the Bundeswehr as a side in Conflict, too few supplies
- The labels also reach bases and the Game Master's Bundeswehr filter

### Not planned

| Version | Why not |
| --- | --- |
| Armoured cab (MSS, MSA) | new windscreen, doors, crow's nest: half a new cab. Later at most, as an MG3 version |
| Cable layers (FKB 10, FFKB 5, fibre) | nothing to do in the game |
| Fixed radio box | looks like the KrKw's box, does the same as the cabin |
| Fire engine FLF 1000 | the game has no fires to put out as a task |

### Places in Conflict

A light depot has 20 for all mods, the KAT1 uses 15. Ours are five: KrKw, BAT, troops, supplies, command post. Count the entries of the Bundeswehr Mod first (**test**).

## Main decision: truck and body are separate

On the KAT1 cab, frame and bed are one model. Every new version therefore needs its own body, bake and wreck. The Unimog is built in modules, as the game does it with the M997, whose ambulance box is a prefab of its own in a slot:

- `Unimog_Base`: frame, cab, axles, lamps, mirrors, plates, winch mount. One model, one baked sheet, one wreck.
- `Unimog_Body_KrKw`, `_BAT`, `_Flatbed`, `_FM1`: body with interior, own sheet, own wreck, in the slot `Body`.
- A new version is then a body plus one prefab. A fault in the cab is fixed once for all.

Rules:
- Colliders of the body join the truck (`MergePhysics`). A second unit inside the body must not bring Vehicle colliders of its own, on the KAT1 that made the truck jump.
- Seats and doors of the body are defined on the vehicle, the manager in the box is switched off, as on the M997.
- Attached parts have a destruction handler of their own: give it the same wreck model and `m_bDeleteAfterParentDestroyed 0`.

## Data

| | KrKw | BAT | Flatbed |
| --- | --- | --- | --- |
| Length | 5.74 m | 6.25 m | 5.56 m, 5.87 m with winch |
| Width | 2.30 m | 2.30 m | 2.30 m |
| Height | 2.98 m | 3.11 m | 2.83 m |
| Weight empty | 6.13 t | 6.26 t | 5.25 t, 5.53 t with winch |

- All: wheelbase 3.25 m, tyres 12.5 R 20, ground clearance 0.44 m, fording 1.20 m, turning circle 13.8 m, permitted weight 7.5 t, payload 2.0 t, axle loads 4.0 t each, tank 160 l
- Engine OM 352: 96 kW at 2800 rpm; later OM 366 A: 100 kW at 2400 rpm. 8 gears, 82 km/h. Rear wheel drive with front axle that can be engaged
- Winch: Werner F 64, 56 kN, up to 45 m
- Bed 3.15 x 2.20 m
- Medical box by Binz: outside 3.24 x 2.24 m, inside 3.115 x 2.115 m, **1.55 m high** (from a sales offer, check on photos)
- Load of the KrKw: 4 lying, or 2 lying and 3 seated, or 6 seated. BAT: 2 lying or 3 seated
- Seats in the KrKw: 2 in the cab, 1 medic in the box, two benches for 3; two sliding windows to the cab, two rear doors (from a forum, check on photos)

Main source: [Ulrichs Referenzbilder, Lkw 2t tmil gl](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/lkw-2t-tmil-gl-unimog-435-u1300l/). Others: [sales offer with box sizes](https://www.landwirt.com/en/used-farm-machinery,4090787,Unimog-U1300L-OM366-Sani-Reisemobil-Expeditionsmobil-in.html), [Bundeswehr](https://www.bundeswehr.de/de/ausruestung-technik-bundeswehr/landsysteme-bundeswehr/lkw-2t-gl-unimog).

## The ambulance in the game

At 1.55 m nobody stands upright in the box. The medic sits, patients are loaded from outside.

| Function | Way | Source |
| --- | --- | --- |
| 4 stretchers, two above each other per side | `SCR_PatientCompartmentSlot`, lying poses of the M997 | own, four work |
| Load casualty | `SCR_LoadCasualtySupportStationComponent` at the rear, takes the first free stretcher | game |
| Take casualty out | `SCR_RemoveCasualtyUserAction` at each stretcher and at the door | game |
| Medic seat that can treat | `SCR_DoctorCompartmentSlot`, reaches all four | game |
| Treatment outside, 7.5 m around the vehicle, same area and strength as the M997 (Andx) | `SCR_HealSupportStationComponent` | game |
| Medical supplies | `Ambulance_VirtualArsenalSlot`, small supply store | game |
| 2 + 3 and 6 seated | benches fold down, action at the rear, server decides | own |
| Rear doors, side lockers, step | as on the KAT1 | own |
| Interior light, white and blackout | as in the command post | own |

- **Changing the seating:** the game loads a casualty into the first free patient seat and does not ask whether it is folded away. The KAT1 also showed that `SetCompartmentAccessible` keeps nobody out, only a lock component does. So the loading station has its own list of places (tested on a server).
- No MG3 on ambulance and BAT. It belongs to the flatbed.

## ACE Medical

Read in the ACE scripts installed on this computer on 2026-12-27, nothing tried yet.

| ACE function | In a vehicle | What we do |
| --- | --- | --- |
| Bandage, tourniquet, morphine, epinephrine, chest seal | based on the game's healing action, which allows the medic seat | bandage works, the others are a **test** |
| Check vitals | allowed | works |
| CPR, tilt head, clear airway, reposition | switched off as soon as medic or patient sits in a vehicle | small add-on, see below |
| Take a patient out | ACE Carrying puts the patient straight on the shoulder | keep the game's action, works |
| Healing limit for medical kits | applies only to kits you carry, not to vehicles. Default: no limit, 10 health per step | setting full, stabilise, off. The station heals only wounds; blood, heart, airway and chest stay with ACE |

- **The Unimog itself does not depend on ACE.** Without ACE it works like the game's ambulances.
- **Add-on `Andx_Unimog_ACE`**, needs ACE Medical: allows CPR and airway care from the medic seat on patients on the stretchers, only in our ambulance. Same idea as the mod [ACE Actions in any med vehicle](https://reforger.armaplatform.com/workshop/6972E8D9671A9C18), written by ourselves. ACE plays CPR on the ground beside the patient, so the medic needs a pose in the seat or a progress bar without movement.
- **Healing station:** with the add-on perhaps only stabilise by default. That limits something only if the server also lowers ACE's own limit for kits.
- The add-on depends on ACE Dev. The release version has other IDs and would need an add-on of its own.
- We keep the game's seat classes and loading component without replacing them. Other litter mods (such as Phaseline - Medical, tested by its author with the M997) build on them.
- Check the ACE licence before writing code against its classes. Copy nothing.

## Emblem

- **Red Crystal** by default: hollow red square frame standing on its point, on white. Also on every public picture, in guide and Workshop.
- **Red cross** as an option: attribute of the vehicle in the Workbench and setting in the Game Master's window. Server decides, replicated and stored in saved games, like plates and signs on the KAT1.
- A third choice "none" costs nothing extra and suits covered vehicles.
- Places on the real one: both sides and the rear of the box, front, engine bonnet (photos).
- Both signs are protected by the Geneva Conventions and the ICRC treats use without permission as misuse. The crystal is no way around that. The game itself uses the plain red cross.

## Taken over from Fennek and KAT1

**Ready code**, with the new prefix and without names of a certain vehicle, so that a shared base mod stays possible later: signals, doors, parts on wrecks, winch and hook, carried items, mirrors, plates and signs, convoy flag, blackout light, warning lamps, supplies, removable canvas, cabin with door and light, depot slot, saved games, helpers in `tools/enf.py`, `workbench.py`.

**Lessons that change the order of work**

| Lesson | Consequence here |
| --- | --- |
| Four faults only showed on a server | server with one client from the trial on, not at the end |
| Replicated signals fail while a player drives | own signals component from the start, server decides |
| `EOnFrame` does not run on clients | movement by `CallLater` from the start |
| Surfaces were retrofitted on the Fennek | second UV set and sheets planned before the details |
| Pictures from Blender had to be replaced | only pictures from the game, previews 4:3 |
| Hands did not fit the wheel | choose the crew pose first, then place seat and wheel after it |
| Vests reach through backrests | seat points further forward |
| `UCX_` shapes that are too thin vanish, windows need colliders of their own | same collider rules from the first export |
| Every door needs a number the animation graph knows | choose the graph before the doors: M997 |
| Budget and price under a wrong ID count as props | game's ID `{5EDC86E4AF8908B6}` |
| Conflict checks parking slots and trips over parts without physics | depot slot guard included |
| Working folder and passwords nearly got published | only `addon/` is the project, server files outside |
| GitHub and Workshop were out of step | GitHub release first, then the same commit on the Workshop |

**Conflict:** a depot has 20 places for all mods, and the KAT1 already uses 15 at the light one. See Places in Conflict.

## Steps

Each step ends with a test and pictures, then Andx decides.

1. to 6. Done: trial, truck, cab inside, medical box, surfaces, functions. Suggested: leave out lockers that open (the storage opens at the rear), convoy flag together with the flatbed.
7. **ACE add-on:** put off, comes later (Andx). The ambulance works without it.
8. Done: the other versions, see The family.
9. **An evening with several players:** one drives, one treats, others get wounded. Before that the healing station once with ACE.
10. **1.0.0:** Left: GitHub repository with Pages (the texts already link to `Andx667/Andx_LKW_2t_mil`), GitHub release, Workshop, then its link in README, guide (`index.md`, `getting-started.md`).

## Risks

| Risk | What then |
| --- | --- |
| BWmod builds a Unimog too | agree on who does what |
| The real interior blocks the view of the lower patients | move the medic seat or the action points |
| An ACE update breaks the add-on | only the add-on fails, the ambulance keeps working |
| Emblem is objected to | exchange one texture |

There is already a transport Unimog on the Workshop ([Zwotonner Unimog 890](https://reforger.armaplatform.com/workshop/6B18A2E96A5E0C74), adapted from another mod, needs RHS). No ambulance was found.
