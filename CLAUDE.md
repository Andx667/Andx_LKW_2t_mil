# Andx' LKW 2t mil (Andx_Unimog)

Arma Reforger mod: the Bundeswehr's LKW 2t mil in six versions (KrKw, BAT, flatbed, command post, engineers, maintenance; nine vehicles), made by scripts like the Fennek and the KAT1. Own project of Andx.

- **Prefix** `Andx_Unimog`, also the seed for resource IDs. Never change either after the first release
- **Hard dependency**: Bundeswehr Mod (`59673B087BFF710C`). Refer to its files, never copy them
- **Andx Core** (`FF96AC6B3F21D326`, `../Andx_Core`): scripts shared with the other vehicle mods, called `Andx_Core...`. Change them there, and test the other mods as well. It has to be on the Workshop before a version of this mod that uses it is published
- **Read first**: `model/PLAN.md` (decisions, data, estimates, open steps), `docs/technical.md` and the lessons in `../kat1_dev/CLAUDE.md`, above all Vehicle in the engine and Server

## Goals (Andx, for all of their mods)
- Highest possible quality in textures, models and features, without forgetting user experience and actual playability.
- Where feasible, choose the server authoritative solution: the server decides and simulates, clients send inputs and show the result.

## Rules
1. `addon/` is the only part that gets published. Never publish test helpers.
2. Never edit generated files, change the script that writes them.
3. Reference photos are for measuring only: not in git, not published. Add every new one to `model/refs/SOURCES.md`.
4. Mark guesses in `model/PLAN.md` under estimates. Say what was tested and how. The plan is no diary: when a step is done, remove it there, keep lessons here and leave the history to git.
5. Commit, push, merge or publish only when asked. Every release is a GitHub release first, then the same commit goes on the Workshop under the same version number (see Releases in `CONTRIBUTING.md`). The guide goes online only through the workflow `docs.yml`, started by hand.
6. Changes that players notice also belong in `docs/` and `workshop/`, all in English only.
7. **Red Crystal on every public picture**, never the red cross.
8. The ambulance must work without ACE. Tests with ACE use the development version (ACE Dev).

## Build
1. `python model/measure.py`: solves the cameras of five photos together with the marked points, scale is the wheelbase. `at(photo, pixel, axis, value)` gives the place of any pixel on a plane. Left and right agree within 1 to 3 cm, the box comes out 3.22 m long (data 3.24)
2. `blender -b --factory-startup -P model/build_unimog.py [-- fast]`: truck, wheels, the bodies (`body_krkw.py`, `body_flatbed.py`, `cabin_fm1.py`) and kits (`generator.py`, `kit_engineers.py` ...), writes `unimog.blend` and with `pictures.py` the views through the same cameras (`renders/match_*.png`)
3. `python model/make_textures.py`: instruments and labels, places in `model/atlas.py`. Only after a change to them
4. `blender -b --factory-startup model/unimog.blend -P model/export_lights.py` (can run beside the next one) and `blender -b --factory-startup model/unimog.blend -P model/export_unimog.py`: detail levels, skeleton, colliders, lamps, live mirrors, wrecks, `export/manifest.json`
5. `blender -b --factory-startup model/export/unimog_export.blend -P model/bake_surface.py`: always after 4, second UV set and baked maps, FBX files again. 3 to 4 minutes, close Workbench first (it stops by itself if one runs). The groups `rest`, `gun`, `flatbed`, `bat`, `gear`, `fm1` and `kits` exist for export and bake; a group is exported to `export/<group>_export.blend` and has to be baked from there. Two groups can bake side by side
6. `python model/make_surfaces.py [Paint] [Truck] [Front] [Cab] [KrKw] [Room] [Bed] [Seats] [Gun] [Bat] [Gear] [Fm1] [Post] [Engineer] [Workshop] [Wreck]`: textures, three can run side by side. `python model/make_sign_textures.py` only after a change to plates, signs, emblems or nets
7. `python tools/build_addon.py` (its parts are in `tools/unimog/`, each builds on the one before: truck, medical, ambulances, gun, flatbeds, command_post, load_trucks, game), `python tools/workbench.py import`

`python tools/workbench.py start`, then `import`, `tool <command>` (`Andx_UnimogNetApi.c`). Never bake while a Workbench runs.

