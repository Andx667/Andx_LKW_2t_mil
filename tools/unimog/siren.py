"""Sound file of the siren: tools/make_siren.py cuts the loop, this the project that plays them (.acp, as the Audio Editor of Workbench writes it). Laid out like the horns of the game, refers to their signals for walls and rooms. Part of tools/build_addon.py"""
from enf import *

EVENT = "SOUND_UNIMOG_SIREN_LP"      # what the script asks for
POINT = "Siren"      # place on the vehicle, SoundPoints in the prefab
RANGE = 900      # m, estimate. Between the game's town siren and horns (230, 170) and a rifle (3300)
SHARED = "Sounds/_SharedData/"
OUT, SOUND, SHADER, BANK, AMP, FREQ, SPACE, WALLS, ROOM = 31755, 30729, 35858, 15364, 36883, 37909, 38940, 32781, 34829


def links(**ports):
    """inputs of a node: p<input>=(node, its output)"""
    return "ins {\n" + indent(nl.join(f'ConnectionsClass connections {{\n id {p[1:]}\n links {{\n  ConnectionClass connection {{\n   id {n}\n   port {o}\n  }}\n }}\n}}' for p, (n, o) in ports.items()), 1) + "\n}"


def node(cls, id_, name, at, body, parent=""):
    return f'{cls}{parent} {{\n id {id_}\n' + (f' name "{name}"\n' if name else "") + f' version {7 if cls == "BankLocalClass" else 4 if cls == "MixerClass" else 5}\n tl {at}\n{indent(body, 1)}\n}}'


def signal(id_, name, at, res, ins, outs, start, top):
    row = lambda key, v: f" {key} {{\n  {v}\n }}\n"
    return f'SignalClass {{\n id {id_}\n name "{name}"\n tl {at}\n res "{res}"\n' + row("inputsport", ins) + row("outputsport", outs) + row("inputvalues", start) + row("inputvaluesmin", " ".join("0" for _ in ins.split())) + row("inputvaluesmax", top) + "}"


def echo(id_, name, at, port, out, inside):
    more = dict(p2=(ROOM, 39)) if inside else {}
    return node("AuxOutClass", id_, name, at, links(p0=(SOUND, 5), p1=(ROOM, port), **more) + f"\npi {{\n {7 if inside else 3} 0\n}}\npu {{\n {6 if inside else 2} 0\n}}\nOSPort {out}")


ECHOES = ((39965, "AuxOut Reverb EXT", 105, 197639, False), (40989, "AuxOut Reverb INT Small", 107, 300039, True), (43037, "AuxOut Reverb INT Medium", 106, 301063, True), (42013, "AuxOut Reverb INT Large", 110, 302087, True))


def siren():
    tones, project = "Sounds/Unimog_Siren.wav", "Sounds/Unimog_Siren.acp"
    if not (ROOT / tones).is_file():
        raise SystemExit(f"{tones} is missing: run tools/make_siren.py first")
    meta(tones, "WAVResourceClass")
    pitch = f'"{{0005FE42A6D80399}}{SHARED}Configs/Frequency/_SharedData/Frequency_DynamicUpdate.conf"'
    parts = {
        "signals": [signal(WALLS, "Signal Occlusion", "0 -528", f"{{D4A1555B02A77EDA}}{SHARED}Signals/Vehicles/Vehicles_Occlusion_OutsideVehicleSource.sig", "45 55 103 111", "74", "0 0 0 0", "1 1 10000 1"),
                    signal(ROOM, "Signal Reverb", "512 0", f"{{76CBB40EF7F227B6}}{SHARED}Signals/Reverb/Reverb_Base.sig", "1 35 112", "39 105 107 106 110", "40 0 0", "100 1 16000")],
        "sounds": [node("SoundClass", SOUND, EVENT, "256 -128", links(p64=(SHADER, 65)) + f'\noutState {OUT}\noutStatePort 17415\ntransformation Offset\noffsetName "{POINT}"')],
        "mixers": [node("MixerClass", OUT, "OutputState", "768 -128", 'res "{B764D803219C775E}Sounds/FinalMix.afm"\n' + links(p17415=(SOUND, 65), **{f"p{o}": (i, 65) for i, _, _, o, _ in ECHOES}))],
        "shaders": [node("ShaderClass", SHADER, "Shader Siren", "0 -128", links(p0=(SPACE, 65), p1=(AMP, 65), p2=(FREQ, 65), p64=(BANK, 65)) + "\npi {\n 7 0\n}\nITD 0")],
        "amplitudes": [node("AmplitudeClass", AMP, "Amplitude Siren", "0 -608", f'curve "1/r"\ninnerRange 4\nouterRange {RANGE}\nslopeFactor 32')],
        "frequency": [node("FrequencyClass", FREQ, "", "0 -336", f"parent {pitch}\n" + links(p4=(WALLS, 74)) + "\npi {\n 16 0\n}\npu {\n 16 0\n}", f" : {pitch}")],
        "banks_local": [node("BankLocalClass", BANK, "Siren", "-256 -128", f'"Loop count" 255\n"Infinite loop" 1\n"Terminate Loop" 0\nSamples {{\n AudioBankSampleClass Sample {{\n  Filename {ref(tones)}\n }}\n}}')],
        "spatialities": [node("SpatialityClass", SPACE, "Spatiality", "0 -688", "spatialFactor 1")],
        "auxOuts": [echo(i, n, f"512 {128 * k + 176}", p, o, inside) for k, (i, n, p, o, inside) in enumerate(ECHOES)]}
    write(project, "AudioClass {\n" + nl.join(f" {k} {{\n{indent(nl.join(v), 2)}\n }}" for k, v in parts.items()) + "\n version 2\n}")
    meta(project, "ACPResourceClass")
    return project
