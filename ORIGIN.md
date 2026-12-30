# Origin

## The model

**The 3D model was made from scratch by an AI**, Claude by Anthropic, working from an extensive collection of reference images of the real truck. The AI wrote Python scripts that build the truck, the bodies, their equipment and the textures in Blender. The only exception is the MG3: it is based on [Mg3 Machine Gun](https://sketchfab.com/3d-models/mg3-machine-gun-50075494a92b4400a18a5217dae822d2) by kingstonlee96 ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), which the AI took apart, fitted with joints and textured. No other existing 3D model was used or converted. People set the requirements and reviewed the results.

The Blender scripts are in [`model`](model/PLAN.md). The reference images are not part of this repository; [`model/refs`](model/refs/SOURCES.md) lists them with their sources.

## Material from others

| Material | Source | License |
| --- | --- | --- |
| Vehicle layout and animation files, modified | Bohemia Interactive, [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar), by way of [Andx' Fennek](https://github.com/Andx667/Andx_Fennek) | [Arma Public License](https://www.bohemia.net/community/licenses/arma-public-license) |
| Siren, cut to a loop | Work With Sounds / Konrad Gutkowski, [WWS Policecarsiren](https://commons.wikimedia.org/wiki/File:WWS_Policecarsiren.ogg) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Medical functions, crew movements, other sounds and effects belong to Arma Reforger. The addon refers to them and contains no files from the game.

Faction and crew belong to the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C). The addon depends on that mod and contains none of its files.

Values that could not be found are estimates. They are marked in [plan and data](model/PLAN.md).
