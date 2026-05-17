```json
{
  "id": "story.three-pigs-survival",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "story_type": "core-journey",
  "owned_by": "story-team",
  "character": "character.third-pig",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "scenes": [
    "scene.pigs-choose-materials",
    "scene.wolf-challenges-straw-house",
    "scene.wolf-challenges-stick-house",
    "scene.wolf-challenges-brick-house",
    "scene.aftermath-in-the-brick-house"
  ],
  "entry_conditions": [
    { "condition": "all three pigs have built their shelters" },
    { "condition": "the wolf exists and is hungry" }
  ],
  "world_effects": [
    "two shelters have been destroyed",
    "all three pigs are alive in the brick house",
    "the wolf's breath_load capability is now known: 3",
    "rule.structural-integrity has been empirically validated across three variants",
    "the effective minimum shelter requirement is material_strength > 3"
  ],
  "emotional_arc": [
    {
      "scene": "scene.pigs-choose-materials",
      "beat": "investment — three different bets placed against an unknown threat; the third pig built beyond what could be proven necessary"
    },
    {
      "scene": "scene.wolf-challenges-straw-house",
      "beat": "reckoning — the first bet was placed and lost; what felt sufficient was not; the world now has a measured threat"
    },
    {
      "scene": "scene.wolf-challenges-stick-house",
      "beat": "confirmation — a harder bet, the same result; the moment of hope made the collapse worse"
    },
    {
      "scene": "scene.wolf-challenges-brick-house",
      "beat": "test — the house was built for this moment; the pigs inside do not know the math; they only know what happened at the first two houses"
    },
    {
      "scene": "scene.aftermath-in-the-brick-house",
      "beat": "resolution — the design held; the invitation was honoured; everyone is alive; that was always the only point"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

# Story: The Three Pigs — Survival

## The Journey

Three pigs build three shelters with three different materials. A wolf arrives and tests each one in sequence. The first two shelters fail — not by surprise, and not by malice, but because their `material_strength` was below the wolf's `breath_load`. The third shelter holds. Everyone who was inside the first two shelters survives by reaching the third in time.

This is not primarily a story about the wolf. The wolf is a constant — a load condition that does not change between scenes. This is a story about the pigs' different relationships to a risk they could not have confirmed existed until it did.

The story begins at `{{scenes.0}}`, where the first pig's straw house is tested and fails. It continues through `{{scenes.1}}`, where the second pig's stick house is tested with two pigs inside and also fails. It ends at `{{scenes.2}}`, where the third pig's brick house is tested with all three pigs inside and holds.

The entry conditions are simple: `{{entry_conditions.0.condition}}` and `{{entry_conditions.1.condition}}`. Everything else follows from `rule.structural-integrity`.

## How We Know It Worked

The story succeeds when, at its conclusion:

1. **All three pigs are alive** — survival is the only non-negotiable outcome. The story fails on every level if even one pig does not make it to the brick house.

2. **The rule has been demonstrated, not merely asserted** — the three scenes are three test runs of the same rule with three different inputs. After `scene.wolf-challenges-brick-house`, the audience does not just know that `material_strength > breath_load` is the survival criterion; they have watched it be tested. The world_effects include: "rule.structural-integrity has been empirically validated across three variants."

3. **Each pig's design choice is understood on its own terms** — the first pig was not stupid. The second pig was not nearly-smart-enough. The third pig was not prescient. They made different bets against an unknown threat. One bet paid off. The story presents this without condescension.

4. **The wolf is not defeated — it is stopped** — the wolf reaches its capability ceiling and leaves. It was not outsmarted, tricked, or punished. It encountered a load it could not exceed. The distinction matters: the pigs won not by being clever, but by one of them having built to a specification that happened to exceed the threat.

## Where It Can Go Wrong

**The story treats the first and second pig's failure as their fault.** The Three Little Pigs is often read as a morality tale about laziness. That reading produces a story where two characters are punished for being insufficiently virtuous. The Story Complete reading produces a story where two characters made reasonable bets that lost. The adversarial reading is more interesting and more honest. The structural failure is not a moral judgment.

**The brick house scene is anticlimactic.** After two scenes of collapse, the third scene holds. If it holds too easily — if the wolf's arrival registers as a formality rather than a real test — the final scene fails to earn its resolution. The tension in `scene.wolf-challenges-brick-house` must be real even though the outcome is determined. The characters inside the house do not know the math. They only know what happened at the first two houses.

**The world_effects fail to accumulate.** Each scene's world_change must propagate forward. If `scene.wolf-challenges-straw-house` does not produce `first-pig-escaped` as a world change, `scene.wolf-challenges-stick-house` cannot be entered. The precondition chain is the story's structural spine. A broken chain is a broken story.

## Connections

This story is self-contained. It has no `follows_from` (it begins in medias res, after the houses are already built), no `leads_to` (the terminal scene has nowhere to go), and no `contrasts_with` at the story level.

At the scene level, all three scenes are connected by `contrasts_with` — they are the primary `contrasts_with` cluster in this universe: same object, same threat, same rule, three inputs, three outcomes.

World effects after successful completion:
- {{self.world_effects.0}}
- {{self.world_effects.1}}
- {{self.world_effects.2}}
- {{self.world_effects.3}}
- {{self.world_effects.4}}
