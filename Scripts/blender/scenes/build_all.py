"""Build every scene layout, one Blender process at a time.

Each loc_<name>.py resets Blender, builds its location at true scale from jaladhi_constants.py,
renders its shots with Workbench into Renders/blender/scenes/<name>/, makes a contact sheet and
saves a .blend. This runs them one after another (never in parallel) and prints a summary.

Run:  python3 Scripts/blender/scenes/build_all.py            (960 x 540 renders)
      python3 Scripts/blender/scenes/build_all.py --fast     (480 x 270, for quick checks)
      python3 Scripts/blender/scenes/build_all.py --only palm,market_steps
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "Renders", "blender", "scenes")

# In story order: the dive, home, the Palm, the market, the steps, the slipway, the Gate, the joy ride.
LOCATIONS = ["stone_hand", "neela_house", "palm", "market", "market_steps", "slipway", "descent_gate", "joyride"]


def main():
    fast = "--fast" in sys.argv
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    failed = []
    for loc in LOCATIONS:
        if only and loc not in only:
            continue
        t = time.time()
        cmd = [sys.executable, os.path.join(HERE, f"loc_{loc}.py")] + (["--fast"] if fast else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        tail = [ln for ln in r.stdout.splitlines() if ln.startswith(f"[{loc}]")]
        print(f"{loc:14s} {'ok ' if r.returncode == 0 else 'FAILED'} {time.time() - t:5.0f}s  {tail[-1] if tail else ''}")
        if r.returncode != 0:
            failed.append(loc)
            print(r.stderr[-2000:])
    total = {"slots": 0, "shots": 0, "plans": 0, "chars": 0}
    for loc in LOCATIONS:
        p = os.path.join(OUT, loc, "manifest.json")
        if os.path.exists(p):
            m = json.load(open(p))
            for k in total:
                total[k] += len(m[k])
    print(f"total: {total['slots']} slots, {total['shots']} shots, {total['plans']} plan views, "
          f"{total['chars']} character marks; contact sheets in {OUT}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