**Pictures:** `python model/game_pictures.py [previews] [thumbnail] [front] [box] [cab] [night] [details] [flatbed] [gun] [canvas] [loads] [bat] [command] [engineers] [maintenance]`, with a running game and a large World Editor window. `tool soldier <prefab>` chooses the soldiers for `crew`. Look at each picture before it goes in.

## How it fits together
`build_unimog.py` also runs `cab_interior.py`. Names decide the bone: `Steering_` turns with the wheel, `Needle_` has a bone each, `Door_In_..._L` moves with the door, `In_` is fixed.

**Medical box:** `body_krkw.py`. Doors and steps are models of their own (`LEAVES` in the export) in slots on bones of the truck (`v_krkw_...`). One action (`Andx_UnimogSignalAction`) moves both rear doors and the ladder, one the side door and its step; the server keeps the state. Names starting with `Room_` fall away earlier with distance. The burnt doors are part of the wreck. Right side door as on the Flecktarn trucks in the photos, also a way in for the medic.

**Flatbed:** `body_flatbed.py`, measured with `measure_flatbed.py`. Two vehicles: `Unimog_Flatbed_Troops` (eight seats back to back, looking outwards) and `Unimog_Flatbed_Supplies` (400 supplies in two stacks). Boards, gate, bows and seats are models of their own on bones of the truck (`v_flatbed_...`). Boards open to 162 degrees, more would push their rails into the rear tyres; the gate to 140, where it rests on the coupling. People get in over the gate at any time, over a side board only while it is down, and leave over their own board if it is down (`Andx_UnimogBoardGetInAction`, `Andx_UnimogGetOutAction`). `Andx_UnimogSuppliesComponent` burns the supplies with the truck.

**Cab parts:** `cab_variants.py` cuts roof and rear panel out of the cab and makes them parts of their own in slots: rear panel with one window (KrKw) or two (flatbed), closed roof or the one with hatch, hood, frame and the gunner's stand. Places of the ring were measured with `measure_roof.py`.

**MG3:** `roof_gun.py`. The gun is the model of kingstonlee96 (`model/third_party`, CC BY 4.0: name them wherever the mod is published), sorted into parts by `load_gun()`; ring, foot and back rest are ours. Two models: `Unimog_Mount` (ring) and `Unimog_MG3`. In the MG3 versions the gunner replaces the co-driver, so `CODRIVER` is a seat of the other trucks and not of the base. The gunner gets in by the right door (door 3 of the animation graph) and stands 2 cm behind the middle of the ring. Belts lie in the store of the truck. Bones: `w_root` post with box and lid, `w_turret_vertical` cradle, `w_gun` slides in it with every shot and carries sights, hands and moving parts, `w_belt_00` to `19` the rounds. `Andx_UnimogGunComponent` moves them all by the timeline of the reload; the game reloads, the server passes on only that it has begun. The hands follow `w_hand_l` and `w_hand_r`. Recoil: `KICK` in `tools/unimog/gun.py`.

**BAT:** box of the KrKw with another right half, air conditioner and generator. `Andx_UnimogSeatingComponent` works with one side.

**Command post and workshop:** both derive from `Andx_UnimogStationComponent`: state on the server, movement by timer on each machine, lamps and generator sound, packs up above 1 m/s. `Andx_UnimogCommandPostComponent` adds door, masts and the spawn point, `Andx_UnimogWorkshopComponent` tailgate, door and ladder. `tool station 0|1`, `tool beacons 0|1` (blue lights and orange beacons are the same component).

**Engineers and maintenance:** the flatbed with a fixed load. Building and repairing are the game's own. `tools/engineer_objects.json` lists the 16 objects that get the label of the Bundeswehr. The repair box brings its supply actions, so its slot has no `RegisterActions`, or they are listed twice.

**Winch:** `winch.py`, only to look at: every photo shows it under its tarpaulin. Slot `Flatbed_Winch` on every flatbed, can be emptied in the World Editor.

**Convoy flag:** `flag_pole.py` makes pole and brackets (`manifest_flag.json`), the cloth is the game's animated flag. `Andx_UnimogFlagComponent` holds the state on the server: none, blue, green.

