"""Take the pictures of the running game for the Game Master, the Workbench launcher, the guide and the Workshop page.
Before: close every other Workbench (with the graphics memory full, textures stay coarse and dark), tools/workbench.py start, tool open worlds/GameMaster/GM_Arland.ent, tool play. Make the World Editor window as wide as possible before play, at least 1400 pixels.
Run: python model/game_pictures.py [previews] [thumbnail] [front] [box] [cab] [night] [details] [flatbed] [covers] [gun] [canvas] [loads] [bat] [command] [engineers] [maintenance]      without names: all.
After previews: tools/build_addon.py and import .edds. Always with the Red Crystal"""
import math
import re
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import workbench as wb

PREFABS = "Prefabs/Vehicles/Wheeled/Unimog/"
VEHICLES = ["Unimog_KrKw", "Unimog_Flatbed_Troops", "Unimog_Flatbed_Troops_MG3", "Unimog_Flatbed_Supplies", "Unimog_Flatbed_Supplies_MG3", "Unimog_BAT", "Unimog_Command", "Unimog_Engineers", "Unimog_Maintenance"]
BAT, COMMAND, ENGINEERS, MAINTENANCE = VEHICLES[5:]
TROOPS, TROOPS_MG3, SUPPLIES = VEHICLES[1:4]


def t(cmd, arg="", wait=0.0):
    r = wb.tool(cmd, arg, 60)
    time.sleep(wait)
    return r


def truck(name):
    guid = re.search(r"\{[0-9A-F]{16}\}", (wb.ROOT / f"{PREFABS}{name}.et.meta").read_text()).group(0)
    t("clear", "", 0.5)
    for _ in range(30):      # right after "tool play" the world is still loading
        r = t("spawn", f"{guid}{PREFABS}{name}.et 2960 1640 200", 0.5)
        if "spawned" in r:
            break
        time.sleep(1)
    else:
        sys.exit(f"{name}: {r}")
    t("time", "14"); t("weather", "Clear"); t("user", "-12 0 -25"); t("gm", "Unimog", 8)
    t("drive", "1 0 0 1", 3)      # wakes the truck, so that it stands on its wheels


def grab(name):
    file = wb.PROFILE / "profile" / f"uo_{name}.png"
    file.unlink(missing_ok=True)
    t("shot", file.stem)
    size, end = -1, time.time() + 30
    while time.time() < end:
        time.sleep(0.5)
        now = file.stat().st_size if file.exists() else -1
        if now > 0 and now == size:
            break
        size = now
    return Image.open(file).convert("RGB")


def cut(a, w, h, y=0.5):
    """Largest section with the wanted shape, y: 0 top, 1 bottom"""
    k = min(a.width / w, a.height / h)
    x, y = int((a.width - w * k) / 2), int((a.height - h * k) * y)
    return a.crop((x, y, x + int(w * k), y + int(h * k))).resize((w, h), Image.LANCZOS)


def save(a, path, w, h, y=0.5):
    path.parent.mkdir(parents=True, exist_ok=True)
    cut(a, w, h, y).save(path, quality=88, optimize=True, progressive=True)


def shot(name, cam, w, h):
    """cam: x y z  tx ty tz  height of the picture in degrees; cut to w x h from the middle, the same in a window of any shape"""
    *place, angle = cam.split()
    a = grab(name)
    part = min(1, a.width * h / (w * a.height))      # share of the window's height that is left after the cut
    angle = math.degrees(2 * math.atan(math.tan(math.radians(float(angle) / 2)) / part))
    for wait in (2, 0.3):      # the first picture still shows coarse models
        t("cam", " ".join(place) + f" {angle:.2f}", wait); a = grab(name)
    return cut(a, w, h)


DOCS, SHOP = wb.ROOT.parent / "docs/images", wb.ROOT.parent / "workshop"
BW = "Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_"
SOLDIER = {"crewman": "{F75723B07DC7667B}" + BW + "Crewman.et", "medic": "{6B2DA1277F16C6B7}" + BW + "Medic.et", "rifleman": "{9A5161184FEEEDBF}" + BW + "Rifleman.et"}


def soldier(kind):
    t("soldier", SOLDIER[kind])


def crew(**seats):
    """kind of soldier = seats"""
    for kind, places in seats.items():
        soldier(kind)
        for seat in places:
            t("crew", str(seat), 1.2)
            t("rest", "park")      # a driver releases the brake, the truck would roll down the meadow


