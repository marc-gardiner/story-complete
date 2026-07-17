```json
{
  "id": "scene.izek-confronts-ireena",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.izek-strazni",
  "location": "location.vallaki",
  "object": "object.blinsky-toys",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.blinsky-toy-shop",
      "outcome": "blinsky-connection-discovered"
    },
    {
      "condition": "Ireena Kolyana is present in Vallaki"
    }
  ],
  "world_change": [
    {
      "id": "izek-ireena-sibling-connection-revealed",
      "description": "The party has discovered that Izek Strazni and Ireena Kolyana are biological siblings, separated in childhood after the wolf attack that cost Izek his arm"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "character-revelation",
    "izek"
  ],
  "expected_outcomes": [
    {
      "id": "scene.izek-confronts-ireena/o1",
      "outcome": "The party understands that Izek Strazni and Ireena Kolyana are biological siblings, separated in childhood"
    },
    {
      "id": "scene.izek-confronts-ireena/o2",
      "outcome": "The party now understands that Izek's fixation on Ireena's face has nothing to do with Strahd — it predates Strahd's interest by years, and has a human rather than supernatural origin"
    },
    {
      "id": "scene.izek-confronts-ireena/o3",
      "outcome": "Izek's destabilization, even partial, makes him an unpredictable variable in Vallaki's politics — the Baron's enforcer is now compromised in a way the Baron cannot easily address"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.blinsky-toy-shop"
    ],
    "leads_to": [
      "scene.meeting-baron-vallakovich"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "secondary_characters": [
    "character.ireena-kolyana"
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "The party has seen Ireena's face in Blinsky's dolls and has been watching for whoever commissioned them — finding the Baron's own enforcer is not the answer they expected",
    "fear": "That Izek's reaction to seeing Ireena will be violent and uncontrollable, and that Ireena is in immediate danger from someone the Baron will not restrain"
  },
  "character_state_after": {
    "emotional": "confused",
    "shift": "The sibling revelation reframes Izek from a purely hostile obstacle into something more complicated — he is dangerous and the party cannot trust him, but the compulsion driving his behavior is not Strahd's obsession, it is something older and more human, which makes the danger harder to categorize"
  }
}
```

# Scene: Izek Confronts Ireena

## Setup

The party has already seen the dolls in Blinsky's shop — the same face, repeated across dozens of figures, all of them Ireena. They have been told the orders arrive through a Vistani intermediary but were placed long before Ireena was born. Now, somewhere in Vallaki's streets, Izek Strazni rounds a corner and stops.

He has seen the face before. He has commissioned its likeness obsessively for years without understanding why. Now the face is here, in the street, attached to a living person, and something in Izek breaks open.

He does not attack. He stares. And for a moment the cruelest, most dangerous man in Vallaki looks like a child who has lost something and does not yet have the words to say what.

## The Interaction

Izek does not know what he is feeling. He does not have the framework. He approaches Ireena with an urgency that reads as threatening — his social register is limited to authority and force — and the encounter can deteriorate immediately if the party intervenes incorrectly.

The party can read the situation. An investigation of Izek's history — pressed from him, or sourced from old records, or from Blinsky's knowledge about the commission timeline — reveals that the first doll was ordered the year a child named Izek Strazni lost his arm to a wolf attack. That the same year, a child was taken in by the Kolyana family, an orphan, no family found.

The connection is not difficult once the right questions are asked. The difficulty is that Izek cannot hear it. He does not have the emotional architecture to process that the face he has been trying to hold in miniature for years is his sister's face. The party may understand the truth before either sibling does.

If Ireena approaches him herself — speaks to him instead of away from him — Izek's composure fractures differently. He says nothing coherent. He leaves. And the doll commissions stop.

## Expected Outcomes

- **Severity: blocking** — The party understands that Izek Strazni and Ireena Kolyana are biological siblings, separated in childhood
- **Severity: blocking** — The party now understands that Izek's fixation on Ireena's face has nothing to do with Strahd — it predates Strahd's interest by years, and has a human rather than supernatural origin
- **Severity: warning** — Izek's destabilization, even partial, makes him an unpredictable variable in Vallaki's politics — the Baron's enforcer is now compromised in a way the Baron cannot easily address

## When It Goes Wrong

If the party attacks Izek on sight, the revelation is lost. The encounter becomes a fight with the Baron's enforcer in the middle of Vallaki, which has immediate political consequences regardless of outcome.

If Ireena is not present, the scene does not resolve. Izek will not reveal anything about the dolls under interrogation — he does not consciously understand the connection and cannot explain what he does not know. The revelation requires the physical presence of both siblings.

If the party tells the Baron about Izek's reaction, the Baron will dismiss it — Izek's behavior is not something the Baron examines because Izek's obedience is too useful to question.

## World Change

The party knows the truth: Izek and Ireena are siblings. This knowledge does not resolve the danger Izek represents — he remains loyal to the Baron, capable of violence, and structurally unable to process the relationship. But it recontextualizes the doll obsession and closes the question the Blinsky scene opened. The condition `condition.izek-ireena-connection-revealed` is now true.

## Connections

Follows from: `scene.blinsky-toy-shop` — the party must have already discovered the doll connection to be watching for its source when Izek appears.

Leads to: `scene.meeting-baron-vallakovich` — the encounter with Izek gives the party additional context for the Baron and his enforcement apparatus before they meet him formally.

Object involved: `object.blinsky-toys` — the dolls are the evidential thread that makes the sibling connection visible; the scene resolves the question the toyshop scene opened.

Secondary character: `character.ireena-kolyana` — her physical presence is the trigger; without her in Vallaki, this scene does not occur.

Rules in effect: `rule.strahd-dominion` — Strahd's reach into Vallaki through its political structure makes Izek's loyalty a force Strahd can rely on, even when Izek himself is compromised.
