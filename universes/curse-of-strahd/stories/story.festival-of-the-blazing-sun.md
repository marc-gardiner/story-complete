```json
{
  "id": "story.festival-of-the-blazing-sun",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "vallaki", "politics"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.festival-of-blazing-sun",
    "scene.party-imprisoned-in-vallaki"
  ],
  "entry_conditions": [
    { "condition": "The party is in Vallaki during the festival period" }
  ],
  "world_effects": [
    "Vallaki's political structure is changed — the Baron's rule strengthened, broken, or transferred to Lady Wachter",
    "condition.vallaki-political-crisis is produced"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics", "story.bones-of-st-andral"],
    "leads_to": ["story.krezk-and-the-abbey"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.festival-of-blazing-sun", "beat": "The festival either collapses into visible chaos or is maintained through the party's intervention — either way, the careful political fiction the Baron has sustained shatters in front of the people he has been protecting it from" },
    { "scene": "scene.party-imprisoned-in-vallaki", "beat": "Being thrown in the Baron's cells is the moment the party discovers that compliance and safety are not the same thing in Vallaki — they cooperated, or tried to, and it was not enough; the only way through is through" }
  ]
}
```

# Story: The Festival of the Blazing Sun

The Festival of the Blazing Sun is mandatory, as all the Baron's festivals are. It is also the one where everything comes apart. Whether through sabotage, genuine accident, or the accumulated weight of a population that has been performing happiness under duress for too long, the festival becomes the crisis that restructures Vallaki's political order. The party is in the middle of it, possibly imprisoned for something they did or did not do, watching the Baron's constructed reality collapse in real time. What comes after — a renewed grip, a transfer of power to Lady Wachter, or genuine chaos — depends on what the party has done throughout the arc.

## Scenes

1. `scene.festival-of-blazing-sun` — The mandatory festival arrives; the Baron's grip on Vallaki either holds or breaks
2. `scene.party-imprisoned-in-vallaki` — The party finds themselves in the Baron's cells, the consequence of Vallaki's political instability

## What This Story Is About

Systems and their failure modes. The Baron's happiness mandate is a coping mechanism that became a political structure that became a tyranny. The festival is the stress test that exposes what was always underneath it. This story is about the moment an unsustainable thing reaches the end of its sustainability — and the question of what survives the failure. Lady Wachter's alternative is not obviously better; it is simply different in its corruption. The party's choices throughout this arc determine which version of Vallaki they leave behind.

## Why It Matters

The festival is the arc's punctuation mark. Everything in `story.vallaki-politics`, `story.bones-of-st-andral`, and the Van Richten and Arabelle threads has been building toward this detonation. Resolving it produces `condition.vallaki-political-crisis`, which shapes the political landscape the party moves through in later stories. More importantly, being imprisoned forces the party out of the role of political observers and into the role of people with something at stake in Vallaki's outcome. You cannot stay neutral from a cell.

## Connections

Follows from: `story.vallaki-politics` (the political tensions must be established first), `story.bones-of-st-andral` (the church's status affects the crisis)

Leads to: `story.krezk-and-the-abbey` (Vallaki resolved, the party moves west)
