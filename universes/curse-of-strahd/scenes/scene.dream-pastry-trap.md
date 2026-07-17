```json
{
  "id": "scene.dream-pastry-trap",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.old-bonegrinder",
  "object": "object.dream-pastries",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.old-bonegrinder-approach",
      "outcome": "morgantha-encountered"
    }
  ],
  "world_change": [
    {
      "id": "dream-pastry-consumed",
      "description": "A character or NPC is sedated by dream pastry and requires magical intervention to wake"
    }
  ],
  "secondary_characters": [
    "character.morgantha"
  ],
  "character_state": {
    "emotional": "panicked",
    "expectation": "The party expects a problem they can fight or flee from; this is a problem they cannot do either with",
    "fear": "That the affected person will not wake up; that the dream is consuming them from inside"
  },
  "character_state_after": {
    "emotional": "determined",
    "shift": "The horror of watching someone disappear into a dream has clarified what must be done — Morgantha must be confronted, and the party is no longer uncertain about whether the fight is justified"
  },
  "expected_outcomes": [
    {
      "id": "scene.dream-pastry-trap/o1",
      "outcome": "A party member or NPC is in a dream-induced coma and will not wake through mundane means"
    },
    {
      "id": "scene.dream-pastry-trap/o2",
      "outcome": "The party understands that resolving this requires dealing with Morgantha; staying on the road and waiting is not a viable plan"
    },
    {
      "id": "scene.dream-pastry-trap/o3",
      "outcome": "Any party member who is tempted by the remaining pastries after seeing what has happened to their companion has a problem the party needs to know about"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.old-bonegrinder-approach"
    ],
    "leads_to": [
      "scene.morgantha-confrontation"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.darkness-eternal"
    ]
  },
  "tags": ["curse-of-strahd", "old-bonegrinder", "morgantha", "dream-pastry", "horror", "night-hag"]
}
```

# Scene: The Dream Pastry Trap

## Setup

Someone ate the pie. Maybe it was a party member who could not resist the smell, or a Barovian NPC traveling alongside the party who bought one from Morgantha earlier and saved it. Maybe a child in the group ate one before anyone could stop them. It does not matter how it happened. What matters is that the person who ate it is now unreachable.

## The Interaction

The affected person does not fall unconscious violently. They simply become calm — deeply, unnaturally calm — and then they sit down, and then they sleep. Their face relaxes into an expression of pure contentment. Their breathing slows to something peaceful and slow. They will not wake to sound or touch. They cannot be roused by any conventional means.

The dream they are in is pleasant. From the outside, this is the worst part. They are not suffering. They look more at ease than they have since arriving in Barovia. Pulling them out of that peace feels, somehow, cruel.

But the dream is consuming something. Characters who know the magic involved understand that dream pastries are vessels of soul-harvesting — Morgantha uses the comatose state to feed on her victims' life force slowly, the way a spider leaves its prey wrapped but alive. Left alone long enough, the affected person will stop being a person.

The party must act. Standard restoration magic — lesser restoration, greater restoration — can break the effect if the source is also severed. Severing the source means dealing with Morgantha. Without dealing with Morgantha, the best the party can do is keep the affected person alive while the pie's effect slowly runs its course — and no one knows how long that takes.

The windmill is fifty yards off the road. Its door is unlocked.

## Expected Outcomes

- **Severity: blocking** — A party member or NPC is in a dream-induced coma and will not wake through mundane means
- **Severity: blocking** — The party understands that resolving this requires dealing with Morgantha; staying on the road and waiting is not a viable plan
- **Severity: warning** — Any party member who is tempted by the remaining pastries after seeing what has happened to their companion has a problem the party needs to know about

## When It Goes Wrong

If the party attempts to carry the comatose person to Vallaki and seek help there, they find that healers in Vallaki know what dream pastries are and what they mean. The healer's face falls. They can suppress the effect temporarily but not reverse it. And Morgantha will know, through the dream, that her prey is being moved.

If more than one party member has eaten a pastry and both are now comatose, the remaining party members are in a significantly worse position — they are heading into Morgantha's lair with reduced numbers and a weight to carry.

## World Change

The comatose party member is a hostage in a jail with no walls. Their condition is the crisis that forces the confrontation with Morgantha from a choice into a necessity. The party's relationship to the Old Bonegrinder has shifted from wary avoidance to direct engagement — they are going in, and they are going in angry.

## Connections

Follows from: `scene.old-bonegrinder-approach`

Leads to: `scene.morgantha-confrontation`

Objects involved: `object.dream-pastries` (the mechanism of harm and the reason for the confrontation)

Rules in effect: `rule.dark-powers-corruption` (dream pastries are an instrument of the dark powers' ability to offer comfort as a form of predation), `rule.darkness-eternal`
