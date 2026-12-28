"""MG3 on the ring over the hatch. Part of tools/build_addon.py"""
import ast
import re

from enf import REPO
from unimog.ambulances import *      # with everything that the parts before it define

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


# the belt's path as the model has it, seen from the post of the gun
_gun = (REPO / "model" / "roof_gun.py").read_text(encoding="utf-8"); _bones = MAN["Unimog_MG3"]["bones"]; _belt = _bones["w_belt_00"]
_path = ast.literal_eval(re.search(r"BELT_PATH = (\[.*?\])", _gun)[1]); ROUND_PITCH = float(re.search(r"PITCH_ROUND, ROUNDS = ([.\d]+)", _gun)[1])
BELT_PATH = " ".join(f"{round(x + _bones['w_cover'][0], 4)} {round(z + _bones['w_barrel'][2], 4)} {_belt[1]}" for x, z in _path)
TILT = " ".join(str(_bones["w_turret_vertical"][i]) for i in (0, 2, 1))


# degrees by which one shot can turn the gun: left and right, up and down. The game's mounted M60 has 0.032 0.07, its M2 0.103 0.18; the coaxial gun this one is made from has none.
# Same cartridge as the M60, but 1200 rounds a minute on a light arm. The bias lets the muzzle climb
KICK, KICK_BIAS = "0.1 0.22 0", "0 0.17 0"


def hand(side, angles):
    """the hands follow bones of the gun (HINGES in model/roof_gun.py): at grip and stock while aiming, Andx_UnimogGunComponent moves them for the reload. Angles measured on the UAZ-469"""
    return f'''AnimationIKTargetInfo {I("ik" + side)} {{
 BindingName "{side}HandIKTarget"
 PositionInfo PointInfo {I("ikpos" + side)} {{
  PivotID "w_hand_{side.lower()}"
  Angles {angles}
 }}
}}'''


MG3 = prefab("Unimog_MG3", "Weapons", f'''GenericEntity : "{{D557477145C304EC}}Prefabs/Weapons/MachineGuns/M240/MG_M240_coax_base.et" {{
 ID "@ID@"
 components {{
  Andx_UnimogPartComponent {I("part")} {{
  }}
  Andx_UnimogGunComponent {I("gunparts")} {{
   m_sBeltPath "{BELT_PATH}"
   m_fRoundPitch {ROUND_PITCH}
   m_vTiltAxis {TILT}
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
      PivotID "w_gun"
      Offset 0 0.1537 -0.0985
     }}
    }}
   }}
   SignalsSourceAccess SignalsSourceAccessClass {I("gunsignals")} {{
    signalsSuffix "Turret"
   }}
   AimingSpeedControls 0.1 0.1
   ikTargets {{
{indent(hand("L", "18.49 -94.04 11.36"), 4)}
{indent(hand("R", "-6.11 -90.64 -91.65"), 4)}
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
     WeaponAimModifiers {{
      SCR_RecoilForceAimModifier {I("gunkick")} : "{{B6B1CBED54821D6D}}Prefabs/Weapons/Core/Configs/AimModifiers/RecoilForceAimModifier_MountedM60.conf" {{
       m_vRotationOffset {KICK}
       m_vDirectionBias {KICK_BIAS}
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
