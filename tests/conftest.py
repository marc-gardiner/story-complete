"""pytest configuration — put the repo root on sys.path so tests import the
nsm and tools packages exactly the way the installed engine exposes them."""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
