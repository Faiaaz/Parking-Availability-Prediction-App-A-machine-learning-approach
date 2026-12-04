from pathlib import Path
import sys
import os

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
ROOT = Path(__file__).resolve().parent
V1 = ROOT.parent / "external_validation"
DATA = ROOT.parents[1] / "data/external/phase4"
OUT = ROOT / "results"
sys.path.insert(0, str(V1))
from run_external import check_frozen, level, anchor, select_panel
from prepare_external import hashfile
