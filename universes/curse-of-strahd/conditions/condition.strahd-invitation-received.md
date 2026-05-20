```json
{
  "id": "condition.strahd-invitation-received",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "assertion": "The adventuring party has received a formal dinner invitation from Strahd to Castle Ravenloft.",
  "satisfied_by": ["scene.strahd-first-invitation"],
  "tags": ["curse-of-strahd", "strahd", "social"]
}
```

# Condition: Strahd's Invitation Received

## What This State Means

The invitation has arrived. Strahd knows the party is in Barovia and has chosen to acknowledge their presence through the civilized fiction of an invitation rather than sending soldiers. This is a significant world-state shift: the party is no longer anonymous travellers. They are guests — Strahd's specific guests — and the social contract of Barovia's sole ruler now formally applies to them.

The invitation is a parchment document with Strahd's seal. Its existence means the party has a route to Castle Ravenloft that does not require them to break down a door: they have been invited. It also means Strahd is aware of them at a level of specificity that enables further contact — additional communications, dream visits, and direct encounters all become more likely once this condition is true.

## How It Is Reached

The invitation is delivered by a courier — typically a Vistani rider or one of Strahd's undead servants — at some point after Strahd first becomes meaningfully aware of the party. The party need not do anything specific to trigger the invitation; Strahd sends it when he is ready, and he becomes ready once he has assessed the party as interesting or useful enough to warrant direct engagement.

`scene.strahd-first-invitation` is the scene in which the invitation arrives: the courier approaches the party, delivers the sealed letter, and departs without waiting for a response. The condition becomes true at the moment of delivery regardless of whether the party reads the invitation, accepts it, or ignores it.

## How It Is Broken

This condition cannot be unbroken in the ordinary sense — an invitation received cannot be unreceived. However, the tactical value of the invitation expires once the party enters Castle Ravenloft. After that point, whether they entered on invitation or by force, the front-gate access the invitation provides is no longer meaningful.

## Connections

```json
{
  "satisfied_by": ["scene.strahd-first-invitation"],
  "violated_by": [],
  "required_by": []
}
```
