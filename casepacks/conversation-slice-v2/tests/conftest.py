import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for version in ("v0", "v1", "v2"):
    sys.path.insert(0, str(ROOT / "casepacks" / ("conversation-slice-" + version) / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