def act(name):
    line = next(x for x in t("actions").splitlines() if f"'{name}" in x and "allowed true" in x)
    t("act", line.split()[0], 3)


def shop(name, cam):
    save(shot(name, cam, 1920, 1080), SHOP / f"{name}.jpg", 1920, 1080)


def guide(name, cam, number=None):
    """Guide 1400 x 875; with a number also for the Workshop page"""
    save(shot(name, cam, 1400, 875), DOCS / f"{name}.jpg", 1400, 875)
    if number:
        shop(f"{number}_{name.replace('-', '_')}", cam)


MIRROR = "-0.45 2.1 0.95 -1.23 2.2 1.56 28"      # from the driver's eyes to the left mirror


def previews():
    for name in VEHICLES:
        truck(name)
        if "Supplies" in name:      # canvas down, so that the load shows
            t("canvas", "0", 1); t("supplies", "on", 1); t("supplies", "400", 2)
        shot(name, "5.4 2.4 7.6 0 1.4 -0.1 29", 800, 600).save((wb.ROOT / "UI/Textures/EditorPreviews/Unimog") / f"{name}.tif", compression="tiff_lzw")


def thumbnail():
    truck(VEHICLES[0])
    shot("thumbnail", "5.4 2.3 7.6 0 1.4 -0.1 32", 512, 512).save(wb.ROOT / "thumbnail.png", optimize=True)


def front():
    truck(VEHICLES[0]); crew(crewman=(0, 1))
    guide("krkw", "5.6 2.3 7.9 0 1.45 -0.1 27", "01"); shop("preview", "5.6 2.3 7.9 0 1.45 -0.1 27")
    save(shot("hero", "5.6 2.3 7.9 0 1.45 -0.1 27", 1800, 1012), DOCS / "hero.jpg", 1800, 1012)


INSIDE = "0.1 2.35 -4.3 0 1.85 -1 58"


def box():
    """From behind and inside: four lying, bench on one side, six seated"""
    truck(VEHICLES[0]); t("user", "0 0 -4.4", 1); act("Open rear doors"); t("room", "1"); t("user", "-12 0 -25", 1)
    guide("rear-open", "4.4 2.5 -7.4 0 1.65 -1.2 34", "02")
    crew(rifleman=(2, 3, 4, 5), medic=(6,))
    guide("four-lying", INSIDE, "03")
    guide("medic", "0.95 2.45 -0.45 -0.15 1.95 -0.9 80")
    truck(VEHICLES[0]); t("user", "0 0 -4.4", 1); act("Open rear doors"); t("room", "1"); t("user", "-12 0 -25", 1)
    t("seating", "1", 3); guide("bench-left", INSIDE)
    t("seating", "3", 3); crew(rifleman=range(7, 13), medic=(6,))
    guide("six-seated", INSIDE, "04")


def first_person(seat):
    t("crew", str(seat), 3); t("me", "", 3)
    for _ in range(3):
        if "false" in t("gm", "close", 2):
            break


def cab():
    """From the eyes of the driver"""
    truck(VEHICLES[0]); soldier("crewman"); first_person(0)
    save(grab("driver"), DOCS / "driver.jpg", 1400, 875, 0.8); save(grab("driver"), SHOP / "05_driver.jpg", 1920, 1080, 0.8)
    t("gm", "Unimog", 3)
    guide("mirror", MIRROR, "08")


def brightest(name, cam, w, h, tries=9):
    """The blue lights turn: of several pictures the one with most light"""
    from PIL import ImageStat
    a = [shot(name, cam, w, h) for _ in range(tries)]
    return max(a, key=lambda i: ImageStat.Stat(i).sum[2])


def night():
    """At dusk: at night there is nothing to see but the lamps"""
    truck(VEHICLES[0]); crew(crewman=(0, 1)); t("time", "20.25"); t("beacons", "1", 5)
    a = brightest("blue-lights", "5.0 2.0 7.6 0 1.6 0 30", 1920, 1080)
    save(a, SHOP / "06_blue_lights.jpg", 1920, 1080); save(a, DOCS / "blue-lights.jpg", 1400, 875)
    truck(VEHICLES[0]); t("time", "20.3"); t("lights", "SearchLight", 5)
    guide("blackout", "0.3 0.9 -6.2 0 1.05 -2.9 30")


