# For mission makers

This page is for people who build missions in the **Arma Reforger Workbench**. Players and Game Masters need nothing from here.

## Place an ambulance

Drag `Prefabs/Vehicles/Wheeled/Unimog/Unimog_KrKw.et` into the world. `Unimog_Base.et` in the same folder is only the bare truck without a box. Do not place it.

## How an ambulance starts

Select it in the **World Editor** and open the component in its object properties.

| Component | Setting | Effect at the start |
| --- | --- | --- |
| **Andx_UnimogMarkingsComponent** | **Emblem** | Red Crystal, red cross or none |
| | see below | Number plate and tactical sign |
| **Andx_UnimogSeatingComponent** | **Seated** | Which sides carry a bench instead of stretchers |
| **Andx_UnimogLampsComponent** | **Blue** | Blue lights on |
| | **Room** | Room light: off, white or blackout |
| **Andx_UnimogAmbulanceComponent** | **Healing** | Healing station: full, stabilise or off |

## Number plate and tactical sign

All of it is in **Andx_UnimogMarkingsComponent**. The truck updates front and rear together.

| Setting | Effect | Default |
| --- | --- | --- |
| **Plate Number** | Six digits after `Y-` | `435207` |
| **Plate Taped** | Both plates are covered with olive tape | off |
| **Symbol** | Sign in the frame | `MedicalCentre` |
| **Echelon** | Unit size above the frame | `Company` |
| **Left** | Up to 2 characters left of the frame | `2` |
| **Right** | Up to 3 characters right of the frame | empty |
| **Dark Sign** | Black instead of white, for light paint | off |

Letters A-Z and digits work. Any other character leaves an empty space.

!!! tip "One prefab per unit"

    To use the same settings in several missions, create your own prefab that inherits from `Unimog_KrKw.et` and set the values there.

## Conflict

Neither this mod nor the Bundeswehr Mod brings a Conflict scenario with the Bundeswehr as a side. In your own scenario vehicle depots offer the ambulance by themselves if your faction

1. is a `SCR_CampaignFaction`, and
2. uses the vehicle catalogue of the Bundeswehr Mod, `Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf`.

It costs 185 supplies, the same as the game's M997 ambulance.
