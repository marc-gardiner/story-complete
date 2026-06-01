```json
{
  "id": "object.heart-of-sorrow",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "castle-ravenloft", "strahd-mechanic", "required-for-victory"],
  "power_description": "A giant crystal heart in the heart of Castle Ravenloft (area K20). It absorbs damage dealt to Strahd, resetting to 50 HP at each dawn. While it stands, Strahd cannot be permanently reduced to 0 HP.",
  "outcomes": {
    "heart-of-sorrow-destroyed": "The Heart of Sorrow has been destroyed; Strahd is now vulnerable to permanent defeat"
  },
  "connections": {
    "scenes": ["scene.heart-of-sorrow-confrontation"],
    "rules": ["rule.eternal-curse"]
  }
}
```

# Object: The Heart of Sorrow

## What It Is

A massive heart-shaped crystal that pulses with dark energy deep within Castle Ravenloft (area K20, the top of the castle's tallest spire). It is the physical anchor of Strahd's supernatural resilience inside his own domain.

## What It Does

The Heart of Sorrow absorbs damage dealt to Strahd. Whenever Strahd takes damage within Castle Ravenloft, the Heart absorbs that damage instead — up to 50 HP per encounter. At each dawn, the Heart resets to full capacity. While the Heart of Sorrow remains intact, Strahd cannot be permanently reduced to 0 HP inside the castle. The party must destroy it — or draw Strahd outside its range — to make the final confrontation winnable.

## Where It Is

Area K20, the pinnacle of Castle Ravenloft's tallest spire. It is not hidden; the party must reach it and survive the castle long enough to do so.

## How It Is Destroyed

The Heart has 50 HP and no damage immunities. Destroying it is a matter of access, not raw power — getting to K20 while Strahd is aware the party is in the castle is the true challenge.

## Connections

Condition produced when destroyed: `condition.heart-of-sorrow-destroyed`
