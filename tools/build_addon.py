"""Write materials, import settings and prefabs of the Unimog.

Usage: python tools/build_addon.py      after model/export_unimog.py and model/bake_surface.py, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
"""
import re
import json
import sys

from enf import A, animation, CARGO_IDS, CORE, I, MAN, MATERIAL, PILOT_IDS, context, door_actions, emat, game_action, guid, indent, meta, model, nl, prefab, proc, ref, ROOT, seat_actions, write
from crew_anims import M997, URAL

FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod
CREW = '"{F75723B07DC7667B}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"'
SIZE = MAN["size"]
RADIUS = SIZE["radius"]
MASS = 6130 + 370      # KrKw 6.13 t with driver's kit, fuel and crew
SUPPLY_MAX = 100      # as the game's M997, starts empty like that
SPRING, DAMPER = 118, (5200, 7600)      # kN/m per wheel: load without the wheel / MaxTravelDown, as on the KAT1; dampers estimated the same way

PREVIEWS = "UI/Textures/EditorPreviews/Unimog"
PREVIEW_KRKW = f"{PREVIEWS}/Unimog_KrKw.edds"      # one per vehicle, taken by model/game_pictures.py, 4:3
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


# every part has its own place on one of seven sheets, the second UV set (model/bake_surface.py): sheet, dirt and mud, dirt and mud on plain colours, more
for s, wet, dry, more in (("Truck", (0.05, 0.12), (0.2, 0.25), {}), ("KrKw", (0.05, 0.12), (0.2, 0.25), {}), ("Cab", (0.04, 0.02), (0.06, 0.03), CABIN), ("Room", (0.02, 0), (0.02, 0), CABIN), ("Bed", (0.05, 0.12), (0.2, 0.25), {}), ("Seats", (0.03, 0.06), (0.06, 0.06), {}), ("Gun", (0.04, 0.04), (0.05, 0.05), {})):
    MATERIAL["Paint_" + s] = emat("Paint_" + s, "MatPBRMulti", **surface(s, "paint", ("Unimog_Paint_Flecktarn_Bed_BCR" if s == "Bed" else "Unimog_Paint_Flecktarn_BCR", "Unimog_Paint_NMO"), *wet, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True, **more))
    MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"Unimog_{s}_BCR", f"Unimog_{s}_Metal_NMO"), *dry, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False, **more))
MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("Unimog_Wreck_BCR"), NMOMap=tex("Unimog_Paint_NMO"))
MATERIAL["Dials"] = emat("Dials", **CABIN, BCRMap=tex("Unimog_Dials_BCR"))
MATERIAL["Dials_Glow"] = emat("Dials_Glow", **CABIN, BCRMap=tex("Unimog_Dials_BCR"), EmissiveMap=tex("Unimog_Dials_EM"), Emissive="1 1 1 0", EmissiveLV=0.5, EmissiveAbsoluteLV=0)
MATERIAL["Net"] = emat("Net", **CABIN, BCRMap=tex("Unimog_Net_BCR"), OpacityMap=tex("Unimog_Net_A"), AlphaTest=0.4)
# ---- plates, signs, emblems: Andx_UnimogMarkingsComponent exchanges them
CLOTHS = {n: emat(n, BCRMap=tex(f"Unimog_{'Canvas_Camo' if n == 'Canvas_Camo' else 'Canvas'}_BCR"), NMOMap=tex("Unimog_Canvas_NMO"), DetailNormalPower=0.4, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f"MatUVTransform {I('weave' + n)} {{\n  TilingU 5\n  TilingV 5\n }}") for n in ("Canvas", "Canvas_Camo", "Canvas_Inside")}      # sheet of 4.85 m, see model/canvas.py
MATERIAL.update(Canvas=CLOTHS["Canvas"], Canvas_Inside=CLOTHS["Canvas_Inside"])
MATERIAL["Number_Plate"] = emat("Number_Plate", BCRMap=tex("Unimog_Plate_BCR"))      # everything but the digits
TAPED = emat("Number_Plate_Taped", BCRMap=tex("Unimog_Plate_Tape_BCR"), NMOMap=tex("Unimog_Plate_Tape_NMO"))
SIGN = {}
for t in sorted((ROOT / A / "Data/Signs").glob("*_A.tif")):      # one mask per character, coloured by the material
    key = t.stem[:-2]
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
MATERIAL["Mirror"] = emat("Mirror", "MatCommon", Color="0.9 0.9 0.9 1", CastShadow=0, ReceiveShadow=0, NoDecals=1, CrossFade=0, AlbedoMap='"$rendertarget"', DisablePrexposure=0, DisableEmptyRTRender=1)      # live picture, see Andx_UnimogMirrorsComponent
MIRROR_VIEW = emat("Mirror_View", "HDREffect", TargetBrightness=0.18, SpeedDarkToBright=20, SpeedBrightToDark=20, ToneMapping="Linear", HDR=0, BloomIntensity=0, Vignette=0)      # leaves the picture unexposed, the player's eye exposes it with everything else
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
for n, k, c in (("Lamp", "White", "1 0.95 0.86"), ("Light_Red", "Red", "1 0.05 0.04"), ("Light_Orange", "Amber", "1 0.35 0.04")):      # the shells before them that the game lights up
    MATERIAL["Glow_" + n] = emat("Lamp_" + k, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2)
# ---- what only glows, from model/export_lights.py: no lamp to shoot out
for n, c, lv in (("Blue_Soft", "0.02 0.1 1", 3.5), ("Blue_Mid", "0.04 0.16 1", 6), ("Blue_Core", "0.3 0.5 1", 9), ("Room_Glow", "1 0.95 0.86", 4), ("Room_Blackout", "0.15 0.3 1", 0.5)):
    MATERIAL[n] = emat("Lamp_" + n, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=lv, EmissiveAbsoluteLV=0, RoughnessScale=0.2, **(CABIN if "Room" in n else {}))
for n, glow_, a in (("Blue_Dim", "0.002 0.012 0.12", 0.15), ("Blue_Haze", "0.004 0.025 0.25", 0.2)):      # lit glass, one still sees through it
    MATERIAL[n] = emat("Lamp_" + n, folder="Lights/Data", Color="0.02 0.1 1 1", Emissive=glow_ + " 0", EmissiveLV=2, EmissiveAbsoluteLV=0, ZWrite=0, Sort="translucent", CastShadow=0, AlphaMul=a, BlendMode="AlphaBlend", RoughnessScale=0.2)
