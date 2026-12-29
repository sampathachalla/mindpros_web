"""The way out of the PC across the desk (crossing_s01.py) in the desk look of master v054: same camera and light, only the
render settings of the desk pictures (look_desk_v052.py, render) are added. The .blend is never saved.
  blender -b MW_P00_Master_v054.blend --factory-startup -P crossing_v054.py -- OUT_DIR WIDTH HEIGHT SAMPLES COUNT [1-120] [phone]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crossing_s01 as X  # noqa: E402
import look_desk_v052 as L  # noqa: E402

cycles = X.K.cycles


def desk_cycles(w, h, samples):
    cycles(w, h, samples)
    L.render()


X.K.cycles = desk_cycles
X.main()