def details():
    truck(VEHICLES[0]); t("user", "3.4 0 -0.2", 1); act("Open side door"); t("user", "-12 0 -25", 1)
    guide("side-door", "4.6 2.0 1.6 0.9 1.7 -0.1 42", "07")
    t("tape", "1", 1); guide("plate-tape", "1.5 1.8 5.0 0.45 1.45 2.4 30")


def flatbed():
    """The troop truck from outside"""
    truck(TROOPS); crew(crewman=(0, 1), rifleman=range(2, 10)); t("canvas", "0", 2)
    guide("flatbed-troops", "5.6 2.6 7.9 0 1.45 -0.1 27", "09")
    truck(TROOPS_MG3); act("Put up blue flag"); guide("convoy-flag", "-4.5 1.9 4.2 -0.75 1.45 1.8 28", "13")      # from the side the wind blows the flag open


def covers():
    truck(TROOPS); t("covers", "1", 2); guide("window-covers", "-3.6 2.2 6.3 -0.2 1.55 1.2 28")


def gun():
    truck(TROOPS_MG3); crew(crewman=(0, 9))
    guide("mg3", "2.4 3.6 3.7 0.35 2.95 1.15 27", "10")
    truck(TROOPS_MG3); soldier("crewman"); first_person(9)
    save(grab("mg3-gunner"), DOCS / "mg3-gunner.jpg", 1400, 875, 0.8)
    t("cam", "-0.75 3.65 1.75 0.33 3.08 1.15 34", 2); t("input", "TurretReload 1 0.3", 3.9)      # the only way to a reload that takes its time is the key of a player
    save(grab("mg3-reload"), DOCS / "mg3-reload.jpg", 1400, 875)
    t("gm", "Unimog", 3)


def canvas():
    """Rear views in the morning, when the sun lights the rear"""
    truck(TROOPS); t("time", "7.5"); t("canvas", "1", 2); guide("canvas-up", "4.6 2.6 -7.4 0 1.6 -0.6 34")
    t("canvas", "3", 2); guide("canvas-sides", "4.6 2.6 -7.4 0 1.6 -0.6 34", "11")
    t("canvas", "0", 1); t("canvas", "1", 1); t("camouflage", "1", 2); guide("canvas-camouflage", "4.6 2.6 -7.4 0 1.6 -0.6 34")


def loads():
    truck(SUPPLIES); t("time", "7.5"); t("canvas", "0", 1); t("supplies", "on", 1); t("supplies", "400", 2)
    guide("flatbed-supplies", "4.4 2.9 -6.6 0 1.5 -0.7 34", "12")
    truck(TROOPS); t("time", "7.5"); t("canvas", "0", 1); act("Open tailgate"); act("Open side board"); act("Open side board"); guide("boards-open", "4.8 2.9 -6.4 0 1.2 -0.8 38")


def bat():
    truck(BAT); crew(crewman=(0, 1)); guide("bat", "5.6 2.3 7.9 0 1.45 -0.1 27", "14")
    truck(BAT); t("user", "0 0 -4.4", 1); act("Open rear doors"); t("room", "1"); t("user", "-12 0 -25", 1)
    guide("bat-inside", INSIDE)


def command():
    truck(COMMAND); guide("command-packed", "5.6 2.6 7.9 0 1.45 -0.1 27")
    t("time", "9.5"); t("station", "1", 11); guide("command-post", "-7.9 2.4 -12.2 0.8 5.2 -0.8 49", "15")
    t("room", "1"); guide("command-inside", "-0.9 2.75 -2.3 0 1.95 -0.9 75")


def engineers():
    truck(ENGINEERS); t("time", "9.5"); guide("engineers", "-4.8 2.6 -6.8 0 1.5 -0.6 36", "16")


def maintenance():
    truck(MAINTENANCE); t("time", "9.5"); t("station", "1", 8); t("beacons", "1", 2)
    a = brightest("maintenance", "-3.6 2.4 -7.8 0 1.5 -0.9 36", 1920, 1080, 4)
    save(a, SHOP / "17_maintenance.jpg", 1920, 1080); save(a, DOCS / "maintenance.jpg", 1400, 875)
    guide("maintenance-inside", "-0.1 2.05 -2.9 0 1.7 -1 60")


ALL = (previews, thumbnail, front, box, cab, night, details, flatbed, covers, gun, canvas, loads, bat, command, engineers, maintenance)
if __name__ == "__main__":
    t("stop", "", 1) if "restart" in sys.argv else None
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
