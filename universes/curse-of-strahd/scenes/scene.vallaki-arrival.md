```json
{
  "id": "scene.vallaki-arrival",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki",
  "object": "object.village-settlement",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "condition.vallaki-journey-begun",
      "outcome": "vallaki-journey-begun"
    }
  ],
  "world_change": [
    {
      "id": "vallaki-entered",
      "description": "The party is inside Vallaki and subject to the Baron's laws, including mandatory festival participation"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "relieved",
    "expectation": "A walled town suggests safety, order, and resources — the party has been in the dark long enough to want all three",
    "fear": "That the walls are keeping something in as much as keeping something out"
  },
  "character_state_after": {
    "emotional": "uneasy",
    "shift": "The town is walled and populated, which is better than the woods, but the mandatory cheer is a different kind of wrong — not supernatural, but deeply human, and perhaps more difficult to navigate"
  },
  "expected_outcomes": [
    {
      "id": "scene.vallaki-arrival/o1",
      "outcome": "The party enters Vallaki successfully and establishes themselves in the town"
    },
    {
      "id": "scene.vallaki-arrival/o2",
      "outcome": "The party understands that Vallaki is governed by mandatory optimism and that the Baron's political authority is enforced by real consequences"
    },
    {
      "id": "scene.vallaki-arrival/o3",
      "outcome": "The party identifies that the festival requirement is a mechanism for the Baron to demonstrate control, not a genuine attempt to break Strahd's curse"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.meeting-baron-vallakovich",
      "scene.bones-of-st-andral-stolen",
      "scene.rictavio-at-blue-water-inn"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "threshold", "politics", "social"]
}
```

# Scene: Arrival at Vallaki

## Setup

After the village of Barovia — a collection of broken buildings and broken people, barely holding form — Vallaki's walls are startling. They are real walls: stone, maintained, with actual guards at the gate. The road leading to them is marked with signposts. There are other travelers on the road, which means there are other people in this land who move around and have destinations. All of this registers as progress, which is why the party is well inside the gate before they have properly absorbed what they are looking at.

The town of Vallaki is decorated. Every building has bunting. There are posters on walls and fences, all of which say some variation of ALL IS WELL. There is a notice board listing the date, the time of the next mandatory festival, and the penalties for what is described as "malicious unhappiness." The guards who waved the party through the gate are wearing expressions of enforced pleasantness that have the glassy quality of the long practiced and deeply resented.

## The Interaction

The party enters Vallaki in the ordinary way — through the gate, past the guards, into the main street. What strikes them immediately is the forced quality of the atmosphere. People go about their business, but they go about it with their chins up and their smiles maintained. Conversations are conducted at a volume that suggests they know they might be observed. Children play without appearing to enjoy it.

The guards at the gate are helpful, efficient, and very careful about what they say. They inform the party about the upcoming Festival of the Blazing Sun and the requirement to participate. This is not phrased as an invitation. When one party member asks what happens if someone does not participate, the guard's smile becomes slightly more fixed and he repeats that participation is mandatory.

The main street reveals more: a coffin maker's shop, an inn called the Blue Water Inn with actual noise coming from it, a church to St. Andral, a market. These are the amenities of a real town. They are also all operating under the same faint pressure — the sense that normality here is a performance, and the audience is the Baron's enforcers.

## Expected Outcomes

- **Severity: blocking** — The party enters Vallaki successfully and establishes themselves in the town
- **Severity: blocking** — The party understands that Vallaki is governed by mandatory optimism and that the Baron's political authority is enforced by real consequences
- **Severity: warning** — The party identifies that the festival requirement is a mechanism for the Baron to demonstrate control, not a genuine attempt to break Strahd's curse

## When It Goes Wrong

If the party arrives at the gate openly displaying signs of mourning, distress, or any visible negativity, the guards will be more cautious. The party can still enter, but they will be watched. A guard captain may follow them at a discreet distance.

If Ireena is with the party and her identity becomes known, this complicates everything. Strahd's known interest in Ireena makes her a dangerous person to harbor, and the Baron will need to calculate whether the risk is worth the political benefit of appearing to protect her.

## World Change

The party is now inside Vallaki's political system whether they want to be or not. The Baron's rules apply to them. The upcoming festival is on the calendar. The walls that seemed like protection have also become the walls of a box, and the box has a lock on the inside that the Baron holds.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.meeting-baron-vallakovich`, `scene.bones-of-st-andral-stolen`, `scene.rictavio-at-blue-water-inn`

Objects involved: `object.refuge-sought` (Vallaki represents the party's attempt to find a defensible base)

Rules in effect: `rule.eternal-curse` (the curse shapes Vallaki's politics — the Baron's mandatory positivity is a delusional response to it)