MATERIAL["Glow_Cross"] = emat("Glow_Cross", folder="Lights/Data", Color="0.42 0.32 0.17 1", Emissive="1 0.85 0.6 0", EmissiveLV=-1.5, EmissiveAbsoluteLV=0, RoughnessScale=0.7)      # convoy cross
MATERIAL["Beacon_Mirror"] = emat("Beacon_Mirror", folder="Lights/Data", Color="0.85 0.85 0.87 1", MetalnessScale=1, RoughnessScale=0.15)
MATERIAL["Beacon_Back"] = emat("Beacon_Back", folder="Lights/Data", Color="0.05 0.05 0.055 1", RoughnessScale=0.6)
MATERIAL["Beacon_Bulb"] = emat("Beacon_Bulb", folder="Lights/Data", Color="0.8 0.82 0.85 1", RoughnessScale=0.1)
MATERIAL["Glass_Blue"] = emat("Glass_Blue", "MatPBRBasicGlass", Color="0.01 0.06 0.75 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.55, BlendMode="AlphaBlend", RoughnessScale=0.1, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
GLOWS = json.loads((ROOT.parent / "model/export/manifest_lights.json").read_text())
MAN.update(json.loads((ROOT.parent / "model/export/manifest_flag.json").read_text()))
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
TAPE = [f'''Andx_UnimogPlateTapeAction {I("acttape" + str(on))} {{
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
    game_action("Andx_UnimogLightsAction", "lights", f'"{{543FB4FCD60B1B36}}{CORE}Lights/UA_Lights.conf"', ["light_switch"]), game_action("Andx_UnimogHighBeamAction", "highbeam", f'"{{0B4038621E89171C}}{CORE}Lights/UA_HiBeam.conf"', ["light_switch"]),
    game_action("Andx_UnimogHazardAction", "hazard", f'"{{89078886B54A5AED}}{CORE}Lights/UA_Hazard.conf"', ["light_hazard"], "\n m_eLightType Hazard"),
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
    return f'''Andx_UnimogMirror {I("mirror" + n)} {{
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
FLAG_ACTIONS = [f'''Andx_UnimogFlagAction {I(f"actflag{i}")} {{
 ParentContextList {{
  "flag"
 }}
 Duration 2
 m_eFlag {f}
}}''' for i, f in enumerate(("Blue", "Green", "None"))]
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
   m_sTape {ref(TAPED)}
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
  Andx_UnimogFlagComponent {I("flag")} {{
   m_sPole {ref(POLE)}
   m_sBlue {ref(FLAG_CLOTH["Blue"])}
   m_sGreen {ref(FLAG_CLOTH["Green"])}
   m_vPole {FLAG_AT[0]} 0 {FLAG_AT[1]}
   m_vCloth {FLAG_AT[0]} {FLAG["top"] - 0.14:.3f} {FLAG_AT[1]}
   m_fScale {FLAG_SIZE}
  }}
  Andx_UnimogWarningLampsComponent {I("warninglamps")} {{
   m_iBrightness 1
  }}
  Andx_UnimogSignalsComponent {I("signalvalues")} {{
  }}
  Andx_UnimogMirrorsComponent {I("mirrors")} {{
   m_sExposure {ref(MIRROR_VIEW)}
   m_aMirrors {{
{indent(nl.join(mirror(n) for n in MIRRORS), 4)}
   }}
  }}
  Andx_UnimogDoorComponent {I("doors")} {{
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
    Name "Unimog 435"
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
{indent(nl.join(TAPE + FLAG_ACTIONS), 4)}
    Andx_UnimogBlackoutAction {I("actblackout")} {{
     ParentContextList {{
      "light_switch"
     }}
    }}
   }}
  }}
 }}
}}''')

# ---------------------------------------------------------------- medical box: healing and loading as on the game's M997
REAR = SIZE["rear"]
BOX = prefab("Unimog_body_krkw", "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_KrKw"])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   Enabled 0
  }}
  SCR_UniversalInventoryStorageComponent "{{5E58C207959A9200}}" {{
   Enabled 0
  }}
  Andx_UnimogHealStationComponent {I("heal")} : "{{76E859B22B372797}}Prefabs/Components/SupportStations/Heal/HealSupportStation_Vehicle.ct" {{
   m_fRange 7.5
   m_vOffset 0 0 -0.5
  }}
  Andx_UnimogLoadStationComponent {I("load")} {{
   m_bIsVehicle 1
   m_bSendNotificationOnUse 0
   m_bAllowGetFactionFromParent 1
   m_eSupportStationPriority MEDIUM
   m_fRange 5
   m_vOffset 0 1 {REAR}
   m_eFactionUsageCheck 3
   m_sOverrideUserActionName "#AR-UserAction_LoadCasualtyInAmbulance"
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_KrKw_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_KrKw_Wreck"])}
  }}
 }}
}}''')
# stretchers are taken from the front of the list: the lower ones first, nobody has to be lifted without need
BEDS = [(f"Patient_{s}_{h}", x, SIZE[h]) for h in ("low", "high") for s, x in (("l", -0.70), ("r", 0.70))]
BED_Y = -1.60      # middle of the stretchers. The patients lie with their heads to the medic: turned round, so the poses of left and right change places


def get_out_box(seat, contexts, board=None):
    """puts whoever leaves down at the door, see Andx_UnimogGetOutAction. board: (signal, number of the door) of a side board to leave over while it is down"""
    return f'''GetOutAction Andx_UnimogGetOutAction {I("getout" + seat)} {{
 ParentContextList {{
  {" ".join(chr(34) + c + chr(34) for c in contexts)}
 }}
 UIInfo SCR_ActionUIInfo {I("getoutui" + seat)} : "{{6B098766DC92FCA3}}Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_GetOut.conf" {{
  Name "#AR-UserAction_GetOut"
  m_sIconName "getOutCommand"
 }}
 Duration 0
 VisibilityRange 6{f"""
 m_sBoard "{board[0]}"
 m_iBoardDoor {board[1]}""" if board else ""}
}}'''


def patient(name, x, z):
    get_in, _, _, _, over, door_out = CARGO_IDS
    return f'''SCR_PatientCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int"]), 1)}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "over_{name}"
   }}
  }}
  SCR_RemoveCasualtyUserAction "{{{door_out}}}" {{
   ParentContextList {{
    "door_rear"
   }}
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {z} {BED_Y}
  Angles 0 180 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType {3 if x < 0 else 2}
 CharactersCanFallOutOnFlip 0
 DoorInfoList {{
  2
 }}
 UIInfo UIInfo "{{50870A10CE897250}}" {{
  Name "#AR-VehiclePosition_Patient"
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
 m_DefaultOccupantData SCR_DefaultOccupantData {I("occupant" + name)} {{
  m_bEnabled 0
 }}
}}'''


CHANGING = {f"KrKw_{k}_{s}": f"v_krkw_{k.lower()}_{s.lower()}" for k in ("Lying", "Seats") for s in "LR"}      # shown or hidden by Andx_UnimogSeatingComponent
# benches: same pose as the medic, backs to the wall
SEATS = [(f"Bench_{s}_{i}", x, y) for s, x in (("l", -0.64), ("r", 0.64)) for i, y in enumerate((-2.25, -1.70, -1.15))]


