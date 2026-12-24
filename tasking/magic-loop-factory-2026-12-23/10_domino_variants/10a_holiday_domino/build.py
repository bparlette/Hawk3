"""
10a_holiday_domino/build.py — HOLIDAY DOMINO variant wrapper.

No duplicated scene code: this runs 01_domino_droste_3d/build.py in-process with
`--theme holiday --out-dir <this dir>` injected (alternating crimson/emerald
lacquer dominoes, 24k gold pips + center bar, Domino #8 keeps the 2-pass EXR
Droste lock). All other CLI args pass through untouched:

  blender -b --factory-startup --python 10_domino_variants/10a_holiday_domino/build.py -- --round r1
  blender -b --factory-startup --python 10_domino_variants/10a_holiday_domino/build.py -- --round r3
      # r3 = 1080x1920, 360f, 160 adaptive samples + OIDN (harness default)

`--oidn` is accepted and ignored (OIDN Accurate/High is always on in
harness_blender.configure_cycles). Beat frame = 165, same as 01.
Audio: audio.wav = synth_audio preset 01_domino_droste_3d, seed 121.
"""

import os
import runpy
import sys

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
FACTORY_DIR = os.path.dirname(os.path.dirname(THIS_DIR))
BASE_BUILD = os.path.join(FACTORY_DIR, "01_domino_droste_3d", "build.py")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    argv = [a for a in argv if a != "--oidn"]
    if "--theme" not in argv:
        argv += ["--theme", "holiday"]
    if "--out-dir" not in argv:
        argv += ["--out-dir", THIS_DIR]
    print(f"10a_holiday_domino -> 01_domino_droste_3d {' '.join(argv)}")
    sys.argv = [BASE_BUILD, "--"] + argv
    runpy.run_path(BASE_BUILD, run_name="__main__")


if __name__ == "__main__":
    main()
