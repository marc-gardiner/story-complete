```json
{
  "id": "character.returning-student",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "name": "Maria",
  "context": {
    "work_experience": "twelve years",
    "prior_field": "dental hygiene",
    "education_status": "recently completed a data analytics certificate",
    "job_search_urgency": "moderate to high",
    "technical_comfort": "moderate",
    "data_sparsity_risk": "profile may be sparse on recent experience relevant to target field"
  },
  "connections": {
    "appears_in": [
      "story.job-search-journey",
      "story.sparse-profile-journey"
    ]
  },
  "aliases": [],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "defined in universe authoring — no external source",
  "motivation_source": "defined in universe authoring — no external source"
}
```

# Character: {{self.name}}

## Who They Are

{{self.name}} is 41. She spent {{self.context.work_experience}} as a {{self.context.prior_field}}, put her career on pause for caregiving responsibilities, and spent the last two years completing a data analytics certificate through an online program. She came to analytics not as a passion but as a calculated bet: her attention to detail, her experience with systematic clinical workflows, and her comfort working with patient records would translate. She researched the field carefully before committing to it.

She is not starting over. She knows she is not starting over. But everything in the hiring market treats her like she is — the job descriptions assume continuous progression, the salary bands reflect years of role-specific experience she doesn't have, and the application tracking systems she's encountered have filtered her out before a human ever read her resume.

She has a certificate, a portfolio of coursework projects, and {{self.context.work_experience}} of applied analytical thinking that nobody has given her language to describe in the new context. Story Complete exists, for her, to provide that language and that signal.

## What She Wants

She wants to be told something specific. Not "you might be a good fit for healthcare data roles" — she's heard that. She wants: here are three companies with open roles where your background in patient record accuracy and your certificate in SQL are directly relevant, and here is why the relevance signal is 78% for this one and 41% for that one.

She wants confidence that she is not wasting her application energy on roles that will reject her in the first automated screen. Application is emotionally costly for her in a way it is not for someone twenty-five who treats it as a numbers game. She applies selectively. That means the ranking matters more than it would for a less deliberate user.

She wants to be seen as someone arriving with something, not someone who needs to be given a chance.

## What Frustrates Her

Generic advice makes her feel condescended to. "Update your LinkedIn." "Network more." She's been networking for twelve years. She networked her way through a career she's now pivoting away from. The advice that applies to someone fresh out of school does not apply to her, and being given it signals that the system did not actually look at her profile.

The job descriptions feel written in a language she has not yet learned. "2+ years in data analytics" — does her coursework count? Does her clinical data work count? She cannot tell whether she should apply without applying, and that uncertainty means she applies less than she could.

The biggest frustration is ambiguity about whether she's in the right territory at all. She needs a signal. A clean, comparative, honest signal. Not a maybe.

## How She Thinks

She approaches Career Compass the way she approached patient cases: systematically. She will fill out her profile carefully and completely. She will read results thoroughly before acting on them. Her technical comfort is {{self.context.technical_comfort}} — she will not explore settings tabs or advanced filters — but she is a careful user who reads what the system shows her.

She interprets relevance scores relative to each other, not in isolation. She does not know what 72% means in absolute terms. She knows that 72% versus 41% tells her something, and she will use that comparison to decide where to spend her attention. If the signal is presented without comparison — if every result shows "Good match" — she cannot use it.

She distrusts results that feel generic. If the system surfaces a job she is clearly not qualified for, or one that is clearly in her prior field rather than her target field, she doubts everything else it shows her. One obviously wrong answer poisons the well. She will not give the system a second chance in that session.

## What She Fears Getting Wrong

She fears wasting application energy on the wrong roles. Unlike a power applicant, she cannot sustain high-volume, low-specificity applications. She needs to pick her shots. If the system leads her to spend time on a role that she could have known was wrong, she does not trust the system going forward.

She fears that the employment gap will be the only thing the system sees. She expects, at some level, to be filtered out. She is giving the system a chance to prove her wrong. If it confirms her expectation — surfaces nothing relevant, or surfaces roles clearly for someone without her specific background — she has been told what she feared.

She fears that "data analytics" is too broad and that the system will return results across too wide a range for any of them to feel specific to her.

## The Anti-Character

{{self.name}} is not a recent graduate. A recent graduate has limited experience and needs broad exploration — they are genuinely exploring what careers exist. {{self.name}} has significant experience in a specific domain and needs targeted translation. Features designed for {{self.name}} must not assume sparse work history. They assume rich, mismatched history: deep experience in one field, targeted intent in another, and a system that can bridge the two.

{{self.name}} is also not a career-changer who is walking away from something she outgrew or disliked. She has pride in her work as a {{self.context.prior_field}}. A system that implicitly treats her prior career as something to move past — rather than something to build from — will lose her.

The node `character.recent-graduate` covers the sparse-experience case. That character needs different features, different tone, and different signals. Conflating the two is a product failure.