def bench(name, x, y):
    get_in, _, _, switch, over, door_out = CARGO_IDS
    return f'''CargoCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear" "door_side"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int", "door_side_int"]), 1)}
 SwitchSeatAction Andx_UnimogSwitchSeatAction "{{{switch}}}" {{
  ParentContextList {{
   "over_{name}"
  }}
 }}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "over_{name}"
   }}
  }}
  SCR_RemoveCasualtyUserAction "{{{door_out}}}" {{
   ParentContextList {{
    "door_rear"
   }}
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {SIZE["floor"] + 0.435:.3f} {y}
  Angles 0 {90 if x < 0 else -90} 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2 3
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
}}'''


LEAVES = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
  }}
 }}
}}''') for n in (*MOVES, *CHANGING) if n.startswith("KrKw")}      # their burnt ones are part of the wreck
SIDE = MAN["Unimog_Truck"]["bones"]["v_krkw_door_side"]
REAR_DOORS, SIDE_DOOR = ("KrKw_Door_L", "KrKw_Door_R", "KrKw_Step_Rear"), ("KrKw_Door_Side", "KrKw_Step_Side")


def flap(key, signals, contexts, on, off):
    """opens or closes several parts at once; the server decides"""
    return f'''Andx_UnimogSignalAction {I("flap" + key)} {{
 ParentContextList {{
  {" ".join(chr(34) + c + chr(34) for c in contexts)}
 }}
 Duration 0.3
 "Sort Priority" 20
 m_aSignals {{
  {" ".join(f'"Unimog_{s}"' for s in signals)}
 }}
 m_sTextOn "{on}"
 m_sTextOff "{off}"
}}'''


# FakeDoor: without it the game waits for the opening of an animated door, which only the M997's own model has, and no patient ever gets out (measured on a server). Our door will move by a signal, as on the KAT1
rear_point = lambda key, z, turn=0: f'''PointInfo {I("rear" + key)} {{
  PivotID "v_root"
  Offset 0 0 {z}
  Angles 0 {turn} 0
 }}'''
SUPPLIES = "Configs/Resources/Supplies"


def supply_actions(where):
    return [f'''SCR_ResourceContainerVehicle{n}Action {I("supply" + n)} : "{{{g}}}{SUPPLIES}/Actions/Supplies_Vehicle_{n}.conf" {{
 ParentContextList {{
  "{where}"
 }}
 "Sort Priority" {order}
}}''' for n, g, order in (("Load", "A0E53319BFA4E848", 14), ("Unload", "F10C4B3E2E87F15B", 15))]


# medical supplies in cupboards and lockers: no stacks to see, only an entity without a model. The game counts nothing but stores in slots, the container on the truck itself shows their sum. Bandages and kits come out of the game's arsenal for ambulances, which pays with them
LOCKER = prefab("Unimog_supplies", "VehParts", f'''GenericEntity : "{{2E10FD09B66A44FF}}Prefabs/Props/Military/SupplyBox/SupplyPortableContainers/SupplyPortableContainer_01/SupplyPortableContainers_01_large_Vehicle.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object ""
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   Enabled 0
  }}
  SCR_ResourceComponent "{{5D247A59598D71AE}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D3CDAE74F1A6127}}" {{
     m_fResourceValueCurrent 0
     m_fResourceValueMax {SUPPLY_MAX}
     m_bEnableResourceDecay 0
     m_eOnEmptyBehavior NONE
    }}
   }}
  }}
 }}
}}''')
def glow(name, more="", replace=()):
    return prefab("Unimog_" + name, "Lights", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(name + "mesh")} {{
   Object {ref(GLOW_XOB["Unimog_Glow_" + name.split("_")[1]])}{more}
  }}
  Hierarchy {I(name + "hierarchy")} {{
  }}
 }}
}}''')


