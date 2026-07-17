```json
{
  "id": "scene.vallaki-political-resolution",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki",
  "object": "object.village-settlement",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.6,
  "preconditions": [
    {
      "source": "scene.wachter-offers-alliance",
      "outcome": "vallaki-allegiance-declared"
    }
  ],
  "world_change": [
    {
      "id": "vallaki-political-stance-set",
      "description": "The party has committed to a political position in Vallaki: backing the Baron, accepting Wachter's alliance, or navigating as neutral actors",
      "outcome_type": "signal"
    },
    {
      "id": "baron-standing-determined",
      "description": "The Baron's rule is reinforced (party aligned with him) or explicitly under threat (party allied with Wachter); the political trajectory toward the festival crisis is established",
      "outcome_type": "state-change"
    },
    {
      "id": "vallaki-anchor-established",
      "description": "The party has a foothold in Vallaki — a faction that will vouch for them, provide shelter, or at minimum not actively work against them during the festival arc",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "politics",
    "choice"
  ],
  "expected_outcomes": [
    {
      "id": "scene.vallaki-political-resolution/o1",
      "outcome": "Party signals their political position (pro-Baron, pro-Wachter, or explicit neutrality)"
    },
    {
      "id": "scene.vallaki-political-resolution/o2",
      "outcome": "A faction anchor is established: somewhere to return to, someone who owes them something"
    },
    {
      "id": "scene.vallaki-political-resolution/o3",
      "outcome": "The stage is set for the festival arc and its consequences"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.wachter-offers-alliance"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.baron-vallakovich",
    "character.lady-wachter",
    "character.izek-strazni"
  ],
  "character_state": {
    "emotional": "calculating",
    "expectation": "The party knows they cannot be in Vallaki long without choosing a side — staying neutral is itself a position, and both factions will test it before long",
    "fear": "That the choice they make here will harden into consequences they cannot undo; that backing either faction means absorbing that faction's costs"
  },
  "character_state_after": {
    "emotional": "committed",
    "shift": "The decision is made. The party knows whose house they will sleep in, whose guards will not stop them at the gates, and whose enemies they have quietly made. Vallaki is still a town under Strahd's shadow, but it is now a town they have a position in — however uncomfortable that position may be."
  }
}
```

# Scene: Vallaki — Political Resolution

The party's time in Vallaki comes to a resting point. The two factions — Baron Vallakovich's compulsory optimism and Lady Wachter's cold pragmatism — have both made their cases. Now the party must signal, explicitly or through action, where they stand.

Backing the Baron means cooperating with his festival machinery, tolerating Izek Strazni, and benefiting from the Baron's grudging protection while it holds. It will not hold past the festival.

Accepting Wachter's alliance means being available as instruments of the coup she is planning, receiving her hospitality and her intelligence, and implicitly endorsing a faction that worships devils and keeps her husband's corpse under a gentle repose spell in the master bedroom.

Staying neutral means being watched by both sides, trusted by neither, and free to act — at the cost of having no anchor in a town they will need to return to.

Whatever they decide, the political geometry of Vallaki is now legible. The party knows who will help them and who will not, and why.

## Setup

- Lady Wachter's offer from the previous scene is still on the table
- The Baron has either been charmed by the party or is suspicious of them
- The festival crisis is approaching — this scene closes the window on purely observational politics

## Expected Outcomes

- Party signals their political position (pro-Baron, pro-Wachter, or explicit neutrality)
- A faction anchor is established: somewhere to return to, someone who owes them something
- The stage is set for the festival arc and its consequences

## When It Goes Wrong

- The party alienates both factions simultaneously — they are watched by Izek and by Ernst Larnak simultaneously, with no allies in Vallaki at all
- The party accepts Wachter's offer and she immediately tests them with a task that crosses a moral line
- The Baron discovers the party has been meeting with Wachter and has them brought before him
