"""The variable injection contract — `nsm/meta.variable-injection.yaml`.

The meta file is the source of truth (Rule #5) and declares seven scopes. The
serializer implemented five of them and skipped ID-chaining, so
`{{secondary_characters.0.name}}`, `{{preconditions.0.outcome}}` and
`{{connections.leads_to.0}}` survived into serialized prose as raw tokens. These
tests pin all seven, because the resolver is now shared by the serializer and
Continuity's plan builder — a variable that resolves in one and not the other is
exactly the drift this repo treats as a defect.
"""
import pytest

from tools.serialize import resolve_variables

_HEADERS = {
    "character.wolf": {"id": "character.wolf", "name": "The Wolf",
                       "context": {"breath_load": "maximum"}},
    "character.pig-one": {"id": "character.pig-one", "name": "Practical Pig"},
    "location.brick-house": {"id": "location.brick-house", "name": "The Brick House"},
    "object.brick": {"id": "object.brick", "status": "active"},
}

_SCENE = {
    "id": "scene.demo",
    "primary_character": "character.wolf",
    "location": "location.brick-house",
    "object": "object.brick",
    "secondary_characters": ["character.pig-one"],
    "preconditions": [{"source": "scene.earlier", "outcome": "house-built"}],
    "connections": {"leads_to": ["scene.next"], "rules_in_effect": ["rule.integrity"]},
    "pass_threshold": 1.0,
}


def _r(text: str) -> str:
    return resolve_variables(text, _SCENE, _HEADERS)


@pytest.mark.parametrize("template,expected", [
    ("{{self.id}}", "scene.demo"),
    ("{{self.pass_threshold}}", "1.0"),
    ("{{primary_character.name}}", "The Wolf"),
    ("{{character.name}}", "The Wolf"),
    ("{{primary_character.context.breath_load}}", "maximum"),
    ("{{location.name}}", "The Brick House"),
    ("{{object.status}}", "active"),
    ("{{preconditions.0.source}}", "scene.earlier"),
    ("{{preconditions.0.outcome}}", "house-built"),
    ("{{connections.leads_to.0}}", "scene.next"),
    ("{{connections.rules_in_effect.0}}", "rule.integrity"),
    # ID-chaining: index the array to a node ID, then read that node's header.
    ("{{secondary_characters.0.name}}", "Practical Pig"),
])
def test_every_declared_scope_resolves(template, expected):
    assert _r(template) == expected


@pytest.mark.parametrize("template", [
    "{{nonexistent_scope.field}}",
    "{{primary_character.absent_field}}",
    "{{secondary_characters.9.name}}",
    "{{preconditions.9.source}}",
    "{{self.missing}}",
])
def test_unresolvable_variables_are_left_as_written(template):
    """Emptying one produces prose that reads as complete and is not."""
    assert _r(template) == template


def test_text_without_variables_is_untouched():
    assert _r("no variables here") == "no variables here"


def test_multiple_variables_in_one_string():
    assert _r("{{primary_character.name}} vs {{location.name}}") == (
        "The Wolf vs The Brick House"
    )
