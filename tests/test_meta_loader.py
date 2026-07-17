"""A meta file that cannot be parsed is fatal (BR-G16).

The distinction under test is malformed vs. missing. They are not the same case and
must not have the same behaviour:

  missing    → yields nothing, callers fall back. Deliberate: an engine installed
               without a spec file should degrade its guarantee, not crash.
  malformed  → raises. The file is here and says something the engine cannot read;
               reading it as empty does not skip a node, it disables a check while the
               universe reports clean.
"""
import pytest

from nsm._common import (
    MetaFileError,
    _load_yaml_sections,
    _load_yaml_sections_iter,
)


VALID = """\
id: meta.test
version: "1.0"
---
enum_values:
  status: [active, draft]
"""

# `usage:` written as a bare comma-separated list of quoted strings — not a YAML
# sequence. This is the real defect: it is what made five of the seven sections of
# meta.domain-vocabulary.yaml unreadable while the engine reported nothing.
MALFORMED = """\
id: meta.test
version: "1.0"
---
terms:
  signal:
    usage: "a", "b", "c"
"""


def _write(tmp_path, text, name="meta.test.yaml"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


class TestMalformedIsFatal:
    def test_malformed_section_raises(self, tmp_path):
        with pytest.raises(MetaFileError):
            list(_load_yaml_sections_iter(_write(tmp_path, MALFORMED)))

    def test_error_names_the_file(self, tmp_path):
        with pytest.raises(MetaFileError, match="meta.test.yaml"):
            _load_yaml_sections(_write(tmp_path, MALFORMED))

    def test_error_carries_the_parse_failure(self, tmp_path):
        """The author has to be told what is wrong, not just that something is."""
        with pytest.raises(MetaFileError) as exc:
            _load_yaml_sections(_write(tmp_path, MALFORMED))
        assert exc.value.__cause__ is not None
        assert "not valid YAML" in str(exc.value)

    def test_merged_loader_does_not_return_a_partial_registry(self, tmp_path):
        """The defect in one assertion.

        Before BR-G16 this returned {'id': ..., 'version': ...} — the valid sections,
        silently missing the one that failed. A caller asking for `terms` got nothing
        back and could not tell that from a file which declares no terms.
        """
        with pytest.raises(MetaFileError):
            _load_yaml_sections(_write(tmp_path, MALFORMED))


class TestMissingStillDegrades:
    def test_missing_file_yields_nothing(self, tmp_path):
        assert list(_load_yaml_sections_iter(tmp_path / "nope.yaml")) == []

    def test_missing_file_merges_to_empty(self, tmp_path):
        assert _load_yaml_sections(tmp_path / "nope.yaml") == {}


class TestValidIsUnaffected:
    def test_valid_multi_section_file_merges(self, tmp_path):
        data = _load_yaml_sections(_write(tmp_path, VALID))
        assert data["id"] == "meta.test"
        assert data["enum_values"]["status"] == ["active", "draft"]

    def test_empty_sections_are_skipped_not_fatal(self, tmp_path):
        """An empty chunk between --- delimiters parses to None. That is normal."""
        text = "id: meta.test\n---\n\n---\nenum_values:\n  status: [active]\n"
        data = _load_yaml_sections(_write(tmp_path, text))
        assert data["id"] == "meta.test"
        assert data["enum_values"]["status"] == ["active"]


class TestShippedMetaFilesParse:
    """Every meta file in the engine parses. This is the regression the rule protects."""

    def test_all_meta_files_load(self):
        from pathlib import Path
        nsm = Path(__file__).resolve().parent.parent / "nsm"
        metas = sorted(nsm.glob("meta.*.yaml"))
        assert metas, "no meta files found — wrong path?"
        for m in metas:
            _load_yaml_sections(m)  # raises MetaFileError if any section is malformed
