"""pytest configuration — add nsm/ and tools/ to sys.path so unit tests can import internal modules."""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "nsm"))
sys.path.insert(0, str(_ROOT / "tools"))
