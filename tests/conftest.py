"""pytest configuration — put the repo root on sys.path so tests import the
nsm and tools packages exactly the way the installed engine exposes them."""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def pytest_configure(config):
    """Register the `scene` marker the Continuity extractor reads.

    A consuming repo declares the same marker to map its tests to spec scenes:

        @pytest.mark.scene("scene.first-data-arrives",
                           asserts=["scene.first-data-arrives/o1"],
                           kind="happy-path", nfr_checks=["rule.no-personal-data"])

    Registered here so the convention this engine ships has a canonical spelling and
    does not arrive as a PytestUnknownMarkWarning in the repo that defines it.
    """
    config.addinivalue_line(
        "markers",
        "scene(scene, asserts=[], kind='', nfr_checks=[]): map this test to a spec "
        "scene and the stable outcome IDs it asserts (docs/CONTINUITY-MANIFEST.md)",
    )
