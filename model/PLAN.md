# Andx' Unimog: plan

Lkw 2 t tmil gl, Unimog 435 (U1300L). First release: the ambulance (KrKw). Everything is laid out so that the rest of the family follows on the same truck.

State 2026-12-27: trial, truck, cab inside, medical box and surfaces (step 5) are done, functions (step 6) are done except for two open suggestions. See "Truck: how it fits together" and "Results of the trial". Points marked **test** are read from files or photos and not tried yet.

## Decisions

| Topic | Decision |
| --- | --- |
| Emblem | Red Crystal is the default and the only one on public pictures. The red cross is an option in the Workbench and in the Game Master |
| ACE | development version (ACE Dev) |
| Paint | Flecktarn only |
| Winch | not on ambulance and BAT, only on the flatbed. No source names or shows one on them: none on the fronts in the overview of about 80 photos of the KrKw, and the data list winch weights apart from KrKw and BAT. This rests on missing evidence, not on a statement |
| Name | `Andx_Unimog`, title "Andx' Unimog" (suggested, not objected) |

**Open:** does the BWmod team plan a Unimog? Not asked yet. The model was started without waiting (Andx, 2026-12-27).

## Truck: how it fits together

1. `python model/measure.py`: solves the cameras of five photos together with the marked points, scale is the wheelbase. `at(photo, pixel, axis, value)` gives the place of any pixel on a plane. Left and right agree within 1 to 3 cm, the box comes out 3.22 m long (data 3.24)
2. `blender -b --factory-startup -P model/build_unimog.py [-- fast]`: truck, wheels and `body_krkw.py`, writes `unimog.blend` and with `pictures.py` the views through the same cameras (`renders/match_*.png`)
3. `python model/make_textures.py`: instruments and labels, places in `model/atlas.py`. Only after a change to them
4. `blender -b --factory-startup model/unimog.blend -P model/export_lights.py` (can run beside the next one) and `blender -b --factory-startup model/unimog.blend -P model/export_unimog.py`: detail levels, skeleton, colliders, lamps, live mirrors, wrecks, `export/manifest.json`
5. `blender -b --factory-startup model/export/unimog_export.blend -P model/bake_surface.py`: always after 4, second UV set and baked maps, FBX files again. 3 to 4 minutes, close Workbench first (it stops by itself if one runs)
6. `python model/make_surfaces.py [Paint] [Truck] [Cab] [KrKw] [Room] [Wreck]`: textures, three can run side by side. `python model/make_sign_textures.py` only after a change to plates, signs, emblems or nets
7. `python tools/build_addon.py`, `python tools/workbench.py import`

`build_unimog.py` also runs `cab_interior.py`. Names decide the bone: `Steering_` turns with the wheel, `Needle_` has a bone each, `Door_In_..._L` moves with the door, `In_` is fixed.

**Medical box:** `body_krkw.py`. Doors and steps are models of their own (`LEAVES` in the export) in slots on bones of the truck (`v_krkw_...`). One action (`Andx_UnimogSignalAction`) moves both rear doors and the ladder, one the side door and its step; the server keeps the state. Names starting with `Room_` fall away earlier with distance. The burnt doors are part of the wreck. Right side door as on the Flecktarn trucks in the photos, also a way in for the medic.

**Surfaces:** four sheets of 4096 pixels, 340 to 500 pixels per metre: Truck (with wheel), Cab, KrKw (box, doors, steps), Room (inside of the box). A new version of the family brings only its own sheets. The camouflage lies in the first UV set and is traced in metres (`camo_pattern.py`), five views, checked by drawing it over the straightened photos. Plain colours are swatches: `SWATCH` in the export and `WHAT` in `make_surfaces.py` must have the same order. Steel parts that are painted in the photos are in `STEEL_PAINTED`, painted parts without camouflage in `GREEN`.

**Markings:** `markings.py` lays flat faces (`Mark_`) with exchangeable materials. `Andx_UnimogMarkingsComponent` on the truck serves truck, box and doors: emblem (crystal, cross, none), plate, tape over the plates, tactical sign. Editable in the World Editor; the server can change emblem and tape while playing (`SetEmblem`, `SetPlateTaped`). `tool mark "emblem 1"` tests it.

**Lights:** `export_lights.py` makes what turns or glows from `unimog.blend`, without baking (`manifest_lights.json`): mirror and bulb of the blue lights, their lit dome and beam, lit ceiling lamps. `Andx_UnimogLampsComponent` holds the switches on the server; every computer with a picture spawns the glowing parts itself and turns them by the clock of the world. The domes are glass, the mirror inside is always there. Room light: white, blackout, off. The same script makes what glows on the dash and the convoy cross: dials, high beam, indicators and cross belong to the game's light manager, handbrake, battery and stop lamp to `Andx_UnimogWarningLampsComponent`. Blackout light (type SearchLight) lights only cross and dials.

