"""Bare truck that every version is based on: materials, textures, wheels, doors, lights, mirrors, dashboard, plates, convoy flag. Part of tools/build_addon.py"""
import re
import json
import sys

from enf import A, animation, CARGO_IDS, CORE, I, MAN, MATERIAL, PILOT_IDS, context, door_actions, emat, game_action, guid, indent, meta, model, nl, prefab, proc, ref, ROOT, seat_actions, write
from crew_anims import M997, URAL

FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod
CREW = '"{F75723B07DC7667B}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"'
SIZE = MAN["size"]
RADIUS = SIZE["radius"]
MASS, BAT_MASS = 6130 + 370, 6260 + 370      # KrKw 6.13 t, BAT 6.26 t with driver's kit, fuel and crew
SUPPLY_MAX, BAT_SUPPLY = 100, 200      # as the game's M997, starts empty like that; the BAT twice as much (Andx)
ENGINEER_SUPPLY, SHOP_SUPPLY = 300, 200      # the game's engineers truck 550, its repair truck 350: both are bigger
HITCH, MAX_TRAILER = (0, 0.865, -3.03), 9500      # pin of the jaw coupling in model/chassis_closeup.py; kg with continuous brake, see model/PLAN.md
SPRING, DAMPER = 118, (5200, 7600)      # kN/m per wheel: load without the wheel / MaxTravelDown, as on the KAT1; dampers estimated the same way

PREVIEWS = "UI/Textures/EditorPreviews/Unimog"
PREVIEW = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435", "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}      # the game's settings for these pictures: sRGB, otherwise the menu shows them too bright
for tif in sorted((ROOT / PREVIEWS).glob("*.tif")):
    meta(f"{PREVIEWS}/{tif.stem}.edds", "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf"' for p, g in PREVIEW.items()})
CABIN = dict(DisableInteriorProbes=0, DisablePriorityProbes=0)      # lit by the probe of the room, needs a BOXVOL_ in the model
# ---- textures of model/make_surfaces.py, make_sign_textures.py and make_textures.py
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").rglob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind == "BCR" else ({}, "")
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()})


def tex(name):
    return ref(f"{A}/Data/{name}.edds")


SHARED = {"steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
          "rubber": ("{B141E00CC94C086A}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_BCR.edds", "{89995B9E103B5AF4}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_NMO.edds")}      # textures of the game


def surface(sheet, seed, base, dirt, mud, rough, over, tint, **more):
    """Material with baked edges, recesses, wear and dirt, as on the KAT1. base = colour and normal/metal texture of layer 1, over = (layer, kind, colour, tiles over the sheet, roughness, metalness, strength of its grain)"""
    size = MAN["sheets"][sheet]
    uv = lambda key, scale: f'MatUVTransform "{{{guid(seed + sheet + key)}}}" {{\n  TilingU {scale:g}\n  TilingV {scale:g}\n }}'
    out = dict(DisablePriorityProbes=1, Color_1="1 1 1 1", BCR_1=tex(base[0]), NMO_1=tex(base[1]), Roughness_1=rough, UVSrcGlobalMaps='"UV set 2"', UVSrcGlobNormal='"UV set 2"', GlobalNMOMap=tex(f"Unimog_{sheet}_NMO"), VFXMap=tex(f"Unimog_{sheet}_VFX"), MaskMap=tex(f"Unimog_{sheet}_MASK"))
    out.update(more)
    if tint:
        out["GlobalMCRMap"] = tex(f"Unimog_{sheet}_MCR")
    i, kind, colour, scale, ro, metal, grain = over
    out.update({f"Enabled_{i}": 1, f"Color_{i}": colour + " 1", f"BCR_{i}": f'"{SHARED[kind][0]}"', f"NMO_{i}": f'"{SHARED[kind][1]}"', f"UVTransform_{i}": uv(f"layer{i}", scale), f"Roughness_{i}": ro, f"Metalness_{i}": metal, f"DetNormal_{i}": grain})
    out.update(UVSrcDirt='"UV set 2"', DirtOpacity=dirt, DirtLayerSharpness=0.8, DirtColor="0.16 0.135 0.1 1", DirtRoughness=1.6,
               DirtBCRMap='"{366028E90066FC57}Assets/_SharedData/Dirt/ST_Dirt_Sand_BCR.edds"', DirtMaskMap='"{B62129F4BA24B2EA}Assets/_SharedData/DetailMask/ST_Concrete_04_Mask1.edds"', DirtUVTransform=uv("dirt", round(0.7 * size, 2)),
               UVSrcMud='"UV set 2"', MudOpacity=mud, MudColor="0.11 0.098 0.08 1", MudRoughness=2, MudMetalness=0,
               MudBCRMap='"{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"', MudNMOMap='"{96EF3CD8C8E643BA}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"', MudMaskMap='"{816ABEBED1A52FF3}Assets/_SharedData/DetailMask/ST_Mud_01_Mask.edds"', MudUVTransform=uv("mud", round(0.8 * size, 2)))
    return out


