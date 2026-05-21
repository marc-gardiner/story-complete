"""pytest configuration — add nsm/ to sys.path so unit tests can import internal modules."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "nsm"))