GLOW_XOB = {n: model(n, "Lights") for n in GLOWS if n.startswith("Unimog_")}
xyz_ = lambda v: f"{v[0]:g} {v[2]:g} {v[1]:g}"
LAMPS = f'''  Andx_UnimogLampsComponent {I("lamps")} {{
   m_aBeacons {{
{indent(nl.join(f"""Andx_UnimogBeacon {I("beacon" + n)} [[
 m_vPlace {xyz_(v)}
 m_fPhase {phase}
 m_fPace {pace}
]]""".replace("[[", "{").replace("]]", "}") for (n, v), phase, pace in zip(GLOWS["beacons"].items(), (0, 140, 250), (108, 113, 104))), 4)}
   }}
   m_sDome {ref(glow("Glow_Dome"))}
   m_sBeam {ref(glow("Glow_Beam"))}
   m_sReflector {ref(glow("Glow_Reflector"))}
   m_sRoomWhite {ref(glow("Glow_Room"))}
   m_sRoomBlackout {ref(glow("Glow_Room_Blackout", more=nl + f"   Materials {{" + nl + f"    MaterialAssignClass {I('blackoutroom')} {{" + nl + '     SourceMaterial "Room_Glow"' + nl + f"     AssignedMaterial {ref(MATERIAL['Room_Blackout'])}" + nl + "    }" + nl + "   }"))}
   m_vLampFront {xyz_(GLOWS["room_lamps"][-1])}
   m_vLampRear {xyz_(GLOWS["room_lamps"][0])}
  }}
'''      # turns a minute: real ones about 170, slower looks better in the game (Andx)
STORE = f'''  SCR_ResourceComponent {I("supplystore")} {{
   m_aContainers {{
    SCR_ResourceContainer {I("supplycontainer")} {{
     m_eResourceRights FACTION
     m_eStorageType CARGO_VEHICLE
    }}
   }}
   m_aEncapsulators {{
    SCR_ResourceEncapsulator {I("supplyall")} {{
     m_sDebugName "Encapsulator - Unimog"
     m_eResourceRights ALL
     m_ContainerQueue SCR_ResourceEncapsulatorContainerQueue {I("supplyqueue")} : "{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf" {{
     }}
    }}
   }}
   m_aConsumers {{
    SCR_ResourceConsumer {I("supplyuse")} : "{{2AAF7114BB83B5E8}}{SUPPLIES}/Consumers/Generic/Consumer_Vehicle.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyload")} : "{{4126DC9D9F44E513}}{SUPPLIES}/Consumers/Consumer_VehicleLoad.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyunload")} : "{{3FF0B8C036F14239}}{SUPPLIES}/Consumers/Consumer_VehicleUnload.conf" {{
    }}
   }}
   m_aGenerators {{
    SCR_ResourceGenerator {I("supplyloadto")} : "{{48782547A13061E2}}{SUPPLIES}/Generators/Generator_VehicleLoad.conf" {{
    }}
    SCR_ResourceGenerator {I("supplyunloadto")} : "{{F8496BD9E1CE43B3}}{SUPPLIES}/Generators/Generator_VehicleUnload.conf" {{
    }}
   }}
  }}
'''
# ---------------------------------------------------------------- roof and rear wall of the cab: parts of their own (model/cab_variants.py)
CAB_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
   m_sWreckModel {ref(XOB["Unimog_" + n + "_Wreck"])}
  }}
 }}
}}''') for n in ("Cab_Rear", "Cab_Rear_Two", "Cab_Roof", "Cab_Roof_MG3")}


def placed(model):
    """parts that stay on the wreck hang by their offset: the burnt truck has none of the bones, on a missing one they fall to the middle of the truck"""
    return 'PivotID "v_root"\n Offset ' + " ".join(f"{MAN['places'][model][i]:g}" for i in (0, 2, 1))


def cab(rear, roof):
    return [f'''EntitySlotInfo {slot} {{
 {placed("Unimog_" + n)}
 Prefab {ref(CAB_PARTS[n])}
}}''' for slot, n in (("CabRear", rear), ("CabRoof", roof))]


KRKW = prefab("Unimog_KrKw", "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
    CompartmentDoorInfo {I("doorrear")} {{
     AnimDoorIndex 2
     ContextName "door_rear"
{indent(nl.join(f"{k} {rear_point(k, REAR - d, t)}" for k, d, t in (("EntryPositionInfo", 0.8, 0), ("ExitPositionInfo", 0.8, 0), ("ExitTeleportPositionInfo", 0.8, 180))), 5)}
     FakeDoor 1
    }}
    CompartmentDoorInfo {I("doorside")} {{
     AnimDoorIndex 2
     ContextName "door_side"
{indent(nl.join(f"""{k} PointInfo {I("side" + k)} {{{{
  PivotID "v_root"
  Offset 1.9 0 {(SIDE[1] - 0.45):.2f}
  Angles 0 {t} 0
 }}}}""".replace("{{", "{").replace("}}", "}") for k, t in (("EntryPositionInfo", -90), ("ExitPositionInfo", -90), ("ExitTeleportPositionInfo", 90))), 5)}
     FakeDoor 1
    }}
   }}
   CompartmentSlots {{
{indent(nl.join([CODRIVER, *(patient(*b) for b in BEDS)]), 4)}
    SCR_DoctorCompartmentSlot Doctor : "{{947BA1327F79D513}}Prefabs/Vehicles/Wheeled/M998/Configs/MedicCompartment_M997.conf" {{
     CompartmentAction Andx_UnimogGetInAction "{{{CARGO_IDS[0]}}}" {{
      ParentContextList {{
       "door_rear" "door_side"
      }}
     }}
{indent(get_out_box("Doctor", ["door_rear_int", "door_side_int"]), 5)}
     SwitchSeatAction SCR_SwitchSeatAction "{{{CARGO_IDS[3]}}}" {{
      ParentContextList {{
       "doctor"
      }}
     }}
     PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
      PivotID "v_root"
      Offset 0 {SIZE["floor"] + 0.42:.2f} 0.00
      Angles 0 180 0
     }}
     SkipCharacterDoorAnimationsFromSeat 1
     SeatType 4
     DoorInfoList {{
      2 3
     }}
     UIInfo UIInfo "{{50870A10CE897250}}" {{
      Name "#AR-VehiclePosition_Doctor"
     }}
     BaseCoverage 0.3
     m_iCompartmentSection 1
    }}
{indent(nl.join(bench(*b) for b in SEATS), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "Unimog 435 KrKw"
    m_aAuthoredLabels + {{
     TRAIT_MEDICAL
    }}
    m_Image {ref(PREVIEW_KRKW)}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value 185
     }}
    }}
   }}
  }}
  Andx_UnimogSeatingComponent {I("seating")} {{
  }}
  Andx_UnimogAmbulanceComponent {I("ambulance")} {{
   m_aRearDoors {{
    {" ".join(f'"Unimog_{s}"' for s in REAR_DOORS)}
   }}
   m_aSideDoor {{
    {" ".join(f'"Unimog_{s}"' for s in SIDE_DOOR)}
   }}
  }}
  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
     m_aItemHints {{
      SCR_SupplyAvailableItemHintUIInfo {I("supplyhint")} : "{{B7797523D7C78623}}Configs/Inventory/ItemHints/SupplyAvailable_ItemHint.conf" {{
      }}
     }}
    }}
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 100000
   m_fMaxWeight 870
  }}
{STORE}{LAMPS}  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
    RegisteringComponentSlotInfo Body {{
     Prefab {ref(BOX)}
    }}
{indent(nl.join(cab("Cab_Rear", "Cab_Roof")), 4)}
    RegisteringComponentSlotInfo Supplies {{
     Prefab {ref(LOCKER)}
    }}
    RegisteringComponentSlotInfo Arsenal {{
     Prefab "{{65F17676960CBF58}}{CORE}VirtualSlots/Ambulance_VirtualArsenalSlot.et"
     DisablePhysicsInteraction 1
    }}
{indent(nl.join(f"""EntitySlotInfo {n} [[
 PivotID "{CHANGING.get(n) or MOVES[n][0]}"
 Prefab {ref(p)}
]]""".replace("[[", "{").replace("]]", "}") for n, p in LEAVES.items()), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join([context("door_rear", "v_root", f"0 1.45 {REAR}", 0.7, "0 180 0"), context("door_rear_int", "v_root", f"0 1.45 {REAR}", 0.7), context("door_side", "v_root", f"1.15 1.75 {SIDE[1] - 0.45:.2f}", 0.6, "0 90 0"), context("door_side_int", "v_root", f"1.0 1.75 {SIDE[1] - 0.45:.2f}", 0.5), context("room_light", "v_root", f"0.95 2.0 {REAR + 0.25:.2f}", 0.3), context("doctor", "v_root", f"0 {SIZE['floor'] + 0.7:.2f} -0.15", 0.3), *(context("over_" + n, "v_root", f"{x * 0.6:.2f} {z + 0.3:.2f} {BED_Y}", 0.3) for n, x, z in BEDS), *(context("over_" + n, "v_root", f"{x:.2f} {SIZE['floor'] + 0.75:.2f} {y}", 0.3) for n, x, y in SEATS), *(context("seating_" + s, "v_root", f"{x} {SIZE['floor'] + 0.55:.2f} {REAR + 0.12:.2f}", 0.35) for s, x in (("l", -0.7), ("r", 0.7)))]), 4)}
   }}
   additionalActions {{
{indent(flap("rear", REAR_DOORS, ["door_rear", "door_rear_int"], "Open rear doors", "Close rear doors"), 4)}
{indent(flap("side", SIDE_DOOR, ["door_side", "door_side_int"], "Open side door", "Close side door"), 4)}
{indent(nl.join(supply_actions("door_rear")), 4)}
{indent(game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16'), 4)}
    Andx_UnimogBlueLightsAction {I("actblue")} {{
     ParentContextList {{
      "light_switch" "passenger_r_idle"
     }}
     Duration 0.2
    }}
{indent(nl.join(f"""Andx_UnimogSeatingAction {I("seating" + s)} [[
 ParentContextList [[
  "seating_{s}"
 ]]
 Duration 2
 m_iSide {i}
]]""".replace("[[", "{").replace("]]", "}") for i, s in enumerate("lr")), 4)}
    Andx_UnimogRoomLightAction {I("actroom")} {{
     ParentContextList {{
      "doctor" "room_light"
     }}
     Duration 0.2
     "Sort Priority" 30
    }}
   }}
  }}
 }}
}}''')
# ---------------------------------------------------------------- MG3 on the ring over the hatch. The ring turns with the gunner like the one of the game's HMMWV, the gunner's pose is that of the PKM on the UAZ-469: both only referenced. Taken over from the KAT1
GROUND = -round(MAN["places"]["Unimog_Mount"][2], 2)      # below the ring


