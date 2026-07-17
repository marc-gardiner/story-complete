```json
{
  "id": "scene.finding-madam-eva",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.tarokka-deck",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.vallaki-journey-begun",
      "outcome": "vallaki-journey-begun"
    }
  ],
  "world_change": [
    {
      "id": "madam-eva-located",
      "description": "The party has found Madam Eva, the Vistani seer who holds the Tarokka deck"
    },
    {
      "id": "tarokka-reading-offered",
      "description": "Madam Eva has offered to conduct a Tarokka reading for the party"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "tarokka",
    "madam-eva"
  ],
  "expected_outcomes": [
    {
      "id": "scene.finding-madam-eva/o1",
      "outcome": "The party has located Madam Eva"
    },
    {
      "id": "scene.finding-madam-eva/o2",
      "outcome": "The party understands that fate moves toward them, that their coming was known and expected"
    },
    {
      "id": "scene.finding-madam-eva/o3",
      "outcome": "The party begins to understand that the world of Barovia operates on deeper rules than the normal world"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.tarokka-reading"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.madam-eva"
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The party seeks guidance — they expect a fortune teller, mysterious but ultimately human, who might offer clues they can act on",
    "fear": "That what they learn will be too vague to use, or will confirm that their situation is hopeless"
  },
  "character_state_after": {
    "emotional": "moved",
    "shift": "Madam Eva's recognition of them — her sense that she has been waiting — removes the party's last illusion that their arrival was accidental; they feel the weight of something larger having moved to put them here"
  }
}
```

# Scene: Finding Madam Eva

## Setup

The party has heard whispers in Vallaki and elsewhere of a Vistani woman named Madam Eva who dwells in a tent at the crossroads or in the ruins of Berez. She is said to be a fortune teller, a seer, someone who can read the future. Some say she was old when Strahd himself was young. Others claim she is neither fully alive nor fully dead, suspended in some state between. The party must search for her—following rumors, asking questions, or simply wandering until they stumble upon her.

## The Interaction

Finding Madam Eva is not difficult if the party is truly seeking her. She wants to be found by them. The journey to find her may take days or weeks, depending on where she dwells and how much the party wanders. Eventually, they find a tent or a wagon, and sitting within is an ancient woman with eyes that contain far more than a single lifetime's worth of knowledge. She smiles when she sees them, as though she has been expecting them.

She speaks little but her words carry weight. She knows who the party is, roughly what they want, and why they have come. She does not demand payment—though she accepts it if offered. She offers, simply, to read the Tarokka deck for them.

## Expected Outcomes

- **Severity: blocking** — The party has located Madam Eva
- **Severity: blocking** — The party understands that fate moves toward them, that their coming was known and expected
- **Severity: warning** — The party begins to understand that the world of Barovia operates on deeper rules than the normal world

## When It Goes Wrong

If the party is disrespectful or aggressive toward Madam Eva, she will refuse the reading. She may also curse them—not with magic, but with words that will later prove prophetic. She can make their path much harder.

If the party tries to steal the Tarokka deck or to use it themselves, they will find that it does not work for them. The cards will give nonsense readings or meaningless shuffles. The deck belongs to Madam Eva and to fate itself.

## World Change

The party has found their way to guidance. Madam Eva has acknowledged their presence and offered her sight. The next step—the Tarokka reading itself—is now possible. Destiny is moving toward its moments.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.tarokka-reading` (the actual reading occurs)