# every part has its own place on one of the sheets, the second UV set (model/bake_surface.py): sheet, dirt and mud, dirt and mud on plain colours, more
for s, wet, dry, more in (("Truck", (0.05, 0.12), (0.2, 0.25), {}), ("Front", (0.05, 0.12), (0.2, 0.25), {}), ("KrKw", (0.05, 0.12), (0.2, 0.25), {}), ("Cab", (0.04, 0.02), (0.06, 0.03), CABIN), ("Room", (0.02, 0), (0.02, 0), CABIN), ("Bed", (0.05, 0.12), (0.2, 0.25), {}), ("Seats", (0.03, 0.06), (0.06, 0.06), {}), ("Gun", (0.04, 0.04), (0.05, 0.05), {}), ("Bat", (0.02, 0.02), (0.02, 0), CABIN), ("Gear", (0.05, 0.12), (0.2, 0.25), {}), ("Fm1", (0.05, 0.12), (0.2, 0.25), {}), ("Post", (0.02, 0), (0.02, 0), CABIN), ("Engineer", (0.03, 0.04), (0.08, 0.06), {}), ("Workshop", (0.03, 0.04), (0.08, 0.06), {})):
    MATERIAL["Paint_" + s] = emat("Paint_" + s, "MatPBRMulti", **surface(s, "paint", (f"Unimog_Paint_Flecktarn_{'Bed' if s == 'Workshop' else s}_BCR" if s in ("Bed", "Fm1", "Workshop") else "Unimog_Paint_Flecktarn_BCR", "Unimog_Paint_NMO"), *wet, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True, **more))
    MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"Unimog_{s}_BCR", f"Unimog_{s}_Metal_NMO"), *dry, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False, **more))
MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("Unimog_Wreck_BCR"), NMOMap=tex("Unimog_Paint_NMO"))
MATERIAL["Dials"] = emat("Dials", **CABIN, BCRMap=tex("Unimog_Dials_BCR"))
MATERIAL["Dials_Glow"] = emat("Dials_Glow", **CABIN, BCRMap=tex("Unimog_Dials_BCR"), EmissiveMap=tex("Unimog_Dials_EM"), Emissive="1 1 1 0", EmissiveLV=0.5, EmissiveAbsoluteLV=0)
MATERIAL["Radio"] = emat("Radio", **CABIN, BCRMap=tex("Unimog_Radio_BCR"), EmissiveMap=tex("Unimog_Radio_EM"), Emissive="1 1 1 0", EmissiveLV=2, EmissiveAbsoluteLV=0)      # fronts of the sets in the command post: displays, screen and lamps glow
MATERIAL["Net"] = emat("Net", **CABIN, BCRMap=tex("Unimog_Net_BCR"), OpacityMap=tex("Unimog_Net_A"), AlphaTest=0.4)
# ---- plates, signs, emblems: Andx_UnimogMarkingsComponent exchanges them
CLOTHS = {n: emat(n, BCRMap=tex(f"Unimog_{'Canvas_Camo' if n == 'Canvas_Camo' else 'Canvas'}_BCR"), NMOMap=tex("Unimog_Canvas_NMO"), DetailNormalPower=0.4, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f"MatUVTransform {I('weave' + n)} {{\n  TilingU 5\n  TilingV 5\n }}") for n in ("Canvas", "Canvas_Camo", "Canvas_Inside")}      # sheet of 4.85 m, see model/canvas.py
MATERIAL.update(Canvas=CLOTHS["Canvas"], Canvas_Inside=CLOTHS["Canvas_Inside"])
MATERIAL["Number_Plate"] = emat("Number_Plate", BCRMap=tex("Unimog_Plate_BCR"))      # everything but the digits
TAPED = emat("Number_Plate_Taped", BCRMap=tex("Unimog_Plate_Tape_BCR"), NMOMap=tex("Unimog_Plate_Tape_NMO"))
SIGN = {}
for t in sorted((ROOT / A / "Data/Signs").glob("*_A.tif")):      # one mask per character, coloured by the material
    key = t.stem[:-2]
    if key == "Stencils":      # words on crates and walls, one picture for all (model/stencils.py)
        MATERIAL["Stencil"] = emat("Stencils", folder="Data/Signs", Color="0.62 0.62 0.57 1", OpacityMap=tex("Signs/Stencils_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.9)
        continue
    for suffix, colour in (("", "0.31 0.34 0.35"), ("_Dark", "0.006 0.006 0.006")):
        if not suffix or not key.endswith(("Blank", "None")):
            SIGN[key + suffix] = emat(key + suffix, folder="Data/Signs", Color=colour + " 1", OpacityMap=tex("Signs/" + t.stem), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
if len(SIGN) < 60:
    sys.exit("Sign textures missing: run model/make_sign_textures.py first")
SIGN.update({f"Plate_{i}": SIGN[f"Sign_{i}_Dark"] for i in range(10)}, Plate_Blank=SIGN["Sign_Blank"], **{"Emblem_" + n: emat("Emblem_" + n, BCRMap=tex(f"Unimog_Emblem_{n}_BCR")) for n in ("Crystal", "Cross")})
MATERIAL.update({f"Plate_Digit{i + 1}": SIGN["Plate_" + c] for i, c in enumerate("435207")}, Emblem=SIGN["Emblem_Crystal"], Sign_Symbol=SIGN["Symbol_MedicalCentre"], Sign_Echelon=SIGN["Echelon_Company"], Sign_Left1=SIGN["Sign_Blank"], Sign_Left2=SIGN["Sign_2"], **{f"Sign_Right{i}": SIGN["Sign_Blank"] for i in (1, 2, 3)})
RULE = "\t//" + "-" * 96
write("Scripts/Game/Andx_Unimog/Andx_UnimogSignTable.c", f"""// Written by tools/build_addon.py
//! Material of every emblem, character and symbol on the plates and signs
class Andx_UnimogSignTable
{{
	protected static ref map<string, ResourceName> s_mMaterials;

{RULE}
	static ResourceName Get(string key)
	{{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}}

{RULE}
	protected static void Fill()
	{{
		s_mMaterials = new map<string, ResourceName>();
""" + "".join(f"\t\ts_mMaterials.Insert(\"{k}\", {ref(p)});\n" for k, p in SIGN.items()) + "\t}\n}")
MATERIAL["Mirror"] = emat("Mirror", "MatCommon", Color="0.9 0.9 0.9 1", CastShadow=0, ReceiveShadow=0, NoDecals=1, CrossFade=0, AlbedoMap='"$rendertarget"', DisablePrexposure=0, DisableEmptyRTRender=1)      # live picture, see Andx_CoreMirrorsComponent
MIRROR_VIEW = emat("Mirror_View", "HDREffect", TargetBrightness=0.18, SpeedDarkToBright=20, SpeedBrightToDark=20, ToneMapping="Linear", HDR=0, BloomIntensity=0, Vignette=0)      # leaves the picture unexposed, the player's eye exposes it with everything else
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
for n, k, c in (("Lamp", "White", "1 0.95 0.86"), ("Light_Red", "Red", "1 0.05 0.04"), ("Light_Orange", "Amber", "1 0.35 0.04")):      # the shells before them that the game lights up
    MATERIAL["Glow_" + n] = emat("Lamp_" + k, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2, **(dict(Sort="translucent", BlendMode="AlphaBlend", AlphaMul=0.12, CastShadow=0) if k == "White" else {}))      # white: one sees the lamp behind it while it is off
# ---- what only glows, from model/export_lights.py: no lamp to shoot out
for n, c, lv in (("Room_Glow", "1 0.95 0.86", 4), ("Room_Blackout", "0.15 0.3 1", 0.5)):
    MATERIAL[n] = emat("Lamp_" + n, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=lv, EmissiveAbsoluteLV=0, RoughnessScale=0.2, **CABIN)
BEACON = {"Blue": {"Soft": "0.02 0.1 1", "Mid": "0.04 0.16 1", "Core": "0.3 0.5 1", "Dim": "0.002 0.012 0.12", "Haze": "0.004 0.025 0.25"},
          "Orange": {"Soft": "1 0.22 0.01", "Mid": "1 0.32 0.03", "Core": "1 0.62 0.25", "Dim": "0.12 0.026 0.001", "Haze": "0.25 0.055 0.003"}}      # the shells carry the names of the blue ones, orange_() changes them
for n, c in BEACON.items():
    for k, lv in (("Soft", 3.5), ("Mid", 6), ("Core", 9)):
        MATERIAL[f"{n}_{k}"] = emat(f"Lamp_{n}_{k}", folder="Lights/Data", Color=c[k] + " 1", Emissive=c[k] + " 0", EmissiveLV=lv, EmissiveAbsoluteLV=0, RoughnessScale=0.2)
    for k, a in (("Dim", 0.15), ("Haze", 0.2)):      # lit glass, one still sees through it
        MATERIAL[f"{n}_{k}"] = emat(f"Lamp_{n}_{k}", folder="Lights/Data", Color=c["Soft"] + " 1", Emissive=c[k] + " 0", EmissiveLV=2, EmissiveAbsoluteLV=0, ZWrite=0, Sort="translucent", CastShadow=0, AlphaMul=a, BlendMode="AlphaBlend", RoughnessScale=0.2)
MATERIAL["Glow_Cross"] = emat("Glow_Cross", folder="Lights/Data", Color="0.42 0.32 0.17 1", Emissive="1 0.85 0.6 0", EmissiveLV=-1.5, EmissiveAbsoluteLV=0, RoughnessScale=0.7)      # convoy cross
MATERIAL["Beacon_Mirror"] = emat("Beacon_Mirror", folder="Lights/Data", Color="0.85 0.85 0.87 1", MetalnessScale=1, RoughnessScale=0.15)
MATERIAL["Beacon_Back"] = emat("Beacon_Back", folder="Lights/Data", Color="0.05 0.05 0.055 1", RoughnessScale=0.6)
MATERIAL["Beacon_Bulb"] = emat("Beacon_Bulb", folder="Lights/Data", Color="0.8 0.82 0.85 1", RoughnessScale=0.1)
for n, c in (("Blue", "0.01 0.06 0.75"), ("Orange", "0.85 0.17 0.005")):
    MATERIAL["Glass_" + n] = emat("Glass_" + n, "MatPBRBasicGlass", Color=c + " 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.55, BlendMode="AlphaBlend", RoughnessScale=0.1, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
GLOWS = json.loads((ROOT.parent / "model/export/manifest_lights.json").read_text())
MAN.update(json.loads((ROOT.parent / "model/export/manifest_flag.json").read_text()))
for n, c in (("Window_Cover", {}), ("Window_Cover_Inside", dict(Color="0.6 0.6 0.6 1", DielectricReflectance=0.01, **CABIN))):      # sheet of 2.5 m, see model/window_covers.py. The inside lies on the panes and is lit by the cab
    MATERIAL[n] = emat(n, **c, BCRMap=tex("Unimog_Window_Cover_BCR"), NMOMap=tex("Unimog_Window_Cover_NMO"), DetailNormalPower=0.3, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f'MatUVTransform {I("weave" + n)} {{\n  TilingU 3\n  TilingV 3\n }}')
MATERIAL["Flag_Pole"] = emat("Flag_Pole", Color="0.035 0.045 0.03 1", RoughnessScale=0.7, MetalnessScale=0)
MAN.update({n: m for n, m in GLOWS.items() if n.startswith("Unimog_")})
LIGHTS = {n[len("Unimog_Light_"):]: model(n, "Lights") for n in MAN if "_Light_" in n}
XOB = {n: model(n) for n in MAN if n.startswith("Unimog_") and "_Light_" not in n and "_Mirror_" not in n and "_Glow_" not in n}

SUSPENSION, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
MOVES = {"Door_L": ("v_door_l01", "Rotation", 1, 75, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -75, 0.7),
         # medical box: both leaves swing right round to the side walls, the steps fold out
         "KrKw_Door_L": ("v_krkw_door_l", "Rotation", 1, 266, 1.8), "KrKw_Door_R": ("v_krkw_door_r", "Rotation", 1, -266, 1.8), "KrKw_Door_Side": ("v_krkw_door_side", "Rotation", 1, -100, 1.0), "KrKw_Step_Rear": ("v_krkw_step_rear", "Rotation", 0, -107, 1.2), "KrKw_Step_Side": ("v_krkw_step_side", "Rotation", 2, 180, 1.0),
         # needles: signals of the game, degrees per unit: km/h, revolutions, litres. The water warms up after the start
         "Needle_Speed": ("v_needle_speed", "Rotation", 1, round(260 / 120, 4), 0), "Needle_Rpm": ("v_needle_rpm", "Rotation", 1, round(260 / 3000, 5), 0), "Needle_Tank": ("v_needle_tank", "Rotation", 1, 0.75, 0), "Needle_Temp": ("v_needle_temp", "Rotation", 1, -65, 60)}      # moved by signals: bone, kind, axis (0 right, 1 up, 2 forward; about forward plus tilts the top to the right), range, seconds
MOVES.update({f"KrKw_Carrier_{s}": (f"v_krkw_carrier_{s.lower()}", "Rotation", 2, a, 1.2) for s, a in (("L", -70), ("R", 70))})      # upper carriers
MOVES.update({"Flatbed_Board_L": ("v_flatbed_board_l", "Rotation", 2, -162, 1.4), "Flatbed_Board_R": ("v_flatbed_board_r", "Rotation", 2, 162, 1.4), "Flatbed_Gate": ("v_flatbed_gate", "Rotation", 0, 140, 1.2)})      # side boards hang down, the gate comes to rest on the coupling
SIGNAL = {"Needle_Speed": "speed", "Needle_Rpm": "engineRPM", "Needle_Tank": "fuel1", "Needle_Temp": "engineOn"}
PROCS = [proc(s + "01", SUSPENSION, [f"v_wheel_{s}01", f"v_suspension_{s}01", f"v_rotator_{s}01"]) for s in "lr"] + [proc(s + "02", ROLL, [f"v_wheel_{s}02"]) for s in "lr"] + [proc(n, ref(animation(n, *v, XOB["Unimog_Truck"], game=SIGNAL.get(n))), [v[0]]) for n, v in MOVES.items()] + [proc("steering", '"{84561BB9FB6B180F}anims/proc/steering_wheel_placeholder.pap"', ["v_steering_wheel"])]      # the last turns the wheel six times as far as the tyres
WHEEL = prefab("Unimog_wheel", "VehParts", f'''GenericEntity : "{{8DB4EEC64B2C8A08}}Prefabs/Vehicles/Core/VehicleWheel_base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Wheel"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_WheelHitZone Wheel : "{{47C1960CC52E85C0}}Prefabs/Vehicles/Core/Configs/HitZones/Wheel_Offroad.conf" {{
     HZDefault 1
     m_pDestructionHandler SCR_DestructionBaseHandler {I("wheel_destruction")} {{
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
 }}
}}''')
SIDES = {"l01": (0, "driver_getin", -1), "r01": (1, "passenger_getin", 1)}


def door(bone):
    index, getin, side = SIDES[bone]
    return f'''CompartmentDoorInfo {I("door" + bone)} {{
 AnimDoorIndex {index}
 ContextName "door_{bone}"
{indent(door_actions(bone, [f"door_{bone}", f"door_{bone}_int"]), 1)}
 EntryPositionInfo PointInfo {I("entry" + bone)} {{
  PivotID "{getin}"
 }}
 ExitPositionInfo PointInfo {I("exit" + bone)} {{
  PivotID "{getin}"
 }}
 ExitTeleportPositionInfo PointInfo {I("exittele" + bone)} {{
  PivotID "{getin}"
 }}
 AccessibilitySettings CompartmentAccessibilityContext {I("access" + bone)} {{
  BBHalfExtents 0.4 0.5 0.005
  TraceOffset {-0.3 * side:g} 1 1
 }}
}}'''


def wheel(side, i):
    n = f"{side}0{i}"
    return f'''SCR_WheelSlotInfo Wheel_{n} {{
 PivotID "v_wheel_{n.lower()}"{nl + " Angles 0 180 0" if side == "L" else ""}
 MergePhysics 1
 Prefab {ref(WHEEL)}
 DisablePhysicsInteraction 1
 RegisterDamage 1
 m_iWheelIndex {2 * (i - 1) + (side == "R")}
}}'''


def axle(i):
    n, front = i + 1, not i
    steering = f'''Steering Steering {I("steering0")} : "{{68D2AC912EAFE640}}{CORE}Configs/Steering/Steering_Hydraulic_Truck.conf" {{
  SteeringRatio 32
 }}''' if front else f'''Steering Steering {I("steering1")} : "{{2D65BD5AB26950B0}}{CORE}Configs/Steering/Steering_NonSteeringAxle.conf" {{
 }}'''
    kingpin = f'''
 KingpinAxes {{
  AxisPosition {I("kingpin")} {{
   PivotID "v_rotator_l01"
  }}
 }}''' if front else ""
    return f'''Axle "{{{("4D8B26DF957A8E1C", "4D8B26DF8CF2F3D8")[i]}}}" {{
 TorqueShare 0.5
 HasHandbrake {int(not front)}
 Differential Differential Diff_0{n} {{
  Parent "Diff_Centre"
  Type LSD
  Ratio 6.5
  Strength 0.6
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 {steering}
 Suspension Suspension {I(f"susp{i}")} {{
  MaxSteeringAngle {37 if front else 0}
  SpringRate {SPRING}
  CompressionDamper {DAMPER[0]}
  RelaxationDamper {DAMPER[1]}
  MaxTravelUp 0.18
  MaxTravelDown 0.12
 }}
 Wheel Wheel {I(f"whl{i}")} {{
  Parent "Diff_0{n}"
  Radius {RADIUS}
  Mass 130
  BrakeTorque 8000
 }}
 Tyre Tyre {I(f"tyre{i}")} : "{{753E4702500A4043}}{CORE}Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
  RollingResistance 1.2
  RollingDrag 0.7
 }}
 Swaybar Swaybar {I(f"swaybar{i}")} {{
  Stiffness 8000
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}{kingpin}
}}'''


HIT = nl.join(f'''{k} : "{g}{CORE}Configs/HitZones/{c}.conf" {{
 ColliderNames {{
  "UCX_FG_{b}"
 }}
}}''' for k, g, c, b in (("SCR_EngineHitZone Engine_01", "{ECA22E4426890E42}", "Engine_Truck", "Engine"), ("SCR_GearboxHitZone Gearbox_01", "{CFC88D5376F56AF7}", "Gearbox_Truck", "Gearbox"),
                          ("SCR_FuelHitZone FuelTank_01", "{D19325BDFDD31404}", "FuelTank_Truck", "FuelTank"), ("SCR_BatteryHitZone Battery_01", "{53C3DC00CBDABF76}", "Battery_Truck", "Battery")))
CONTEXTS = [context("door_l01", "v_door_l01", "-0.1 0 -0.6", 0.7, "0 -90 0"), context("door_r01", "v_door_r01", "0.1 0 -0.6", 0.7, "0 90 0"), context("door_l01_int", "v_door_l01", "0.1 0.1 -0.5", 0.35, "0 90 0"), context("door_r01_int", "v_door_r01", "-0.1 0.1 -0.5", 0.35, "0 -90 0"), context("light_switch", "driver_idle", "0 0.35 0.65", 0.15), context("light_hazard", "driver_idle", "0.2 0.35 0.65", 0.15),
            *(context(p, p, "0 0.15 0.1", 0.3) for p in ("driver_idle", "passenger_r_idle"))]

# at both number plates, from outside; places from model/markings.py
CONTEXTS += [context("plate_front", "v_root", "0.5 1.57 2.35", 0.35), context("plate_rear", "v_root", "-0.68 0.84 -2.87", 0.35, "0 180 0")]
TAPE = [f'''Andx_CorePlateTapeAction {I("acttape" + str(on))} {{
 ParentContextList {{
  "plate_front" "plate_rear"
 }}
 Duration 5
 m_bTape {on}
}}''' for on in (1, 0)]

# ---------------------------------------------------------------- lights
GLOW = re.compile(r"Convoy|Dials|Warn_")      # these only glow: no lamp to shoot out or repair
SURFACE = {n: prefab("Unimog_ES_" + n, "Lights", f'''GameEntity : "{{A50B7F75B249F351}}{CORE}Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(x)}
  }}
 }}
}}''') for n, x in LIGHTS.items() if not GLOW.match(n)}
SURFACE.update({n: prefab("Unimog_ES_" + n, "Lights", f'''GenericEntity {{
 ID "@ID@"
 components {{
  ParametricMaterialInstanceComponent {I(n + "glow")} {{
   EmissiveMultiplier 0
   UseUserParamAlpha 0
   ApplyPropertiesWhenMeshChanged 1
  }}
  MeshObject {I(n + "mesh")} {{
   Object {ref(x)}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
  }}
 }}
}}''') for n, x in LIGHTS.items() if GLOW.match(n)})
HEAD, HIGH, TAIL, STOP = (f"{{{g}}}{CORE}Lights/Light_{n}.conf" for g, n in (("89853FD0B72E39A1", "Head"), ("FCCBB28A48232EE4", "HiBeam"), ("88DADCB91DCE5E4A", "Rear"), ("3F796555FD10152A", "Brake")))
HAZARD = {"L": f"{{2F2322478D3C2660}}{CORE}Lights/Light_HazardLeft.conf", "R": f"{{40762EC709F75183}}{CORE}Lights/Light_HazardRight.conf"}


def light(key, conf, lamp, angles, sound=False):
    x, y, z = MAN["Unimog_Light_" + lamp]["centre"]
    clicks = '\n m_sLightOnEventName "SOUND_TURNSIGNAL_ON"\n m_sLightOffEventName "SOUND_TURNSIGNAL_OFF"' if sound else ""
    return f'''SCR_LightSlot {I("light" + key)} : "{conf}" {{
 LightPositionInfo EntitySlotInfo {I("lightpos" + key)} {{
  Offset {x} {z} {y}
  Angles {angles}
 }}
 ParentSurface "Light_{lamp}"{clicks}
}}'''


LIGHT_SLOTS = [q for s, yaw in (("L", -3), ("R", 3)) for q in (light("low" + s, HEAD, "Head_" + s, f"-22 {yaw} 0"), light("high" + s, HIGH, "Head_" + s, f"-10 {yaw / 2} 0"), light("rear" + s, TAIL, "Rear_" + s, "0 180 0"), light("brake" + s, STOP, "Brake_" + s, "0 180 0"),
                                                               light("indF" + s, HAZARD[s], "Indicator_F" + s, "0 0 0", s == "L"), light("indR" + s, HAZARD[s], "Indicator_R" + s, "0 180 0"))]
KIND = {"Head": (514, 120), "Rear": (18, 20), "Brake": (64, 30), "Indicator": (256, 15)}      # light types: 2 low, 16 rear, 64 brake, 256 hazard and indicator, 512 high; brightness
SURFACES = [f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(x)}\n RegisterDamage 1\n LightType {KIND[n.split('_')[0]][0]}" + (f"\n LightSide {int(n[-1] == 'R')}" if n[0] == "I" else "") + f"\n EmissiveOnMultiplier {KIND[n.split('_')[0]][1]}\n}}" for n, x in SURFACE.items() if not GLOW.match(n)]
x, y, z = MAN["Unimog_Light_Convoy"]["centre"]      # a light type only counts as switched on if a light has it. This one reaches 10 cm
LIGHT_SLOTS.append(f'''SCR_LightSlot {I("lightconvoy")} : "{{50D459CD2CEC9DAD}}{CORE}Lights/Light_Dashboard.conf" {{
 LightType SearchLight
 LightPositionInfo EntitySlotInfo {I("lightposconvoy")} {{
  Offset {x} {z} {round(y - 0.06, 3)}
 }}
 LightPrefab "{{47E7444C0693878E}}{CORE}Lights/VehicleLight_Dashboard_small.et"
 LightRadiusOverride 0.1
 ParentSurface "Light_Convoy"
}}''')
x, y, z = MAN["Unimog_Light_Dials"]["centre"]      # a weak light before the instruments, for needles and rim of the wheel
DASH = {"Dashboard": '"{47E7444C0693878E}Prefabs/Vehicles/Core/Lights/VehicleLight_Dashboard_small.et"', "SearchLight": ref(prefab("Unimog_dash_blackout", "Lights", '''LightEntity : "{47E7444C0693878E}Prefabs/Vehicles/Core/Lights/VehicleLight_Dashboard_small.et" {
 ID "514ED7499ABC27FE"
 LV -2
}'''))}
LIGHT_SLOTS += [f'''SCR_LightSlot {I("lightdash" + kind)} : "{{50D459CD2CEC9DAD}}{CORE}Lights/Light_Dashboard.conf" {{
 LightType {kind}
 LightPositionInfo EntitySlotInfo {I("lightposdash" + kind)} {{
  Offset {x} {round(z + 0.10, 3)} {round(y - 0.13, 3)}
 }}
 LightPrefab {DASH[kind]}
 LightRadiusOverride 0.35{nl + " IsPresenceLight 1" if kind == "Dashboard" else ""}
}}''' for kind in DASH]
SURFACES += [f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[n])}\n LightType {kind}\n EmissiveOnMultiplier 1\n}}" for n, kind in (("Convoy", 1024), ("Dials", 1026), ("Warn_High", 512), ("Warn_Blink", 256))]      # 1024 search light = blackout; the dials are lit with it and with the normal lights
LIGHT_ACTIONS = [      # own classes: the game offers them to the whole crew
    game_action("Andx_CoreLightsAction", "lights", f'"{{543FB4FCD60B1B36}}{CORE}Lights/UA_Lights.conf"', ["light_switch"]), game_action("Andx_CoreHighBeamAction", "highbeam", f'"{{0B4038621E89171C}}{CORE}Lights/UA_HiBeam.conf"', ["light_switch"]),
    game_action("Andx_CoreHazardAction", "hazard", f'"{{89078886B54A5AED}}{CORE}Lights/UA_Hazard.conf"', ["light_hazard"], "\n m_eLightType Hazard"),
    game_action("SCR_LightsTurnLeftUserAction", "turnleft", f'"{{C451F5D275621FB9}}{CORE}Lights/UA_TurnLeft.conf"'), game_action("SCR_LightsTurnRightUserAction", "turnright", f'"{{875343A307E854B4}}{CORE}Lights/UA_TurnRight.conf"')]