RIGHT = round(1.80 - MAN["places"]["Unimog_Mount"][0], 2)      # beside the co-driver's door, seen from the ring
GUNNER_DOOR = f'''CompartmentDoorInfo {I("gunnerdoor")} {{
 AnimDoorIndex 3
''' + nl.join(f''' {k} PointInfo {I("gunner" + k)} {{
  PivotID "hatch_top"
  Offset {RIGHT} {GROUND} 0
  Angles 0 {a} 0
 }}''' for k, a in (("EntryPositionInfo", -90), ("ExitPositionInfo", -90), ("ExitTeleportPositionInfo", 90))) + f'''
 FakeDoor 1
 AccessibilitySettings CompartmentAccessibilityContext {I("gunneraccess")} {{
 }}
}}'''      # the UAZ-469 poses know only doors 2 and 3; this one has no leaf, the door of the cab stays shut


BELT = '"{96DD0591AFDCC579}Prefabs/Weapons/Magazines/Magazine_M240_Coax/Box_762x51_M240_coax_200rnd_4Ball_1Tracer.et"'


def hand(side, offset, angles):
    """where a hand holds the gun, measured on the UAZ-469 and moved to the grip and stock of the MG3"""
    return f'''AnimationIKTargetInfo {I("ik" + side)} {{
 BindingName "{side}HandIKTarget"
 PositionInfo PointInfo {I("ikpos" + side)} {{
  PivotID "w_turret_vertical"
  Offset {offset}
  Angles {angles}
 }}
}}'''


MG3 = prefab("Unimog_MG3", "Weapons", f'''GenericEntity : "{{D557477145C304EC}}Prefabs/Weapons/MachineGuns/M240/MG_M240_coax_base.et" {{
 ID "@ID@"
 components {{
  Andx_UnimogPartComponent {I("part")} {{
  }}
  MeshObject "{{CFBAA4B701F95D69}}" {{
   Object {ref(XOB["Unimog_MG3"])}
  }}
  ControllersManagerComponent {I("guncontrollers")} {{
  }}
  ProcAnimComponent {I("gunproc")} {{
   Parameters {{
    ProcAnimParams {I("gunaim")} {{
     ResourceName "{{F41BA441BB78161D}}anims/proc/turret.pap"
     BoneNames {{
      "w_root" "w_turret_vertical"
     }}
     SimulationDistance 1000
     AlwaysSimulateOwner 1
    }}
   }}
  }}
  TurretComponent {I("gunaimcomp")} {{
   components {{
    SightsComponent {I("gunsights")} {{
     SightsPosition PointInfo {I("gunsightspos")} {{
      PivotID "w_turret_vertical"
      Offset 0 0.1405 -0.37
     }}
    }}
   }}
   SignalsSourceAccess SignalsSourceAccessClass {I("gunsignals")} {{
    signalsSuffix "Turret"
   }}
   AimingSpeedControls 0.1 0.1
   ikTargets {{
{indent(hand("L", "-0.066 -0.004 -0.464", "18.49 -94.04 11.36"), 4)}
{indent(hand("R", "0.028 -0.033 -0.403", "-6.11 -90.64 -91.65"), 4)}
   }}
   TurretSpeed 100 120
   TurretAcceleration 343.77 343.77
   TurretDeceleration 687.54 687.54
  }}
  SCR_WeaponAttachmentsStorageComponent "{{51F080D5CE45A1A2}}" {{
   Attributes SCR_ItemAttributeCollection "{{51F080D5C64F12C5}}" {{
    ItemDisplayName WeaponUIInfo "{{5222CB07E1D123E9}}" {{
     Name "MG3"
     Description "7.62 mm machine gun"
    }}
   }}
  }}
  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
     components {{
      CaseEjectingEffectComponent "{{5122AAD190FCA21D}}" {{
       EffectPosition EntitySlotInfo "{{513A938439231378}}" {{
        PivotID "mount_bore"
        Offset 0.05 0 0
       }}
      }}
      SCR_MuzzleEffectComponent "{{C9B3271BB22CDB68}}" {{
       EffectPosition EntitySlotInfo "{{C9B3271BB85B5D32}}" {{
        PivotID "mount_muzzle"
       }}
      }}
     }}
     MuzzleEndPositions {{
      PointInfo "{{B80A64F4B6CFB9BF}}" {{
       PivotID "mount_muzzle"
      }}
     }}
     ProjectileSpawnPositions {{
      PointInfo "{{50F64C476EC435CA}}" {{
       PivotID "mount_muzzle"
      }}
     }}
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" {{
       RoundsPerMinute 1200
      }}
     }}
     MagazinePosition InventoryStorageSlot "{{B80A64F4C834E9CB}}" {{
      PivotID ""
      Enabled 1
     }}
     MagazineTemplate {BELT}
    }}
   }}
   UIInfo WeaponUIInfo "{{CC3BA6A2C42F09F4}}" {{
    Name "MG3"
    Description "7.62 mm machine gun"
    m_bShowWeaponName 1
   }}
  }}
 }}
}}''')
PKM = "Assets/Weapons/MachineGuns/workspaces/pkm_"