**Seating:** each side carries two stretchers or a bench for three (`Andx_UnimogSeatingComponent`, 4 lying to 6 seated), switched at the open rear or from the medic seat, only while the side is empty. The upper carrier turns on a bone (`KrKw_Carrier`), stretcher and bench are models that are shown or hidden (`KrKw_Lying`, `KrKw_Seats`). The component finds the places by their order in the prefab: stretchers by turns left and right, left bench, right bench. Places that are not there are not offered, not used by the loading station and closed to AI.

**Ambulance:** `Andx_UnimogAmbulanceComponent` has the healing setting (full, stabilise, off) and lets doors open by themselves for whoever gets in, is loaded or leaves; they close after 4 s unless somebody opened them by hand. The healing station on the box asks it. Supplies: 100, starts empty like the game's M997. The game counts only stores in slots, never one on the vehicle itself, so `Unimog_supplies` is the game's supply box without a model.

**Game Master, saves, Conflict:** settings for emblem, healing, seating, blue lights and tape; tape, emblem, healing, seating and lamps are saved; the KrKw stands in the depot catalogue of the Bundeswehr for 185 supplies like the M997. Pictures: `python model/game_pictures.py`.

**Crew poses:** `tools/crew_anims.py` joins two sets of the game: driver and co-driver from the Ural, patients and medic from the M997. Wheel, pedals, gear knob and handbrake stand where the Ural driver's hands and feet go.

The property `part` of an object (truck, wheel, krkw) decides which model it goes to; blue lights and horns belong to the ambulance.

| Measured in the game | Unimog | Data |
| --- | --- | --- |
| Turning circle | 14.1 m | 13.8 m |
| Speed held in top gear, 6.5 t, flat | between 71 and 81 km/h | 82 km/h |

**Estimates:** gears (7, evenly spaced, top gear direct), axle ratio 6.5, springs and dampers, torque 363 Nm, rolling drag, seat height, roof of the cab inside (headlining, visors, lamp), left half of the combined gauge, unread labels, middle of the spare wheel, everything behind the wheels that no photo shows from the side. Engine sound is that of the game's M923A1, also an inline six diesel; nobody has listened to it yet.

**Estimates of the surfaces:** camouflage of both roofs (no photo shows them), number Y-435 207 and the 2 on the sign are invented.

**Estimates of the lights:** inside of the blue domes, switch for the room light at the rear right. Real blue lights turn about 170 times a minute, ours 110 (Andx finds that better to look at).

**Estimates in the box:** depth of cupboard, shelf and cabinet, what lies on the shelves, middle of the roof hatches, place of the lamps, side locker doors, size of the bench. The upper stretcher vanishes while the bench is up.

**Known flaws:** radiator guard is provisional. Closed doors of the box stop bullets but not people. AI soldiers leave the box with the game's animation and may end inside it. Air pressure needles stand still, the game has no signal for it.

**Lessons**
- The game deletes a body in a slot together with its truck unless its handler has `m_bDeleteAfterParentDestroyed 0`.
- Lenses on the truck need unlit materials of their own, only the shells before them use the glowing ones.
- The HMMWV's hands steer in a plane 66 degrees from level, the Ural's 41. Measure the hands over the whole turn of the wheel, not only straight ahead, and fit the rim to the closed fingers.
- In the photos of the dash the wheels are turned: straight ahead both spokes point down and the star stands upright.
- Holes in the cab show only from inside: cast rays from the seats in all directions.
- Stop the game before opening another world, or Workbench hangs. A new script class in a prefab needs a restart of Workbench.
- Low beam hangs on the light type `Presence`, not on `Head`.
- The game's animations for getting out of stretchers and medic seat end about a metre beside the seat, inside our box, not at the exit point. `Andx_UnimogGetOutAction` uses the teleport exit; the key for getting out runs the same action.
- With `AnimDoorIndex 3` the soldier counts as seated but stays standing outside. The side door uses 2 like the rear.
- Doors with `FakeDoor` need no open and close actions of the game, they would only show entries without effect.
- Wires in the model need 9 mm, or they flicker from a few metres on.
- After switching light in a dark room wait 5 s before a picture: the eye of the game adapts slowly.
- Baking beside an open Workbench took 14 instead of 3 minutes: it holds the graphics memory.
- Pictures taken right after spawning show the coarsest model. Wait, or take the first picture twice.
- A light in the cab follows the main switch only with `IsPresenceLight 1`, the light type `Presence` alone does nothing.
- A disc or shell that shows from behind but not from the front has its faces the wrong way round.
- The truck tilting on the test server after some seconds is the sloping meadow: it settles as soon as its physics wake up.
- A soldier whose way to the door is blocked is put into the seat without the door opening. Test doors on open ground.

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