**Window covers:** covers of windscreen, door windows and headlamps, `blender -b --factory-startup model/unimog.blend -P model/window_covers.py` (`-- pictures` for views) and `python model/make_window_cover_textures.py`, own manifest, no baking. Rays find what lies below and a taut skin is stretched over it. What the crew sees is a second surface on the panes, facing inwards: through the glass the reflection of the sky hides the cloth. `Andx_UnimogWindowCoversComponent` spawns three local entities while they are fitted, the door covers on the bones of the doors, and keeps the headlamps off on the server. `tool covers 0|1`. After a change to the front of the cab run it again.

**Guide cross:** `guide_cross.py`, the part of the KAT1 at 0.885 of its size. `export_lights.py` makes the lit copy from the faces of `Convoy_Cross`.

**Canvas:** `blender -b --factory-startup -P model/canvas.py` and `python model/make_canvas_textures.py`, no baking, a sheet of its own (4.85 m, 2048 pixels) on which the cloth lies unrolled. Seven models in four slots (roof with front wall, left side, right side, flap), sides and flap each hanging or rolled up, without colliders, and the strap across the rear. `Andx_UnimogCanvasComponent` on the truck holds the state on the server, every computer changes the models. A side board opens only while the side above it is rolled up or the canvas is down, a side comes down only over a closed board. The strap is unhooked while the flap is down.

**Close-up parts of the cab** (issue 8): `cab_closeup.py`, run last by `build_unimog.py`, makes parts marked `fine` for level 0 of the truck; those they replace are marked `coarse` and stay in the levels behind, which are the former levels 0 to 3. Lamps, live mirrors, colliders and wrecks are still made from the coarse parts. A fine part of another model (roof, rear panel, horns, blue lights) stops the export: only the truck has the extra level. Measured on a GTX 1650 (4 GB), ten trucks of 1.1.1 against ten new ones in turns, three rounds, flat test world: from 9.5 m 0.3 ms more per frame (about 55 to 54 fps, ambulance and flatbed), at 25 and 70 m within 0.15 ms. Graphics memory was not compared.

**Close-up parts of wheel and chassis:** `chassis_closeup.py` and `wheel_closeup.py`, run after `cab_closeup.py` in the same way; the wheel has one level more too. The front mud flaps belong to the cab script. After a change bake `rest`. Measured like the cab, 1.2.0 against the new ones: no difference at any distance (ambulance and flatbed, about 122 fps from 9.5 m). In single rounds the rate halves for some seconds with either model: look at the course, not at the mean. Measure with one Workbench open only.

**Close-up parts of the flatbed:** `flatbed_closeup.py`, run after `chassis_closeup.py` in the same way, for bed, side boards (also the bare ones of the command post), gate and bows: `CLOSE` in the export names the models with one more level, `levels()` writes them. Seats and winch stay as they are. After a change export and bake `flatbed`. Ten trucks, old against new in turns, four rounds, GTX 1650: no difference at 10, 25 and 70 m beyond the scatter of 0.3 ms (one round at 70 m 0.8 ms). `tool spawn` needs a fifth word (`keep`) to leave the truck before it standing. Close Workbench before a bake, it imports the half written `.fbx` files by itself.

**Close-up parts of the medical box and the command post's cabin:** `bodies_closeup.py`, run after `flatbed_closeup.py`. `noted()` in `build_unimog.py` keeps the calls that made turned parts, bolts and bars in `CALLS`, the script makes them again with more sides; everything else is a copy with rounder edges. `KEEP` lists what stays as it is. After a change export and bake `fm1` and `rest`; if the pictures `surf_Front` and `surf_Cab` come out the same and the truck was not changed, the files of truck, wheel, cab, lights and mirrors can go back to the committed ones. Ten trucks, old against new in turns, four rounds, GTX 1650: at most 0.3 ms apart at 10, 25 and 70 m in undisturbed rounds. Some rounds, old and new, were disturbed by up to 13 ms, for the command post at 10 m three of four, so that value is weak. Test the doors with a crouching soldier on a platform outside: one inside is pushed out by the fittings and says nothing.

