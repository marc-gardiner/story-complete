```json
{
  "id": "location.building-grounds",
  "type": "location",
  "version": "1.0",
  "name": "The Building Grounds",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "system_state": {
    "shelters_built": 0,
    "wolf_arrived": false,
    "pigs_together": true
  },
  "connections": {
    "reached_from": [],
    "leads_to": ["location.straw-house", "location.stick-house", "location.brick-house"],
    "characters_who_visit": ["character.first-pig", "character.second-pig", "character.third-pig"],
    "objects_present": ["object.shelter"],
    "rules_in_effect": ["rule.structural-integrity"]
  }
}
```

# Location: {{self.name}}

## What This Place Is

{{self.name}} is the state of the world before any shelters have been built. The three pigs are still together. They know they must build. They do not yet know the wolf is coming — or they suspect it without certainty. The defining conditions: `shelters_built: {{self.system_state.shelters_built}}`, `wolf_arrived: {{self.system_state.wolf_arrived}}`, `pigs_together: {{self.system_state.pigs_together}}`.

This location is the only point in the story where all three pigs share a decision space. Once they disperse to build, each inhabits a separate location. Once the wolf arrives, the decisions are made. {{self.name}} is the window between "we know what we need to do" and "we are committed to how we will do it."

`rule.structural-integrity` governs this location not because it is being tested — it cannot be tested without a threat — but because it is the rule the pigs are implicitly making decisions against. Whether they know the rule or not, the rule exists. Their material choices will either satisfy it or not. The outcome is already determined by physics; the pigs just do not know it yet.

## The Atmosphere

Open ground. Nothing built. The wolf is not here, but the pigs are not naive — or not all of them are. The question hanging over the location is the question the whole story is about: how much shelter do you build when you don't know how strong the threat will be?

The first pig is eager to be done. The second pig is practical and wants adequate cover with minimal effort. The third pig is building against a threat that may never arrive, and takes longer for that reason. All three approaches are rational under uncertainty. Only one approach survives the test.

## What Is Present Here

- Three pigs, their raw materials, and a shared understanding that the task is "build a shelter"
- The absence of information about the threat magnitude — the pigs cannot query `rule.structural-integrity` directly; they are making bets
- `object.shelter` in an uninstantiated state — the capability exists, but no shelter has been built yet

## How You Arrive

This is the starting location. There is no `reached_from` — the story begins here. The entry conditions of `story.three-pigs-survival` place the pigs at this location with materials available and task understood.

## How You Leave

The pigs disperse. Each goes to their building site. There is no shared path out — each character exits to their own location:
- First pig to `location.straw-house`
- Second pig to `location.stick-house`
- Third pig to `location.brick-house`

The moment of dispersal is the moment the three-pig collaboration ends. From here, the story is three individual choices tested sequentially by the same external condition.