**Lessons**
- A vehicle has one set of crew animations. We use the M997's (`M997_player.asi`): patients seat type 2 and 3, medic 4, driver and co-driver as in the HMMWV. Driver and co-driver come from the Ural since step 3, see Crew poses.
- Patients lie with their heads to the medic: turned by 180 degrees, so seat types 2 and 3 change sides.
- The rear door needs `FakeDoor 1`. Otherwise the game waits for an animated door and never lets a patient out, without an error message.
- A wheel without a hit zone is invisible.
- ACE has extra code for test builds: server and client both need `-scrDefine ENABLE_DIAG`, otherwise the client is refused (checksum).
- Actions started by a script need the door set before they are checked.

## The family

| Step | Version | Use in the game | Photos on Ulrichs page | New work |
| --- | --- | --- | --- | --- |
| **1.0** | **KrKw**, ambulance | evacuation and treatment | 489 | truck, cab, medical box |
| **1.1** | **BAT**, emergency doctor | 2 lying or 3 seated, more equipment | 241 | generator on the front bumper, air conditioning on the roof, other interior |
| **1.2** | **Flatbed with canvas** | 8 to 9 soldiers or supplies, winch | 997 | bed, bows, canvas, benches |
| **1.3** | **FM I cabin** | small command post or radio truck | 307 | cabin with interior, sits on the flatbed |
| later | Maintenance team (GSI) | small repair truck | 303 | tool fit-out on the flatbed |
| ideas | Cable layer FKB 10, fixed radio box, fire engine FLF 1000, armoured cab | little or none | 219, 73, 59 | |

Photo counts by script, may include duplicates. The BAT was converted from the KrKw, so both share the box.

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
| Treatment outside, 5 m around the rear | `SCR_HealSupportStationComponent` | game |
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
| Healing limit for medical kits | applies only to kits you carry, not to vehicles | our station would heal fully and bypass ACE: limit it |

- **The Unimog itself does not depend on ACE.** Without ACE it works like the game's ambulances.
- **Add-on `Andx_Unimog_ACE`**, needs ACE Medical: allows CPR and airway care from the medic seat on patients on the stretchers, only in our ambulance. Same idea as the mod [ACE Actions in any med vehicle](https://reforger.armaplatform.com/workshop/6972E8D9671A9C18), written by ourselves. ACE plays CPR on the ground beside the patient, so the medic needs a pose in the seat or a progress bar without movement.
- **Healing station:** a setting for how far it heals, for Game Master and mission. Suggestion: full without ACE, and with the add-on only stabilise, like a carried kit.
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

**Conflict:** a depot has 20 places for all mods, and the KAT1 already uses 15 at the light one. The Unimog gets three at most: KrKw, BAT, flatbed. Count the entries of the Bundeswehr Mod first.

## Steps

Each step ends with a test and pictures, then Andx decides.

1. Done: trial.
2. Done: truck.
3. Done: cab inside.
4. Done: medical box.
5. Done: surfaces.
6. **Functions.** Done: automatic doors, healing setting, supplies, plate tape, blue lights, room light, warning lamps and dials, blackout light, seating, saves, Game Master, Conflict. Suggested: leave out lockers that open (the storage opens at the rear), convoy flag together with the flatbed. Open: siren.
7. **ACE add-on:** put off, comes later (Andx). The ambulance works without it.
8. **Server test**, then an evening with several players: one drives, one treats, others get wounded.
9. **Guide, Workshop texts, 1.0.0:** GitHub release, then Workshop.
10. **BAT**, then flatbed, then cabin, each as a release of its own.

## Risks

| Risk | What then |
| --- | --- |
| BWmod builds a Unimog too | agree on who does what |
| The real interior blocks the view of the lower patients | move the medic seat or the action points |
| An ACE update breaks the add-on | only the add-on fails, the ambulance keeps working |
| Emblem is objected to | exchange one texture |

There is already a transport Unimog on the Workshop ([Zwotonner Unimog 890](https://reforger.armaplatform.com/workshop/6B18A2E96A5E0C74), adapted from another mod, needs RHS). No ambulance was found.
