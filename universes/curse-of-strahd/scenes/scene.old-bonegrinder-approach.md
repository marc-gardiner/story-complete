```json
{
  "id": "scene.old-bonegrinder-approach",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.old-bonegrinder",
  "object": "object.dream-pastries",
  "scene_type": "threshold",
  "prominence": "moderate",
  "pass_threshold": 0.8,
  "preconditions": [
    "The party is travelling the roads of Barovia between Barovia village and Vallaki"
  ],
  "world_change": [
    {
      "id": "morgantha-encountered",
      "description": "The party has met Morgantha and been offered dream pastries; they may suspect or know she is a night hag"
    }
  ],
  "secondary_characters": [
    "character.morgantha"
  ],
  "character_state": {
    "emotional": "alert",
    "expectation": "An old woman selling food on the road is unusual but not inherently threatening \u2014 the party is tired and the smell of the pastries is genuinely wonderful",
    "fear": "That the smell is too wonderful; that nothing in Barovia smells this good without a reason"
  },
  "character_state_after": {
    "emotional": "suspicious",
    "shift": "The encounter has left the party with an unresolved question \u2014 the pies were real and the woman seemed harmless, but the windmill behind her has a particular quality that does not resolve into comfort on reflection"
  },
  "expected_outcomes": [
    {
      "id": "scene.old-bonegrinder-approach/o1",
      "outcome": "The party has encountered Morgantha and has been offered dream pastries; they know where she operates and what she sells"
    },
    {
      "id": "scene.old-bonegrinder-approach/o2",
      "outcome": "Any party member who purchased a pastry is now in possession of it; whether they eat it is a choice that belongs to the next scene"
    },
    {
      "id": "scene.old-bonegrinder-approach/o3",
      "outcome": "A party member who made an Insight check during the conversation and succeeded knows that Morgantha's warmth is not what it appears; a party member who failed that check knows only that the pies smelled wonderful"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.dream-pastry-trap"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.darkness-eternal"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "old-bonegrinder",
    "morgantha",
    "night-hag",
    "threshold",
    "social"
  ]
}
```

# Scene: The Old Bonegrinder on the Road

## Setup

The road between the Village of Barovia and Vallaki passes through open country — farmland gone to ruin, stone walls collapsing into fields no one tends. A windmill stands at the edge of a low hill just off the road. Its sails are still turning, though there is no wind. An old woman stands on the road in front of it, a wooden cart before her, smiling at the party from a distance that is slightly too far for her to have seen them yet.

## The Interaction

Morgantha is everything a grandmother in a story is supposed to be: round-faced, warm-eyed, draped in layers of cloth against the cold, with a laugh that sounds like it has been used often. Her cart holds pastries wrapped in cloth. The smell that comes off them is extraordinary — the smell of warmth and safety and something deeply, specifically comforting in a way that each party member experiences differently. One smells their mother's kitchen. Another smells a summer they almost forgot.

She calls them over. The pies are affordable. She explains that she sells them up and down the road, that the people of Barovia have so little sweetness in their lives that she feels it is a calling to provide it. She is chatty and self-deprecating and entirely at ease. She does not volunteer what is in the pies.

The windmill behind her is old and smells wrong — beneath the pastry smell, something animal and sour. The sails turn without wind. The windows on the upper floor are too dark to see through, but there is movement in that darkness.

A perceptive party member may notice that Morgantha's shadow does not quite match her posture. Or that her smile, examined closely, goes slightly further than smiles normally go. Or simply that the warmth of her presence has an edge to it, the way a fire that is slightly too hot feels not like comfort but like a warning.

She will not force anything. She will sell or not sell, and then she will wave goodbye and return to her cart, and the road to Vallaki continues past the windmill regardless.

## Expected Outcomes

- **Severity: blocking** — The party has encountered Morgantha and has been offered dream pastries; they know where she operates and what she sells
- **Severity: blocking** — Any party member who purchased a pastry is now in possession of it; whether they eat it is a choice that belongs to the next scene
- **Severity: warning** — A party member who made an Insight check during the conversation and succeeded knows that Morgantha's warmth is not what it appears; a party member who failed that check knows only that the pies smelled wonderful

## When It Goes Wrong

If the party attacks Morgantha on the road, she does not fight here. She laughs at them — an ugly sound, nothing like the warmth from before — and she vanishes. The cart remains. The pies remain. The windmill's sails keep turning. She will be inside, waiting, and the party will have given up the advantage of approaching on their own terms.

If the party enters the windmill uninvited without encountering Morgantha first, they will find the children held there — and Morgantha will arrive while they are still inside, on her own ground.

## World Change

Morgantha is now a known quantity, which is both an advantage and a warning. The dream pastries have been named. The windmill has been seen. The party has entered the sphere of the Old Bonegrinder's influence, and that influence will not simply release them because they choose to walk away.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.dream-pastry-trap`

Objects involved: `object.dream-pastries` (the pastries are the lure, the product, and the mechanism of Morgantha's operation)

Rules in effect: `rule.darkness-eternal` (Morgantha is one of the many creatures sustained by Barovia's darkness, operating openly because she has never needed to hide)