# engine and horn of the M923A1, the game's truck with an inline six diesel like the OM 352
SOUNDS = nl.join(f'''VehicleWheelSound {n} {{
 Filename "{g}Sounds/Vehicles/_SharedData/Wheels/Vehicles_Truck_Wheel_{f}.acp"
 SoundPoint PointInfo {I("wheelsound" + n)} {{
  PivotID "v_wheel_{b}"
 }}
}}''' for n, b, g, f in (("L_01", "l01", "{58B4EAD8230C865B}", "l_1"), ("R_01", "r01", "{18D4C82EFFAAFD6D}", "r_1"), ("L_02", "l02", "{C1AA53413EEBB7CB}", "l_2"), ("R_02", "r02", "{81CA71B7E24DCCFD}", "r_2")))
# A vehicle has one set of crew animations. Ours joins two of the game's: see tools/crew_anims.py
CREW_ANIMS = f"{A}/Anims/Unimog_crew.asi"
write(CREW_ANIMS, 'AnimSetInstanceSource {\n Template "{E46CFFA94C03F475}Assets/Vehicles/Wheeled/M998/workspaces/M997.ast"\n Lines {\n' + "".join(f'  AnimSetInstanceSource_Line "{k}" {{\n   Resource "{v}"\n  }}\n' for k, v in sorted({**M997, **URAL}.items())) + " }\n}")
meta(CREW_ANIMS, "AnimSetInstanceResourceClass")
MIRRORS = {"L": ("184 -8 0", 40, 640, 3, 30, 600), "R": ("176 -8 0", 40, 640, 3, 30, 600)}      # direction, field of view, height in pixels, distance, pictures per second, range


