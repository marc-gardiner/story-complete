```json
{
  "id": "scene.meeting-lady-wachter",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.wachterhaus",
  "object": "object.festival-of-blazing-sun",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.meeting-baron-vallakovich",
      "outcome": "baron-assessed"
    }
  ],
  "world_change": [
    {
      "id": "wachter-alliance-offered",
      "description": "Lady Wachter has offered to help the party depose the Baron in exchange for their support of her rule over Vallaki"
    }
  ],
  "secondary_characters": [
    "character.lady-wachter"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The party expects a political opponent to the Baron — probably more reasonable, possibly useful, likely self-interested",
    "fear": "That every powerful figure in Vallaki has an agenda that serves their own survival rather than anyone else's"
  },
  "character_state_after": {
    "emotional": "unsettled",
    "shift": "Lady Wachter is clearly the more rational of the two faction leaders, which makes her devil-worship feel more deliberate and therefore more dangerous than the Baron's sincere delusion"
  },
  "expected_outcomes": [
    {
      "id": "scene.meeting-lady-wachter/o1",
      "outcome": "The party meets Lady Wachter and understands her political position and her proposal"
    },
    {
      "id": "scene.meeting-lady-wachter/o2",
      "outcome": "The party receives a credible, internally coherent case for deposing the Baron with Lady Wachter's support"
    },
    {
      "id": "scene.meeting-lady-wachter/o3",
      "outcome": "The party notices at least one indicator of Lady Wachter's religious practices and understands that her worldview is not simply pragmatic but involves deliberate cultivation of dark power"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-baron-vallakovich"
    ],
    "leads_to": [
      "scene.wachter-offers-alliance"
    ],
    "contrasts_with": [
      "scene.meeting-baron-vallakovich"
    ],
    "rules_in_effect": [
      "rule.dark-powers-corruption"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "politics", "lady-wachter", "npc", "devil-worship"]
}
```

# Scene: Meeting Lady Wachter

## Setup

Wachterhaus is the second-largest private residence in Vallaki, and unlike the Baron's mansion, it does not try to impress. It is simply old and well-maintained, with the particular quality of a house that has been owned by the same family long enough that the house and the family have grown into each other. The furniture is good and old. The candles are quality tallow. The wine that appears, unprompted, at the party's elbow within minutes of arrival is the best they have encountered in Barovia.

Lady Fiona Wachter meets them in the sitting room. She is composed. She was composed before they arrived and she will be composed when they leave, and the composure is not a performance — it is the natural state of someone who has arrived at clarity about the world and found the clarity, however grim, more comfortable than uncertainty.

## The Interaction

Lady Wachter already knows who the party is. She has sources in town. She knew they were coming before they arrived at the door. She mentions this without any particular emphasis, as a courtesy — so they know where they stand.

She begins with the Baron. Her critique of him is measured and entirely accurate: his festival strategy is magical thinking, his enforcement mechanisms have been causing genuine harm to vulnerable townspeople, and his obsession with mandatory happiness has made it impossible to hold genuine political conversation in Vallaki for years. She describes specific cases — families separated, people taken to the stockade for the crime of visible grief during the funeral of a loved one — with the precision of someone who has been keeping records.

Her alternative proposal is equally specific. She has the support of a significant portion of Vallaki's merchant class, some of the guard, and the institutional weight of the Wachter family name, which is older than the Baron's authority. She can remove the Baron from power with less disruption than the party might expect. She needs the party to be the moving piece: to be visibly present during the transition, to manage any martial complications, and to provide the outside authority that allows the townspeople to believe the change is legitimate rather than just a noble coup.

She does not hide her motivations. She wants to run Vallaki. She believes she will run it better than the Baron, which she almost certainly will by most practical measures. She believes that accepting a degree of accommodation with Strahd — not servitude, but acknowledgment of reality — is more survivable than the Baron's denial. She does not say this last part directly, but it is available to inference.

What she does not mention, unless the party creates an opening: the cult rituals she conducts in the basement. The book on the table with a cover the party does not have time to read closely. The specific character of her prayers.

## Expected Outcomes

- **Severity: blocking** — The party meets Lady Wachter and understands her political position and her proposal
- **Severity: blocking** — The party receives a credible, internally coherent case for deposing the Baron with Lady Wachter's support
- **Severity: warning** — The party notices at least one indicator of Lady Wachter's religious practices and understands that her worldview is not simply pragmatic but involves deliberate cultivation of dark power

## When It Goes Wrong

If the party directly challenges Lady Wachter about the cult evidence, she deflects with practiced elegance and the conversation remains cordial but less open. She will not confirm what she is, but she will also not be caught off guard. She simply redirects.

If the party is openly allied with the Baron coming into this meeting, Lady Wachter will still offer the meeting — she does not close doors unnecessarily — but her pitch will be more transactional and less warm. She does not need them to like her.

## World Change

The alliance offer is on the table. Lady Wachter's resources and the Baron's vulnerability are both now known to the party. The decision of who to support — or whether to support anyone — is now live and will be resolved in the next scene.

## Connections

Follows from: `scene.meeting-baron-vallakovich`

Leads to: `scene.wachter-offers-alliance`

Objects involved: `object.festival-of-blazing-sun` (the festival is the primary political fault line; Lady Wachter's opposition to it is central to her pitch)

Rules in effect: `rule.dark-powers-corruption` (Lady Wachter's deal with dark powers is the shadow context for everything she proposes)

Contrasts with: `scene.meeting-baron-vallakovich` (the two faction leaders represent opposite responses to Barovia's reality)
