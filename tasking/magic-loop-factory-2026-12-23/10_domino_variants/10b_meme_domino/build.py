"""
10b_meme_domino/build.py — MEME DOMINO variant wrapper.

No duplicated scene code: this runs 01_domino_droste_3d/build.py in-process with
`--face-dir <this dir>/meme_faces --out-dir <this dir>` injected. The 7 sorted
face images (94% -> 95% -> 96% -> 97% -> 98% -> 99% -> 99.9%, escalating panic)
map onto the front faces of dominoes #1-#7; Domino #8 has NO face image and
keeps the 2-pass 32-bit float Linear EXR Droste portal exactly as in 01 —
that lock is the loop, do not add an 8th face.

  blender -b --factory-startup --python 10_domino_variants/10b_meme_domino/build.py -- --round r1
  blender -b --factory-startup --python 10_domino_variants/10b_meme_domino/build.py -- --round r3
      # r3 = 1080x1920, 360f, 160 adaptive samples + OIDN (harness default)

`--oidn` is accepted and ignored (OIDN Accurate/High is always on in
harness_blender.configure_cycles). Beat frame = 165, same as 01.
Faces: meme_faces/face_01_94pct.png .. face_07_99_9pct.png (720x1080, generated
graphic faces, copyright-safe; see make_faces.py to regenerate).
Audio: audio.wav = synth_audio preset 01_domino_droste_3d, seed 131.
"""

import glob
import os
import runpy
import sys

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
FACTORY_DIR = os.path.dirname(os.path.dirname(THIS_DIR))
BASE_BUILD = os.path.join(FACTORY_DIR, "01_domino_droste_3d", "build.py")
FACE_DIR = os.path.join(THIS_DIR, "meme_faces")


def main():
    faces = sorted(glob.glob(os.path.join(FACE_DIR, "*.png"))
                   + glob.glob(os.path.join(FACE_DIR, "*.jpg")))
    if len(faces) != 7:
        raise SystemExit(
            f"10b needs exactly 7 face images in {FACE_DIR} "
            f"(dominoes #1-#7; #8 is the Droste lock), found {len(faces)}: {faces}")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    argv = [a for a in argv if a != "--oidn"]
    if "--face-dir" not in argv:
        argv += ["--face-dir", FACE_DIR]
    if "--out-dir" not in argv:
        argv += ["--out-dir", THIS_DIR]
    print(f"10b_meme_domino -> 01_domino_droste_3d {' '.join(argv)}")
    sys.argv = [BASE_BUILD, "--"] + argv
    runpy.run_path(BASE_BUILD, run_name="__main__")


if __name__ == "__main__":
    main()
