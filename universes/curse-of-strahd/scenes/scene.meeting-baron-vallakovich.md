```json
{
  "id": "scene.meeting-baron-vallakovich",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.burgomaster-mansion-vallaki",
  "object": "object.festival-of-blazing-sun",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.vallaki-arrival",
      "outcome": "vallaki-entered"
    }
  ],
  "world_change": [
    {
      "id": "baron-assessed",
      "description": "The party understands the Baron as an obstacle, potential asset, or target to be deposed depending on their strategic priorities"
    }
  ],
  "secondary_characters": [
    "character.baron-vallakovich"
  ],
  "character_state": {
    "emotional": "cautious",
    "expectation": "The party hopes the Baron is a reasonable leader who might offer resources and cooperation against Strahd",
    "fear": "That the mandatory festival notices were not exaggeration and the person running this town is genuinely dangerous in a petty, unpredictable way"
  },
  "character_state_after": {
    "emotional": "wary",
    "shift": "The Baron is sincere, which makes him more dangerous than a cynical tyrant — a man who genuinely believes what he is doing is right cannot be argued out of it, only outmaneuvered"
  },
  "expected_outcomes": [
    {
      "id": "scene.meeting-baron-vallakovich/o1",
      "outcome": "The party understands the Baron's governance model and the mandatory festival participation requirement"
    },
    {
      "id": "scene.meeting-baron-vallakovich/o2",
      "outcome": "The party assesses the Baron as a political entity: sincere but dangerous, potentially useful, potentially an obstacle, clearly unable to be reasoned with about his core belief"
    },
    {
      "id": "scene.meeting-baron-vallakovich/o3",
      "outcome": "The party should understand that the Baron's genuine belief in his own methods makes him more inflexible than a corrupt tyrant would be — he cannot be bribed out of his position"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.vallaki-arrival"
    ],
    "leads_to": [
      "scene.festival-preparations",
      "scene.meeting-lady-wachter"
    ],
    "contrasts_with": [
      "scene.meeting-lady-wachter"
    ],
    "rules_in_effect": []
  },
  "tags": ["curse-of-strahd", "vallaki", "politics", "npc", "baron"]
}
```

# Scene: Meeting Baron Vallakovich

## Setup

The burgomaster's mansion is the largest building in Vallaki, positioned at the center of town with the self-importance of a building that knows it is being looked at. Inside, it is over-warm and over-lit — as though the Baron has decided that the darkness outside can be physically opposed with enough candles. The decoration is formal, slightly shabby in the way of inherited wealth maintained without replenishment. There are paintings of previous burgomasters, all stern. There is a taxidermied wolf in the entrance hall with a disturbingly recent-looking wound on its flank.

Baron Vallakovich receives the party in his study. He is standing when they enter, which means he did not sit down before they arrived — he was already waiting for them.

## The Interaction

The Baron is not what the party might have expected from the festival notices and the rigid guards. He is energetic. He talks quickly, with the focused intensity of someone who has thought about a problem from every angle and arrived at certainty. He is, in his own way, charming.

His central proposition is this: Strahd's curse over Barovia is maintained by the unhappiness of the people. Happiness, real and collective and enforced if necessary, will weaken the curse. The festivals are not vanity. They are strategy. He has been holding these festivals every week for years, and he believes, genuinely, that they are working.

He wants the party's participation. He wants their visible participation. New faces showing up and participating enthusiastically sends a message to the people of the town that happiness is achievable, that outsiders see something worth celebrating in Vallaki. He asks for this as a kind of civic duty, framed as an exchange: they get the safety of Vallaki's walls, he gets the social reinforcement he needs.

The darker edge appears when a party member asks about non-participation. The Baron's energy does not decrease. If anything it increases. He explains that malicious unhappiness — by which he means the public expression of doubt, grief, or despair — is a form of sabotage. People who sabotage the collective effort to break the curse are taken to the stockade. This is not cruelty. It is necessity. He says this with complete sincerity.

He is not a villain in his own story. He is a man doing what he believes is the only thing that can save his town, with the tools available to him, at the cost of whatever it costs. The tragedy of the Baron is that he is not entirely wrong about unhappiness and curses — he is just wrong about the solution.

## Expected Outcomes

- **Severity: blocking** — The party understands the Baron's governance model and the mandatory festival participation requirement
- **Severity: blocking** — The party assesses the Baron as a political entity: sincere but dangerous, potentially useful, potentially an obstacle, clearly unable to be reasoned with about his core belief
- **Severity: warning** — The party should understand that the Baron's genuine belief in his own methods makes him more inflexible than a corrupt tyrant would be — he cannot be bribed out of his position

## When It Goes Wrong

If the party challenges the Baron's theory directly — argues that his festivals are not working — he will receive this as the most dangerous kind of sabotage: intelligent sabotage. He will not have them arrested immediately, but they will be under observation from this point forward, and any subsequent infraction will result in immediate stockade time.

If the party agrees too enthusiastically, the Baron may decide they are particularly useful and draft them into festival organization. This is not a bad outcome but it is an entangling one.

If the party includes someone who has lost a loved one recently or is visibly grieving, the Baron will gently but firmly ask them to maintain public composure or remain in their lodgings during festival events.

## World Change

The party has been introduced to Vallaki's internal politics at the source. The Baron's position is now understood. His usefulness and his danger are both clear. The party has enough information to choose between the Baron's faction, Lady Wachter's opposition, and attempted neutrality — though Vallaki will not allow genuine neutrality for long.

## Connections

Follows from: `scene.vallaki-arrival`

Leads to: `scene.festival-preparations`, `scene.meeting-lady-wachter`

Objects involved: `object.festival-of-blazing-sun` (the festival is the Baron's primary mechanism of control and belief)

Contrasts with: `scene.meeting-lady-wachter` (the two faction leaders represent opposite approaches to Vallaki's crisis)
