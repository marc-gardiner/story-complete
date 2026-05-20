```json
{
  "id": "story.bones-of-st-andral",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "vallaki", "side-quest"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.bones-of-st-andral-stolen",
    "scene.bones-recovered",
    "scene.bones-returned-to-church"
  ],
  "entry_conditions": [
    { "condition": "The party has entered Vallaki and been to St. Andral's Church" }
  ],
  "world_effects": [
    "St. Andral's Church is either a secure sanctuary or a defiled ruin",
    "The coffin maker Henrik is exposed as a collaborator or escapes",
    "condition.bones-returned or condition.bones-stolen is the terminal state"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.festival-of-the-blazing-sun"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.bones-of-st-andral-stolen", "beat": "The party learns that Vallaki's only guaranteed sanctuary has been quietly undermined — the horror is not a monster but a frightened man who made a deal, and the church's holiness is now a ticking clock" },
    { "scene": "scene.bones-recovered", "beat": "Tracking the bones to Henrik's coffin shop puts the party face to face with the human cost of Strahd's network — Henrik is not evil, he was coerced, and the party must decide what to do with a collaborator who is also a victim" },
    { "scene": "scene.bones-returned-to-church", "beat": "Returning the relics is an act of restoration in a land that has almost forgotten what restoration feels like — the sanctuary is whole again, which matters less for its magical properties than for what it means to Father Lucian and his congregation" }
  ]
}
```

# Story: The Bones of Saint Andral

St. Andral's Church in Vallaki is one of the few places in all of Barovia where Strahd's servants cannot enter uninvited — the sacred bones of Saint Andral buried beneath the altar maintain that protection. When a gravedigger's inadvertent disclosure leads to the bones being stolen on behalf of Strahd's vampiric servants, the party has a narrow window to recover them before the consecration fails entirely and the church becomes just another building. The quest leads to Henrik the coffin maker, who did not want to be part of any of this and may not survive the party's interrogation.

## Scenes

1. `scene.bones-of-st-andral-stolen` — The party learns the church's holy protection has been secretly compromised
2. `scene.bones-recovered` — The party traces the theft to Henrik's coffin shop and recovers the relics
3. `scene.bones-returned-to-church` — The bones are restored beneath the altar and the church's sanctuary is renewed

## What This Story Is About

The texture of Strahd's control. He does not always act directly. Sometimes he merely creates conditions — a frightened carpenter, a greedy vampire spawn, a child who said the wrong thing to the wrong person — and lets the dominoes fall. The bones quest shows the party how thoroughly Strahd has infiltrated ordinary life in Barovia. His servants are not confined to the castle; they are in the coffin shop, they are listening at church confessionals, they are everywhere the party might go for shelter.

## Why It Matters

The church is one of the few safe resting places available in Vallaki. Whether it survives intact or is defiled determines the logistical and emotional landscape of everything that follows in the city. More importantly, this story establishes the pattern of Strahd's indirect manipulation — a pattern the party will need to recognize and counter throughout the campaign. Failing this quest does not end the campaign; it ends the safety net and raises the stakes for every subsequent night spent in Vallaki.

## Connections

Follows from: `story.vallaki-politics` (the party must be in Vallaki with access to the church)

Leads to: `story.festival-of-the-blazing-sun` (the church's status affects the political fallout of the festival)