def mirror(n):
    m = MAN["Unimog_Mirror_" + n]; aim, fov, high, near, fps, view = MIRRORS[n]; xyz = lambda v: f"{v[0]:g} {v[2]:g} {v[1]:g}"
    pane = prefab("Unimog_mirror_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("mirrormesh")} {{
   Object {ref(model("Unimog_Mirror_" + n, "Mirrors"))}
  }}
  Hierarchy {I("mirrorhierarchy")} {{
  }}
 }}
}}''')
    return f'''Andx_CoreMirror {I("mirror" + n)} {{
 m_sPane {ref(pane)}
 m_sBone "v_door_{n.lower()}01"
 m_vPosition {xyz(m["centre"])}
 m_vFace {xyz(m["face"])}
 m_vAim {aim}
 m_fFov {fov}
 m_vPixels {round(high * m["size"][0] / m["size"][1])} {high} 0
 m_fDistance {near}
 m_iFps {fps}
 m_fView {view}
}}'''


# ---------------------------------------------------------------- convoy flag: pole of our own (model/flag_pole.py), cloth of the game with its wind. The sound of a flagpole is left out
FLAG = MAN["Unimog_Flag_Pole"]; FLAG_AT = FLAG["place"]; FLAG_SIZE = 0.28      # 0.56 x 0.28 m, estimate; the cloth of the game is 2 m long
POLE = prefab("Unimog_Flag_Pole", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("polemesh")} {{
   Object {ref(XOB["Unimog_Flag_Pole"])}
  }}
  Hierarchy {I("polehierarchy")} {{
  }}
 }}
}}''')
FLAG_CLOTH = {c: prefab(f"Unimog_Flag_{c}", "VehParts", f'''GenericEntity : "{{{g}}}Prefabs/Props/Fabric/Flags/Flag_1_2_{c}_01.et" {{
 ID "@ID@"
 components {{
  StaticSoundComponent "{{56FAB4D3F4B7889A}}" {{
   Enabled 0
  }}
 }}
}}''') for c, g in (("Blue", "9A8AE4E1D90840AC"), ("Green", "0CA57DAC081DF11A"))}
CONTEXTS.append(context("flag", "v_root", f"{FLAG_AT[0]} 1.3 {FLAG_AT[1]}", 0.4))
FLAG_ACTIONS = [f'''Andx_CoreFlagAction {I(f"actflag{i}")} {{
 ParentContextList {{
  "flag"
 }}
 Duration 2
 m_eFlag {f}
}}''' for i, f in enumerate(("Blue", "Green", "None"))]
# ---------------------------------------------------------------- covers on windows and headlamps of a parked truck (model/window_covers.py). They exist only while they are fitted
COVERS = {c: prefab(f"Unimog_Window_Cover_{c}", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("covermesh")} {{
   Object {ref(XOB["Unimog_Window_Cover_" + c])}
  }}
  Hierarchy {I("coverhierarchy")} {{
  }}
 }}
}}''') for c in ("Front", "L", "R")}
COVER_ACTIONS = [f'''Andx_CoreWindowCoversAction {I(f"actcovers{fit}")} {{
 ParentContextList {{
  "covers_l" "covers_r"{'' if fit else ' "covers_cab"'}
 }}
 Duration {6 if fit else 4}
 m_bFit {fit}
}}''' for fit in (1, 0)]
CONTEXTS += [context("covers_l", "v_root", "-0.8 2.0 1.75", 0.35), context("covers_r", "v_root", "0.8 2.0 1.75", 0.35), context("covers_cab", "v_root", "0 2.2 1.6", 0.35)]
CODRIVER = f'''CargoCompartmentSlot Passenger_r01 : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
{indent(seat_actions(CARGO_IDS, "door_r01", "door_r01_int", "passenger_r_idle"), 1)}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "passenger_r_idle"
 }}
 SeatType 1
 DoorInfoList {{
  1
 }}
 BaseCoverage 0.3
 m_DefaultOccupantData SCR_DefaultOccupantData {I("occupantr01")} {{
  m_sDefaultOccupantPrefab {CREW}
 }}
}}'''      # every truck but the ones with MG3, whose gunner stands in his place
BASE = prefab("Unimog_Base", "", f'''Vehicle : "{{E03D5609EEA6E03D}}{CORE}Wheeled_Truck_Base.et" {{
 ID "@ID@"
 components {{
  Andx_UnimogMarkingsComponent {I("markings")} {{
   m_sPlateNumber "435207"
   m_sTape {ref(TAPED)}
   m_sLeft "2"
  }}
  SCR_VehicleSoundComponent "{{55C2E66AD4EF2CA6}}" {{
   Filenames + {{
    "{{CB0DC397D53BD681}}Sounds/Vehicles/Wheeled/M923A1/Vehicles_M923A1_Engine.acp" "{{5767E5671BFDBF00}}Sounds/Vehicles/_SharedData/Crashes/Truck/Vehicles_Crashes_Truck.acp" "{{C5C2F46ECAB7B1DB}}Sounds/Vehicles/Wheeled/M923A1/Vehicles_M923A1_Horn.acp"
   }}
   SoundPoints {{
    SoundPointInfo Engine {{
     Offset 0 1.2 1.7
    }}
    SoundPointInfo Horn {{
     Offset 0.7 1.1 2.5
    }}
    SoundPointInfo FuelTank {{
     Offset 0.9 0.9 -0.2
    }}
   }}
   Wheels {{
{indent(SOUNDS, 4)}
   }}
  }}
  BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
   LightSlots {{
{indent(nl.join(LIGHT_SLOTS), 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(nl.join(SURFACES), 4)}
   }}
   LightAction {{
{indent(nl.join(LIGHT_ACTIONS), 4)}
   }}
  }}
  Andx_CoreFlagComponent {I("flag")} {{
   m_sPole {ref(POLE)}
   m_sBlue {ref(FLAG_CLOTH["Blue"])}
   m_sGreen {ref(FLAG_CLOTH["Green"])}
   m_vPole {FLAG_AT[0]} 0 {FLAG_AT[1]}
   m_vCloth {FLAG_AT[0]} {FLAG["top"] - 0.14:.3f} {FLAG_AT[1]}
   m_fScale {FLAG_SIZE}
  }}
  Andx_CoreWindowCoversComponent {I("covers")} {{
   m_sFront {ref(COVERS["Front"])}
   m_sLeft {ref(COVERS["L"])}
   m_sRight {ref(COVERS["R"])}
  }}
  Andx_CoreHitchComponent {I("hitch")} {{
   m_vPosition {" ".join(f"{v:g}" for v in HITCH)}
   m_fMaxMass {MAX_TRAILER}
  }}
  Andx_CoreWarningLampsComponent {I("warninglamps")} {{
   m_iBrightness 1
  }}
  Andx_CoreSignalsComponent {I("signalvalues")} {{
  }}
  Andx_CoreMirrorsComponent {I("mirrors")} {{
   m_sExposure {ref(MIRROR_VIEW)}
   m_aMirrors {{
{indent(nl.join(mirror(n) for n in MIRRORS), 4)}
   }}
  }}
  Andx_CoreDoorComponent {I("doors")} {{
   m_aSignals {{
    "Unimog_Door_L" "Unimog_Door_R"
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph "{{F69E99A97BC62086}}Assets/Vehicles/Wheeled/M998/workspaces/M997.agr"
    AnimInstance {ref(CREW_ANIMS)}
   }}
  }}
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {ref(XOB["Unimog_Truck"])}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {MASS}
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
{indent(door("l01"), 4)}
{indent(door("r01"), 4)}
   }}
   CompartmentSlots {{
    PilotCompartmentSlot PilotCompartment {{
{indent(seat_actions(PILOT_IDS, "door_l01", "door_l01_int", "driver_idle"), 5)}
     PassengerPositionInfo EntitySlotInfo "{{A1CB25848A3D93A8}}" {{
      PivotID "driver_idle"
     }}
     DoorInfoList {{
      0
     }}
     BaseCoverage 0.3
     m_DefaultOccupantData SCR_DefaultOccupantData {I("occupantpilot")} {{
      m_sDefaultOccupantPrefab {CREW}
     }}
    }}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "LKW 2t mil"
    Icon "{{9EBE212C91B36BBE}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck.edds"
    m_sFaction "{FACTION}"
    m_aAuthoredLabels + {{
     VEHICLE_TRUCK CONTENT_MODDED
    }}
    m_aAutoLabels {{
     FACTION_BWAR SIZE_M
    }}
   }}
  }}
  SCR_VehicleFactionAffiliationComponent "{{5882CBD9AC741CEC}}" {{
   "faction affiliation" "{FACTION}"
  }}
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     FuelType Diesel
     MaxFuel 160
     m_fInitialFuelTankState 120
     FuelCapPosition EntitySlotInfo Fuel {{
      PivotID "v_fuel_cap"
     }}
    }}
   }}
  }}
  SCR_WheeledDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     m_pDestructionHandler SCR_DestructionBaseHandler {I("hulldestruction")} {{
      m_sWreckModel {ref(XOB["Unimog_Wreck"])}
      m_iWreckDelay 1
     }}
     m_vParticleOffset 0 1.2 1.7
    }}
{indent(HIT, 4)}
   }}
   m_vFrontalImpact 0 1.0 {SIZE["nose"] + 0.02:.2f}
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Engine Engine Engine {{
     Inertia 0.9
     MaxPower 96
     MaxTorque 363
     RpmMaxPower 2800
     RpmMaxTorque 1700
     Steepness 20
     RpmRedline 3000
     RpmMax 3200
     Output "Clutch"
    }}
    Clutch Clutch Clutch {{
     MaxClutchTorque 900
     Output "Gearbox"
    }}
    Gearbox Gearbox Gearbox {{
     Forward {{
      9.3 6.4 4.4 3.05 2.1 1.45 1
     }}
     Reverse 8.5
     Output "Diff_Centre"
    }}
    Differentials {{
     Differential Diff_Centre {{
      Parent "Gearbox"
      Type LSD
      Ratio 1
      Strength 0.8
      Output0 "Diff_01"
      Output1 "Diff_02"
     }}
    }}
    Axles {{
{indent(nl.join(axle(i) for i in range(2)), 5)}
    }}
    TyreModel Pacejka2002 {I("pacejka")} : "{{3A2522678B881097}}{CORE}Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad {MASS * 9.81 / 4:.0f}
     NominalRadius {RADIUS}
    }}
   }}
  }}
  BaseVehicleNodeComponent "{{20FB66C5B2237133}}" {{
   components {{
    SCR_CarControllerComponent "{{20FB66C5BC92275B}}" {{
     ThrottleCurve {{
      1800 1 2700 0.7 2950 0
     }}
     ClutchUncoupleTime 0.3
     ClutchCoupleTime 0.3
     UpShiftRpm 2450
     DownShiftRpm 1350
    }}
   }}
  }}
  CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
   Parameters {{
{indent(nl.join(PROCS), 4)}
   }}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join(wheel(s, i) for i in (1, 2) for s in "LR"), 4)}
{indent(nl.join(f"""EntitySlotInfo Warn_{n} [[
 PivotID "v_root"
 Prefab {ref(SURFACE["Warn_" + n])}
]]""".replace("[[", "{").replace("]]", "}") for n in ("Stop", "Handbrake", "Battery")), 4)}
    RegisteringComponentSlotInfo Body {{
     PivotID "v_root"
     MergePhysics 1
     Prefab ""
     RegisterDamage 1
    }}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(CONTEXTS), 4)}
   }}
   additionalActions {{
{indent(nl.join(TAPE + FLAG_ACTIONS + COVER_ACTIONS), 4)}
    Andx_CoreBlackoutAction {I("actblackout")} {{
     ParentContextList {{
      "light_switch"
     }}
    }}
   }}
  }}
 }}
}}''')