MOUNT = prefab("Unimog_MG3_mount", "Weapons", f'''Turret : "{{4AD877DEA242E512}}Prefabs/Weapons/Core/Turret_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51ACD09C4E0B7D16}}" {{
   Object {ref(XOB["Unimog_Mount"])}
   PixelSizeScale 1
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Mount_Wreck"])}
  }}
  SCR_DamageManagerComponent "{{51ACD09C524A7924}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Turret {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5584FE5A9F48BA15}}" {{
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  RigidBody "{{51ACD09C423F175F}}" {{
   Static 0
   Kinematic 1
  }}
  ProcAnimComponent "{{51ACD09DB14C45C0}}" {{
   Parameters {{
    ProcAnimParams {I("ringturn")} {{
     ResourceName "{{6D4CF2EAD22A4D26}}Prefabs/Vehicles/Wheeled/M998/ProcAnims/TurretHUMVEE.pap"
     BoneNames {{
      "v_turret_01" "gunner_idle"
     }}
     SimulationDistance 1000
     AlwaysSimulateOwner 1
    }}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{51ACFBB07A14CFA6}}" {{
   DoorInfoList {{
{indent(GUNNER_DOOR, 4)}
   }}
   CompartmentSlots {{
    TurretCompartmentSlot TurretCompartment {{
     CompartmentAction SCR_GetInUserAction "{{5086CC2CFDD3A05A}}" {{
      ParentContextList {{
       "door_r01" "gunner"
      }}
      "Sort Priority" 5
     }}
     GetOutAction SCR_GetOutAction "{{509D56664FF79DDB}}" {{
      ParentContextList {{
       "gunner"
      }}
      "Sort Priority" 12
     }}
     JumpOutAction SCR_JumpOutAction "{{5D0B1D47DC1C5730}}" {{
      ParentContextList {{
       "gunner"
      }}
      "Sort Priority" 12
     }}
     SwitchSeatAction SCR_SwitchSeatAction "{{509D566648F37562}}" {{
      ParentContextList {{
       "gunner" "passenger_r_idle"
      }}
      "Sort Priority" 5
     }}
     AdditionalActions {{
      SCR_RemoveCasualtyUserAction "{{5D56867A46DBE769}}" {{
       ParentContextList {{
        "gunner"
       }}
      }}
      SCR_RemoveCasualtyUserAction "{{61089D59F48D7BD2}}" {{
       ParentContextList {{
        "door_r01"
       }}
      }}
     }}
     PassengerPositionInfo EntitySlotInfo "{{B1CB25848A3D93A8}}" {{
      PivotID "gunner_idle"
      Offset 0.05 0 0.01
     }}
     ForcedFreeLook 0
     SkipCharacterDoorAnimationsFromSeat 1
     DoorInfoList {{
      0
     }}
     UIInfo SCR_ActionUIInfo "{{50870A10DCCDED83}}" {{
      Name "Gunner (MG3)"
      m_sIconName "veh_gunner"
     }}
     BaseCoverage 0.1
     AllowAiming 1
     m_DefaultOccupantData SCR_DefaultOccupantData {I("occupantgunner")} {{
      m_sDefaultOccupantPrefab {CREW}
     }}
    }}
   }}
  }}
  SCR_BaseHUDComponent "{{51ACD09C5E194510}}" {{
   InfoDisplays {{
    SCR_WeaponInfoVehicle "{{5194B831C2F89FB5}}" {{
    }}
   }}
  }}
  SCR_VehicleCameraDataComponent "{{51AE850D79DDB1F5}}" {{
   m_fHeight 1.6
   m_fDist_Max 5.4
   m_fDist_Min 1.5
   m_fDist_Desired 4.5
  }}
  SCR_TurretControllerComponent "{{51ACD09C61C183E4}}" {{
   HasMoveableBase 1
   LimitsHoriz -20 5
   LimitsVert -12 45
   TurretReloadPosition 500 5
   TurretUnconsciousPosition 500 40
  }}
  WeaponSlotComponent "{{51ACD09C6BFEEE6A}}" {{
   AttachType InventoryStorageSlot "{{0AACE7470E421D82}}" {{
    PivotID "gun_slot"
    Offset 0 0 0
   }}
   WeaponTemplate {ref(MG3)}
  }}
  ActionsManagerComponent "{{51ACD09C7181BA0B}}" {{
   ActionContexts {{
{indent(context("gunner", "v_turret_01", "0 0.1 -0.1", 0.6), 4)}
   }}
   AllowCrossHierarchy 1
  }}
  CompartmentAnimationComponent "{{5242E42C7B4B2CEE}}" {{
   AnimGraph "{{8EC9E92474351691}}{PKM}UAZ469.agr"
   AnimInstance "{{63A3BCFF683C447F}}{PKM}UAZ469.asi"
   AnimInjection AnimationAttachmentInfo "{{5242E42C74AC2BF7}}" {{
    AnimGraph "{{8EC9E92474351691}}{PKM}UAZ469.agr"
    AnimInstance "{{EFFB75D7141DBBEF}}{PKM}Player_UAZ469.asi"
   }}
   AutoCommandBind 1
   AutoVariablesBind 1
  }}
 }}
}}''')


