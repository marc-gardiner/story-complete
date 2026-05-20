```json
{
  "id": "rule.tarokka-fate-binding",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "category": "physics",
  "assertion": "The Tarokka reading by Madam Eva reveals locations and allies that are fixed facts of the current cycle — not prophecy, but divination of present truth.",
  "applies_to": ["object.tarokka-deck"],
  "review_frequency": "on-world-change",
  "mitigation": "If the reading is ignored, fate will still arrange encounters at the revealed locations; the information remains valid.",
  "tags": ["curse-of-strahd", "tarokka", "divination"]
}
```

# Rule: Tarokka Fate-Binding

Madam Eva does not predict the future. She reads the present. When she lays out the Tarokka spread and turns the cards, she is not constructing a prophecy — she is reporting facts about the current state of the cycle. The artifacts are where they are. The ally who will stand with the party already exists and is already in the place the cards indicate. The cards name where these things may be found.

This distinction matters in the fiction because it removes a common escape: the party cannot decide the reading is "just a possibility" and look elsewhere for the artifacts. The reading is not a suggestion about what might happen if certain choices are made. It is a statement about what is. The Sunsword is in the location Eva named. The holy symbol is where the cards say it is. These are facts, not prophecies.

The rule also explains why the reading is reliable. Madam Eva is old and powerful and her cards are genuine instruments, not props. A charlatan guesses; Eva sees. Players who attempt to verify the reading by exploring alternate locations will find nothing. The cards are not wrong.

For the NSM graph, this rule enforces a flat arc structure: the obligation to gather all three artifacts is constant across every playthrough, while the locations vary per reading. Each artifact-recovery story references the condition `condition.artifact-location-known` rather than hardcoding a location — the condition captures the reading's output without proliferating N branches. The artifacts are always recovered; where they are recovered from is a world-state variable set by the reading, not a branching story path.

This is rule #7 of the NSM design principles applied to Curse of Strahd: the Tarokka reading is the canonical example of world-state variables keeping the graph flat.