**Surfaces:** sheets of 4096 pixels, 300 to 500 pixels per metre, the gun more: Truck (chassis and wheel), Front (outside of the cab with bumper and fenders), Cab, KrKw (box, doors, steps), Room (inside of the box), Bed (flatbed with winch), Seats (its seats) and Gun (MG3 and its ring). A new version of the family brings only its own sheets. The camouflage lies in the first UV set and is traced in metres (`camo_pattern.py`), five views, checked by drawing it over the straightened photos. Plain colours are swatches: `SWATCH` in the export and `WHAT` in `make_surfaces.py` must have the same order. Steel parts that are painted in the photos are in `STEEL_PAINTED`, painted parts without camouflage in `GREEN`.

**Markings:** `markings.py` lays flat faces (`Mark_`) with exchangeable materials. `Andx_UnimogMarkingsComponent` on the truck serves truck, box and doors: emblem (crystal, cross, none), plate, tape over the plates, tactical sign. Editable in the World Editor; the server can change emblem and tape while playing (`SetEmblem`, `SetPlateTaped`). `tool mark "emblem 1"` tests it.

**Lights:** `export_lights.py` makes what turns or glows from `unimog.blend`, without baking (`manifest_lights.json`): mirror and bulb of the blue lights, their lit dome and beam, lit ceiling lamps. `Andx_UnimogLampsComponent` holds the switches on the server; every computer with a picture spawns the glowing parts itself and turns them by the clock of the world. The domes are glass, the mirror inside is always there. Room light: white, blackout, off. The same script makes what glows on the dash and the convoy cross: dials, high beam, indicators and cross belong to the game's light manager, handbrake, battery and stop lamp to `Andx_UnimogWarningLampsComponent`. Blackout light (type SearchLight) lights only cross and dials.

**Seating:** each side carries two stretchers or a bench for three (`Andx_UnimogSeatingComponent`, 4 lying to 6 seated), switched at the open rear or from the medic seat, only while the side is empty. The upper carrier turns on a bone (`KrKw_Carrier`), stretcher and bench are models that are shown or hidden (`KrKw_Lying`, `KrKw_Seats`). The component finds the places by their order in the prefab: stretchers by turns left and right, left bench, right bench. Places that are not there are not offered, not used by the loading station and closed to AI.

**Ambulance:** `Andx_UnimogAmbulanceComponent` has the healing setting (full, stabilise, off) and lets doors open by themselves for whoever gets in, is loaded or leaves; they close after 4 s unless somebody opened them by hand. The healing station on the box asks it. Supplies: 100, starts empty like the game's M997. The game counts only stores in slots, never one on the vehicle itself, so `Unimog_supplies` is the game's supply box without a model.

**Siren:** `python tools/make_siren.py` (needs numpy and soundfile) cuts the loop `addon/Sounds/Unimog_Siren.wav` out of the recording of Work With Sounds / Konrad Gutkowski (`model/third_party`, CC BY 4.0: name them wherever the mod is published), `tools/unimog/siren.py` the sound project (`.acp`) that plays them in a loop. The switch sits in `Andx_UnimogLampsComponent`, apart from the blue lights; every computer plays the sound itself and asks twice a second whether it still runs. A vehicle has a siren if `m_sSirenSound` names a sound. `tool siren 0|1`. `AudioSystem.IsSoundPlayed` is true once a sound is over, not while it plays.

**Game Master, saves, Conflict:** settings for emblem, healing, seating, blue lights and tape; tape, emblem, healing, seating and lamps are saved; the KrKw stands in the depot catalogue of the Bundeswehr for 185 supplies like the M997. Pictures: `python model/game_pictures.py`.

**Crew poses:** `tools/crew_anims.py` joins two sets of the game: driver and co-driver from the Ural, patients and medic from the M997. Wheel, pedals, gear knob and handbrake stand where the Ural driver's hands and feet go.

The property `part` of an object (truck, wheel, krkw) decides which model it goes to; blue lights and horns belong to the ambulance.