# ---------------------------------------------------------------- flatbed: floor, front wall and posts as the body, side boards, gate, bows and seats as parts of their own on bones of the truck
FLAT_MASS = 5530 + 200      # 5.53 t with winch, driver's kit and fuel (data), crew
FLAT_SUPPLIES = 400      # two of the game's stacks
FLATBED_BODY = prefab("Unimog_body_flatbed", "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_Flatbed"])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   Enabled 0
  }}
  SCR_UniversalInventoryStorageComponent "{{5E58C207959A9200}}" {{
   Enabled 0
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
  }}
 }}
}}''')
FLAT_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
''' + (f'''  RigidBody {I(n + "body")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
''' if n != "Flatbed_Bows" else "") + f'''  Andx_UnimogPartComponent {I(n + "part")} {{
''' + (f'''   m_sWreckModel {ref(XOB[f"Unimog_{n}_Wreck"])}
''' if n in ("Flatbed_Seats", "Flatbed_Winch") else "") + '''  }
 }
}''') for n in ("Flatbed_Board_L", "Flatbed_Board_R", "Flatbed_Gate", "Flatbed_Bows", "Flatbed_Seats", "Flatbed_Winch")}      # boards and gate are part of the bed's wreck
CLOTH_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + m])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
  }}
 }}
}}''') for n, m in (("Canvas", "Canvas"), ("Canvas_Side_L", "Canvas_Side_L"), ("Canvas_Side_R", "Canvas_Side_R"), ("Canvas_Flap", "Canvas_Flap_Up"), ("Flatbed_Strap", "Flatbed_Strap"))}      # Andx_UnimogCanvasComponent changes their models
CANVAS = f'''  Andx_UnimogCanvasComponent {I("canvasscript")} {{
   m_sCamouflage {ref(CLOTHS["Canvas_Camo"])}
''' + "".join(f"   m_s{k} {ref(XOB['Unimog_Canvas' + m])}\n" for k, m in (("Roof", ""), ("LeftDown", "_Side_L"), ("LeftUp", "_Side_L_Up"), ("RightDown", "_Side_R"), ("RightUp", "_Side_R_Up"), ("FlapDown", "_Flap"), ("FlapUp", "_Flap_Up")))      # its last line follows in flatbed()
# eight seats back to back, looking outwards; the pose of the medic: his place lies 0.17 m before the back and 0.055 m below the top of the cushion
FLAT_SEATS = [(f"Seat_{k}", (-1 if k[0] == "l" else 1) * 0.34, y) for k, (_, y, _) in sorted(SIZE["bed_seats"].items(), key=lambda q: (q[0][1], q[0][0]))]


def outward(name, x, y):
    get_in, _, _, switch, over, door_out = CARGO_IDS; side = "lr"[x > 0]; board = f"Unimog_Flatbed_Board_{side.upper()}", 3 + (x > 0)
    return f'''CargoCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogBoardGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear" "board_{side}"
  }}
  m_sBoard "{board[0]}"
  m_sBoardContext "board_{side}"
 }}
{indent(get_out_box(name, ["door_rear_int", f"board_{side}_int"], board), 1)}
 SwitchSeatAction SCR_SwitchSeatAction "{{{switch}}}" {{
  ParentContextList {{
   "over_{name}"
  }}
 }}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "over_{name}"
   }}
  }}
  SCR_RemoveCasualtyUserAction "{{{door_out}}}" {{
   ParentContextList {{
    "door_rear"
   }}
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {SIZE["bed_seat"] - 0.055:.3f} {y}
  Angles 0 {90 if x > 0 else -90} 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2 {board[1]}
 }}
 BaseCoverage 0.1
 m_iCompartmentSection 1
}}'''


FLAT_STACK = prefab("Unimog_supply_stack", "VehParts", f'''GenericEntity : "{{0527710F8BE6CB02}}Prefabs/Props/Military/SupplyBox/SupplyStack/SupplyStack_Small_01/SupplyStack_Small_01_Vehicle_CanvasTruck.et" {{
 ID "@ID@"
 components {{
  SCR_ResourceComponent "{{5D247A59598D71AE}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D3CDAE74F1A6127}}" {{
     m_fResourceValueCurrent {FLAT_SUPPLIES // 2}
     m_fResourceValueMax {FLAT_SUPPLIES // 2}
    }}
   }}
  }}
 }}
}}''')
q = f"SCR_ResourceEncapsulatorContainerQueue {I('supplyqueue')} : \"{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf\" {{\n     }}\n"
assert q in STORE
FLAT_STORE = STORE.replace(q, q + f'''     m_aActions {{
      SCR_ResourceEncapsulatorActionChangeDecay {I("supplydecay")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeGain {I("supplygain")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeOnEmptyBehavior {I("supplyempty")} {{
       m_eOnEmptyBehavior HIDE
      }}
      SCR_ResourceEncapsulatorActionChangeResourceValue {I("supplyvalue")} {{
       m_fResourceValueCurrent 0
      }}
     }}
''') + f'''  Andx_UnimogSuppliesComponent {I("supplyscript")} {{
  }}
'''      # as on the KAT1: starts empty, an empty stack hides
B_REAR = MAN["Unimog_Truck"]["bones"]["v_flatbed_gate"][1]


def board_door(s):
    """over the lowered side board, s: -1 left, 1 right"""
    side = "l" if s < 0 else "r"
    points = nl.join(f'''{k} PointInfo {I(f"board{side}{k}")} {{
 PivotID "v_root"
 Offset {2.0 * s} 0 -1.1
 Angles 0 {t} 0
}}''' for k, t in (("EntryPositionInfo", -90 * s), ("ExitPositionInfo", -90 * s), ("ExitTeleportPositionInfo", 90 * s)))
    return f'''CompartmentDoorInfo {I("doorboard" + side)} {{
 AnimDoorIndex 2
 ContextName "board_{side}"
{indent(points, 1)}
 FakeDoor 1
}}'''


GUN_CREW = """    m_aOccupantFillCompartmentTypes {
     PILOT TURRET CARGO
    }
"""


def flatbed(troops, gun=False):
    """with the MG3 the gunner stands in the hatch above the seat of the co-driver, who is missing then"""
    name = ("Unimog_Flatbed_Troops" if troops else "Unimog_Flatbed_Supplies") + "_MG3" * gun; more = ["supplies"] * (not troops) + ["MG3"] * gun; title = "Unimog 435" + (f" ({', '.join(more)})" if more else "")
    seats = f'''   DoorInfoList {{
    CompartmentDoorInfo {I("doorgate")} {{
     AnimDoorIndex 2
     ContextName "door_rear"
{indent(nl.join(f"{k} {rear_point('gate' + k, round(B_REAR - 1.0, 2), t)}" for k, t in (("EntryPositionInfo", 0), ("ExitPositionInfo", 0), ("ExitTeleportPositionInfo", 180))), 5)}
     FakeDoor 1
    }}
{indent(nl.join(board_door(s) for s in (-1, 1)), 4)}
   }}
   CompartmentSlots {{
{indent(nl.join([CODRIVER] * (not gun) + [outward(*b) for b in FLAT_SEATS]), 4)}
   }}
''' if troops else "" if gun else f'''   CompartmentSlots {{
{indent(CODRIVER, 4)}
   }}
'''
    belts = f'''   MultiSlots {{
    MultiSlotConfiguration {I("belts")} {{
     SlotTemplate InventoryStorageSlot MG3_Belt {{
      Prefab {BELT}
     }}
     NumSlots 4
    }}
   }}
''' if gun else ""      # the box on the gun and four more, as on the KAT1. The real truck carries 500 rounds in two boxes
    slots = cab("Cab_Rear_Two", "Cab_Roof_MG3" if gun else "Cab_Roof") + [f'''RegisteringComponentSlotInfo Turret {{
 {placed("Unimog_Mount")}
 Prefab {ref(MOUNT)}
 DisablePhysicsInteraction 1
 RegisterActions 1
 RegisterDamage 1
 RegisterControllers 1
 RegisterWeapons 1
 RegisterCompartments 1
}}'''] * gun + [f'''RegisteringComponentSlotInfo Body {{
 Prefab {ref(FLATBED_BODY)}
}}'''] + [f'''EntitySlotInfo {n} {{
 {placed("Unimog_" + n) if n in ("Flatbed_Winch", "Flatbed_Seats") else f'PivotID "v_{n.lower()}"'}
 MergePhysics {int(n != "Flatbed_Bows")}
 Prefab {ref(p)}
}}''' for n, p in FLAT_PARTS.items() if troops or n != "Flatbed_Seats"] + [f'''EntitySlotInfo {n} {{
 PivotID "v_root"
 Prefab {ref(p)}
}}''' for n, p in CLOTH_PARTS.items() if troops or n != "Flatbed_Strap"] + ([] if troops else [f'''EntitySlotInfo SupplyStorage_{i + 1:02} {{
 PivotID "v_root"
 Offset {(-0.545, 0.545)[i]} {SIZE["bed"]} -0.85
 Angles 0 {(1.2, 179.1)[i]} 0
 MergePhysics 1
 Prefab {ref(FLAT_STACK)}
}}''' for i in range(2)])
    places = [context("door_rear", "v_root", f"0 1.45 {B_REAR}", 0.75, "0 180 0"), context("door_rear_int", "v_root", f"0 1.75 {B_REAR + 0.15:.2f}", 0.6), *(context(f"board_{s}{i}", f"v_flatbed_board_{s}", "0 0.25 0", 0.8, f"0 {b} 0") for s, a in (("l", -90), ("r", 90)) for i, b in (("", a), ("_int", -a)))]      # _int: from the seats
    acts = [flap("gate", ("Flatbed_Gate",), ["door_rear", "door_rear_int"], "Open tailgate", "Close tailgate"), *(flap("board" + s, ("Flatbed_Board_" + s,), ["board_" + s.lower(), f"board_{s.lower()}_int"], "Open side board", "Close side board").replace("Andx_UnimogSignalAction", "Andx_UnimogBoardAction", 1)[:-1] + f" m_iSide {int(s == 'R')}" + nl + "}" for s in "LR"),
            game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16')]
    places += [context("canvas", "v_root", f"0.8 2.3 {B_REAR}", 0.5), context("flap", "v_root", f"0 2.5 {B_REAR}", 0.6), *(context(f"side_{s}", "v_root", f"{x} 2.15 -1.2", 0.9) for s, x in (("l", -1.1), ("r", 1.1)))]
    acts += [f'''Andx_UnimogCanvas{cls}Action {I("canvas" + ctx)} {{
 ParentContextList {{
  "{ctx}"
 }}
 Duration {t}
{more}}}''' for cls, ctx, t, more in (("Fit", "canvas", 10, ""), ("Flap", "flap", 2, ""), ("Side", "side_l", 2, " m_iSide 0" + nl), ("Side", "side_r", 2, " m_iSide 1" + nl))]
    if troops: places += [context("over_" + n, "v_root", f"{x * 1.2:.2f} {SIZE['bed_seat'] + 0.3:.2f} {y}", 0.3) for n, x, y in FLAT_SEATS]
    else: acts += supply_actions("door_rear")
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {FLAT_MASS}
  }}
  Andx_UnimogMarkingsComponent {I("markings")} {{
   m_eEmblem 2
   m_eSymbol {4 if troops else 5}
  }}
''' + (f'''  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
{seats}  }}
''' if seats else "") + f'''  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    m_aAuthoredLabels + {{
     {"TRAIT_PASSENGERS_LARGE" if troops else "TRAIT_SUPPLYSTORAGE_LARGE"}{" TRAIT_ARMED" * gun}
    }}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
{GUN_CREW * gun}    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {(150 if troops else 130) + 100 * gun}
     }}
    }}
   }}
  }}
  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
    }}
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 400000
   m_fMaxWeight {1000 if troops else 2000}
{belts}  }}
{"" if troops else FLAT_STORE}{CANVAS}{("   m_sStrap " + ref(XOB["Unimog_Flatbed_Strap"]) + nl) if troops else ""}  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join(slots), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(places), 4)}
   }}
   additionalActions {{
{indent(nl.join(acts), 4)}
   }}
  }}
 }}{"" if troops else nl + " m_eVehicleType SUPPLY_TRUCK"}
}}''')


FLATBEDS = [flatbed(troops, gun) for gun in (False, True) for troops in (True, False)]
# ---------------------------------------------------------------- Game Master: it only offers what its edit mode lists, so our list is added to the game's prefab (same path and ID = change)
VEHICLES = [KRKW, *FLATBEDS]


def change(path, kind, text, original):
    """a file of the game with something added: same path and ID as the original"""
    write(path, text)
    meta(path, kind)
    m = ROOT / (path + ".meta")
    m.write_text(m.read_text(encoding="utf-8").replace(guid(path), original), encoding="utf-8", newline="\n")


REG = "Configs/Editor/PlaceableEntities/Unimog_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_Unimog"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VEHICLES)}
 }}
}}''')
meta(REG, "CONFResourceClass")
change("Prefabs/Editor/Modes/EditorModeEdit.et", "EntityTemplateResourceClass", f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''', "59EF8ECAE1DCD417")

