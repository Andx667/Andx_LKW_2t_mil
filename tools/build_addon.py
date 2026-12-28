"""Write materials, import settings and prefabs of the Unimog.

Usage: python tools/build_addon.py      after model/export_unimog.py and model/bake_surface.py, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
The parts lie in tools/unimog and build on each other in this order: truck, medical, ambulances, gun, flatbeds, command_post, load_trucks, game.
"""
from unimog import game      # the last part, loads all the others

print("done", game.BASE, *game.VEHICLES)
