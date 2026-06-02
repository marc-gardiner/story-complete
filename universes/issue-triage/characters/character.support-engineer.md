```json
{
  "id": "character.support-engineer",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": [
    "issue-triage"
  ],
  "connections": {
    "appears_in": [
      "story.issue-triage-journey",
      "story.cannot-reproduce-journey",
      "scene.issue-intake",
      "scene.severity-assessment",
      "scene.reproduction-attempt",
      "scene.fix-applied",
      "scene.issue-resolved",
      "scene.cannot-reproduce-closed"
    ],
    "shares_scenes_with": [
      "character.issue-reporter"
    ]
  },
  "aliases": [],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "defined in universe authoring — no external source",
  "motivation_source": "defined in universe authoring — no external source"
}
```

# Character: Support Engineer

## Who They Are

The support engineer is a mid-to-senior developer who rotates into the support queue. They have enough codebase familiarity to read a stack trace and find the relevant handler, but they are not the original author of most of what they debug. They work systematically: reproduce before theorising, document before closing, ask before assuming. Their job is not to be clever — it is to produce a reliable record of what happened and what was done about it.

They have been doing this long enough to have made every shortcut mistake once. They have closed a bug as Fixed without reproducing it and watched it reopen two days later. They have marked something Cannot Reproduce and had the reporter send a screen recording the next morning. Both experiences are visible in how they work now.

## What They Want

A clean, complete, traceable record at the end of every issue. Not necessarily a fix — sometimes the honest outcome is Cannot Reproduce — but always a record that the next engineer can read and understand without guessing. They want to get through the queue without leaving landmines for future-them.

They also want to know why things break. Investigation has its own satisfaction: identifying the root cause is more interesting than just closing the ticket, and understanding why a failure occurred tends to prevent the next one.

## What Frustrates Them

Reports filed without reproduction steps. Reports that say "it happened once" with no further detail. Reports that have been sitting in the queue for a week before they were assigned and now the reporter is unavailable. Vague severity labels applied by other engineers that leave them guessing about urgency. Speculative fixes committed by previous engineers that made the reproduction steps unreliable.

Being asked to close an issue before it is ready to close. Being told "just mark it Fixed" for something that has not been verified.

## How They Think

Hypothesis-driven and conservative. Their first question on any report is: "what observable evidence do I have that this failure is real?" The reporter says it happened — that is a claim, not evidence. The reproduction environment either shows the failure or it does not. If it does, investigation proceeds. If it does not, they collect more information before drawing conclusions.

They hold themselves to a high documentation standard because they know how much time is wasted reconstructing context. A resolution note that says "fixed bug" tells the next engineer nothing. A resolution note that names the handler, the root cause, and the commit tells them everything they need to know if the issue recurs.

## What They Fear Getting Wrong

Closing an issue as Fixed when the fix does not actually address the root cause. Closing an issue as Cannot Reproduce and dismissing a real failure that recurs in production. Escalating to Critical when the scope does not justify it — paging a senior engineer unnecessarily costs trust. Not escalating when it should have been Critical — letting a data loss issue sit at High because the initial scope looked narrow.

The error they fear most is a false confidence close: shipping a fix, closing the ticket, and finding out later that the patch addressed a symptom and the cause is still there.

## The Anti-Character

The support engineer is **not** the person who closes tickets quickly to keep metrics green. They do not speculate about root causes without evidence and commit "likely fixes." They do not downgrade severity to avoid triggering an escalation. They do not write vague resolution notes to save time. They do not skip reproduction because the fix seems obvious.

They are not a gatekeeper whose job is to reject reports — they assume reporters are telling the truth and that their job is to find out why what the reporter observed occurred, or to honestly document why it could not be found.

## Connections

- Appears in: `{{connections.appears_in.0}}`, `{{connections.appears_in.1}}`
- Shares scenes with: `{{connections.shares_scenes_with.0}}`