# ---- its window with the properties of a vehicle. Only what the vehicle has is shown
UI = "UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_"


def setting(key, title, text, options=()):
    values = nl.join(f'''SCR_EditorAttributeFloatStringValueHolder {I(f"gm{key}{i}")} {{
 m_sEntryName "{o}"
 m_fEntryFloatValue {i}
}}''' for i, o in enumerate(options))
    return f'''Andx_Unimog{key}EditorAttribute {I("gm" + key)} {{
 m_UIInfo SCR_EditorAttributeUIInfo {I("gminfo" + key)} {{
  Name "{title}"
  Description "{text}"
 }}
 m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
 m_Layout "{("{C3A25A51777A99BD}" + UI + "Spinbox") if options else ("{D0F3CE0C63A5AEBB}" + UI + "Checkbox")}.layout"
''' + (f" m_aValues {{\n{indent(values, 2)}\n }}\n" if options else "") + "}"


change("Configs/Editor/AttributeLists/Edit.conf", "CONFResourceClass", "SCR_EditorAttributeList {\n m_aAttributes {\n" + indent(nl.join([
    setting("Emblem", "Emblem", "Sign on the white discs of this Unimog.", ("Red Crystal", "Red Cross", "None")),
    setting("Healing", "Healing station", "Full heals like the game's ambulances. Stabilise heals only up to half, the rest is up to the medic. Off leaves everything to the medic.", ("Full", "Stabilise", "Off")),
    setting("Seating", "Seating", "Each side of the box carries two stretchers or a bench for three. A side with somebody on it does not change.", ("4 lying", "Bench left, 2 lying", "Bench right, 2 lying", "6 seated")),
    setting("Blue", "Blue lights", "Rotating blue lights on the roof."),
    setting("Canvas", "Canvas", "Canvas of the flatbed. Side boards close below a side that hangs down.", ("Taken down", "Up", "Up, closed all round", "Up, sides rolled up")),
    setting("Camouflage", "Camouflaged canvas", "Canvas in flecktarn colours instead of plain olive."),
    setting("Tape", "Number plates taped", "Covers both number plates with olive tape."),
]), 2) + "\n }\n}", "F3D6C6D25642352C")

# ---------------------------------------------------------------- Conflict: vehicle depots offer what the catalogue of a faction lists, ours is added to that of the Bundeswehr Mod. A depot has 20 places for all mods together. Never add editor data, or the Game Master lists the truck twice
change("Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf", "CONFResourceClass", "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(f'''  SCR_EntityCatalogEntry {I("depot" + v)} {{
   m_sEntityPrefab {ref(v)}
   m_aEntityDataList {{
    SCR_EntityCatalogSpawnerData {I("depotslot" + v)} {{
     m_eSlotTypes VEHICLE_MEDIUM
    }}
    SCR_EntityCatalogAmbientVehicleData {I("ambient" + v)} {{
     m_fSpawnWeight 0
    }}
   }}
  }}''' for v in VEHICLES if "MG3" not in v) + "\n }\n}", "4C76B16758D08561")      # the MG3 versions only in the Game Master and in missions (Andx)

# ---------------------------------------------------------------- saved games: two more lines in the game's list for cars
change("Configs/Systems/Persistence/Configuration/Vehicle/Car.conf", "CONFResourceClass", f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_UnimogMarkingsComponentSerializer {I("savemarkings")} {{
  }}
  Andx_UnimogAmbulanceComponentSerializer {I("saveambulance")} {{
  }}
  Andx_UnimogSeatingComponentSerializer {I("saveseating")} {{
  }}
  Andx_UnimogLampsComponentSerializer {I("savelamps")} {{
  }}
  Andx_UnimogCanvasComponentSerializer {I("savecanvas")} {{
  }}
  Andx_UnimogFlagComponentSerializer {I("saveflag")} {{
  }}
 }}
}}''', "1F9D595A322F3843")
print("done", BASE, KRKW)