## Lessons
- Parts with colliders of their own that move with the truck need `SimState Collision`, `ModelGeometry 1`, `Kinematic 1` and `MergePhysics 1` in their slot, like the doors of the UAZ-469. With `Static 1` the parked truck trembles at 0.2 m/s for good and shoots off as soon as a part is removed.
- Nobody can stand in the medical box, it is 1.6 m high: a soldier spawned there is pushed about. Test its doors from outside with `tool walk "x y z dx dz seconds crouch"` from a supply stack behind the truck; `tool trace` also finds colliders that stop only bullets.
- A truck just spawned sleeps in the air and reads 0 mm/s. Wake it (`tool drive "1 0 0 1"`, then `tool rest park`) before measuring whether it is at rest.
- The burnt truck has none of the truck's bones: parts that stay on the wreck need `v_root` with an offset in their slot (`placed()`), on a missing bone they fall to the middle of the truck.
- The game deletes a body in a slot together with its truck unless its handler has `m_bDeleteAfterParentDestroyed 0`.
- Animations about the forward axis: plus tilts the top to the right. Measure the direction halfway (`tool bones`), the end position of a part that turns by nearly 180 degrees looks alike both ways: boards and side step first swung through the body.
- Saved games: read the values in the order in which they were written. A skipped one makes all later ones fail without an error.
- Lenses on the truck need unlit materials of their own, only the shells before them use the glowing ones.
- The HMMWV's hands steer in a plane 66 degrees from level, the Ural's 41. Measure the hands over the whole turn of the wheel, not only straight ahead, and fit the rim to the closed fingers.
- In the photos of the dash the wheels are turned: straight ahead both spokes point down.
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
- A vehicle has one set of crew animations. We use the M997's (`M997_player.asi`): patients seat type 2 and 3, medic 4, driver and co-driver as in the HMMWV. Driver and co-driver come from the Ural since step 3, see Crew poses.
- Patients lie with their heads to the medic: turned by 180 degrees, so seat types 2 and 3 change sides.
- The rear door needs `FakeDoor 1`. Otherwise the game waits for an animated door and never lets a patient out, without an error message.
- A wheel without a hit zone is invisible.
- ACE has extra code for test builds: server and client both need `-scrDefine ENABLE_DIAG`, otherwise the client is refused (checksum).
- Actions started by a script need the door set before they are checked.
- Healing: the game offers it only with a medical kit held in the hand and never while the wounded bleed. A kit alone reaches 0.25 health at the lowest priority, so a station limited to that would do nothing; ours stabilises to 0.5. The server adds 0.05 on purpose. No action of the game lets a station heal blood.
- ACE Medical raises the limit of carried kits to 1 (`m_fMedicalKitMaxHealScaled`), 10 instead of 100 health per step, and leaves stations on vehicles alone.
- Saved games need a real mission (header): a server started with only a world stores nothing.
- Pictures of lamps: at dusk (20.2 to 20.3 on Arland), at night only the lamps show. The blue lights turn, so take several and keep the brightest.
- Moving parts with a collider must stay clear of bed, frame and wall: the door of the workshop touched the floor of the bed and the truck jumped. To find such a part, detach one after the other (`tool detach <slot>`) and measure the rest.
- FBX files carry the Windows user name in their paths: every export ends with `manifest.no_user_name(file)`.
- The Workbench keeps files open: close it before an export.
- Test scripts: teleporting a seated player moves the whole vehicle and leaves it hanging in the air until something wakes it. `GetInUserAction` needs the door index first (`SetCompartmentDoorInfoIndex`), or it reports an obstructed seat.
- Spawning at radio vehicles is off at the start of a Game Master scenario (`tool spawnpoints 1` allows it).
- Pictures: a World Editor window under 1400 pixels makes them soft. Widen it before `tool play`, resizing during the game stops the screenshots.
- `Animation.SetBone` counts from the pose of the model and wants radians: yaw, pitch (plus = front up), roll (plus = clockwise seen from behind), turned in this order. Children follow.
- A gun made from `MG_M240_coax_base` has no recoil on a mount: the game's mounted guns have `SCR_RecoilForceAimModifier`.
- `DoReloadWeaponWith` reloads at once, without the state `RELOADING`. To test a reload be the gunner and use `tool input "TurretReload 1 0.3"`. The magazine counts 1 as soon as it starts.
- Models from Sketchfab have every face on its own: weld them first, or they look faceted and fall into thousands of pieces on the sheet.
- One computer can join the test server only once, a second client with the same account is thrown out.
- Removing static variables while Workbench runs crashed it at `reload`: restart it instead.
- Workbench adds notes of its own to every `.xob.meta` it imports. Close it and run `build_addon.py` once more before a commit, then only the real changes are left.
