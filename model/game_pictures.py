"""Take the pictures of the running game for the Game Master and the Workbench launcher.
Before: tools/workbench.py start, tool open worlds/GameMaster/GM_Arland.ent, tool play. Make the World Editor window large.
Run: python model/game_pictures.py [previews] [thumbnail], then tools/build_addon.py and import .edds. Always with the Red Crystal"""
import re
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import workbench as wb

PREFABS = "Prefabs/Vehicles/Wheeled/Unimog/"
VEHICLES = ["Unimog_KrKw"]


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


def shot(name, cam, w, h):
    """cam: x y z  tx ty tz  height of the picture in degrees; cut to w x h from the middle"""
    file = wb.PROFILE / "profile" / f"uo_{name}.png"
    for wait in (2, 0.3):      # the first picture still shows coarse models
        file.unlink(missing_ok=True)
        t("cam", cam, wait); t("shot", file.stem)
        size, end = -1, time.time() + 30
        while time.time() < end:
            time.sleep(0.5)
            now = file.stat().st_size if file.exists() else -1
            if now > 0 and now == size:
                break
            size = now
    a = Image.open(file).convert("RGB")
    k = min(a.width / w, a.height / h)
    x, y = int((a.width - w * k) / 2), int((a.height - h * k) / 2)
    return a.crop((x, y, x + int(w * k), y + int(h * k))).resize((w, h), Image.LANCZOS)


ONLY = sys.argv[1:]
for name in VEHICLES:
    truck(name)
    if not ONLY or "previews" in ONLY:
        out = wb.ROOT / "UI/Textures/EditorPreviews/Unimog"
        out.mkdir(parents=True, exist_ok=True)
        shot(name, "5.4 2.4 7.6 0 1.4 -0.1 29", 800, 600).save(out / f"{name}.tif", compression="tiff_lzw")
    if name == VEHICLES[0] and (not ONLY or "thumbnail" in ONLY):
        shot("thumbnail", "5.4 2.3 7.6 0 1.4 -0.1 32", 512, 512).save(wb.ROOT / "thumbnail.png", optimize=True)
