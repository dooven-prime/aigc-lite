import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "casepacks/conversation-slice-v0/src"))
sys.path.insert(0, str(ROOT / "casepacks/conversation-slice-v1/src"))
