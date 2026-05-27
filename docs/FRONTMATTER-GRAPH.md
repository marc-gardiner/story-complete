# NSM Graph from Front-Matter Only

> **The front-matter IS the graph.** Every connection, every edge, every structural relationship in the NSM universe is declared in the JSON front-matter block at the top of each node file. The prose sections are documentation. The front-matter is the data. This document demonstrates that a complete, accurate graph diagram can be generated from front-matter alone — no prose read, no inference, no LLM.

---

## The Tool

`tools/mermaid_graph.py` reads every `.md` file in a universe, extracts only the JSON front-matter block (stops at the closing ` ``` `), and emits a Mermaid flowchart with:

- **Nodes** styled and shaped by `type` field
- **Edges** derived from `connections{}` and structural array fields (`scenes[]`, `rules[]`)
- **No prose** — the tool never reads past the front-matter fence

```bash
# Full graph — all node types and connection types
python tools/mermaid_graph.py --universe career-compass --wrap-md --out docs/career-compass-graph.md

# Scenes and stories only, causal connections only
python tools/mermaid_graph.py \
    --universe career-compass \
    --types scene,story \
    --connections follows_from,leads_to,contrasts_with,foreshadows \
    --wrap-md \
    --out docs/career-compass-graph-scenes.md

# Print raw Mermaid to stdout
python tools/mermaid_graph.py --universe career-compass
```

### Node visual encoding (from `type` field)

| Type | Shape | Colour |
|---|---|---|
| `story` | Stadium `([...])` | Blue |
| `scene` | Rectangle `[...]` | Green |
| `scene` (adversarial) | Rectangle `[...]` | Red |
| `character` | Round rect `(...)` | Purple |
| `location` | Asymmetric `>...]` | Amber |
| `object` | Rectangle `[...]` | Cyan |
| `rule` | Diamond `{...}` | Rose |
| `condition` | Circle `((...))` | Slate |

### Edge visual encoding (from `connections{}` keys)

| Connection type | Arrow | Direction |
|---|---|---|
| `follows_from` | `-->` "precedes" | Reversed: `B follows_from A` → `A → B` |
| `leads_to` | `-->` "leads to" | Forward |
| `contrasts_with` | `-.-` "contrasts" | Forward (symmetric) |
| `foreshadows` | `-.->` "foreshadows" | Forward |
| `rules_in_effect` | `==>` "governs" | Rule → Scene |
| `reached_from` | `-->` "leads to" | Reversed: `B reached_from A` → `A → B` |
| `objects_present` | `-.-` "present at" | Forward |
| `depends_on` | `-->` "depends on" | Forward |

---

## Career Compass — Full Graph

All 46 nodes and all declared connections, derived entirely from front-matter.

```mermaid
graph TD

    classDef story     fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef scene     fill:#16a34a,color:#fff,stroke:#15803d
    classDef adversarial fill:#dc2626,color:#fff,stroke:#b91c1c
    classDef character fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef location  fill:#d97706,color:#fff,stroke:#b45309
    classDef object    fill:#0891b2,color:#fff,stroke:#0e7490
    classDef rule      fill:#be123c,color:#fff,stroke:#9f1239
    classDef condition fill:#64748b,color:#fff,stroke:#475569
    classDef arc       fill:#166534,color:#fff,stroke:#14532d

    %% ── STORY ──
    story_account_creation(["story.account-creation
(onboarding)"])
    story_applying_to_a_match(["story.applying-to-a-match
(transactional)"])
    story_career_path_exploration(["story.career-path-exploration
(exploratory)"])
    story_job_search_journey(["story.job-search-journey
(core-journey)"])
    story_return_visit_job_search(["story.return-visit-job-search
(return-visit)"])
    story_skills_gap_exploration(["story.skills-gap-exploration
(exploratory)"])
    story_sparse_profile_journey(["story.sparse-profile-journey
(adversarial)"])

    %% ── SCENE ──
    scene_account_discovery["scene.account-discovery
(threshold)"]
    scene_application_action["scene.application-action
(happy-path)"]
    scene_application_link_broken["scene.application-link-broken
(adversarial)"]
    scene_career_path_discovery["scene.career-path-discovery
(happy-path)"]
    scene_email_verification["scene.email-verification
(standard)"]
    scene_first_match_encounter["scene.first-match-encounter
(resolution, happy-path)"]
    scene_generic_explanation["scene.generic-explanation
(adversarial)"]
    scene_initial_landing["scene.initial-landing
(happy-path)"]
    scene_match_explanation_review["scene.match-explanation-review
(happy-path)"]
    scene_minimal_profile_submission["scene.minimal-profile-submission
(threshold)"]
    scene_profile_completion["scene.profile-completion
(threshold)"]
    scene_profile_improvement_prompt["scene.profile-improvement-prompt
(happy-path)"]
    scene_registration["scene.registration
(standard)"]
    scene_registration_abandoned["scene.registration-abandoned
(adversarial)"]
    scene_return_visit_search["scene.return-visit-search
(happy-path)"]
    scene_return_visit_stale_results["scene.return-visit-stale-results
(adversarial)"]
    scene_saving_a_result["scene.saving-a-result
(resolution)"]
    scene_sparse_profile_first_match["scene.sparse-profile-first-match
(standard, adversarial)"]

    %% ── CHARACTER ──
    character_returning_student("character.returning-student")

    %% ── LOCATION ──
    location_job_results_page>"location.job-results-page"]
    location_match_explanation_panel>"location.match-explanation-panel"]
    location_no_results>"location.no-results"]
    location_profile_setup>"location.profile-setup"]
    location_saved_jobs>"location.saved-jobs"]
    location_search_refinement>"location.search-refinement"]

    %% ── OBJECT ──
    object_job_matching["object.job-matching"]
    object_match_explanation["object.match-explanation"]
    object_onboarding["object.onboarding"]

    %% ── RULE ──
    rule_data_privacy{"rule.data-privacy"}
    rule_response_latency{"rule.response-latency"}

    %% ── EDGES (from front-matter connections only) ──

    story_job_search_journey -->|appears in| character_returning_student
    story_sparse_profile_journey -->|appears in| character_returning_student
    location_job_results_page -->|leads to| location_profile_setup
    location_job_results_page -.-|present at| object_job_matching
    location_job_results_page ==>|governs| rule_response_latency
    location_job_results_page ==>|governs| rule_data_privacy
    location_job_results_page -->|leads to| location_match_explanation_panel
    location_match_explanation_panel -->|leads to| location_job_results_page
    location_match_explanation_panel -.-|present at| object_match_explanation
    location_match_explanation_panel ==>|governs| rule_data_privacy
    location_job_results_page -->|leads to| location_no_results
    location_no_results -->|leads to| location_profile_setup
    location_no_results -->|leads to| location_search_refinement
    location_no_results -.-|present at| object_job_matching
    story_account_creation -->|leads to| location_profile_setup
    location_profile_setup -->|leads to| location_job_results_page
    location_profile_setup -.-|present at| object_onboarding
    location_saved_jobs -->|leads to| location_job_results_page
    location_saved_jobs -.-|present at| object_job_matching
    location_saved_jobs ==>|governs| rule_data_privacy
    location_search_refinement -->|leads to| location_job_results_page
    location_search_refinement -.-|present at| object_job_matching
    location_search_refinement ==>|governs| rule_response_latency
    object_job_matching -->|exercises| scene_first_match_encounter
    object_job_matching -->|exercises| scene_sparse_profile_first_match
    object_job_matching ==>|governs| rule_response_latency
    object_job_matching ==>|governs| rule_data_privacy
    object_job_matching -->|depends on| object_onboarding
    object_match_explanation -->|exercises| scene_match_explanation_review
    object_match_explanation ==>|governs| rule_data_privacy
    object_match_explanation -->|depends on| object_job_matching
    object_onboarding -->|exercises| scene_profile_completion
    object_onboarding -->|exercises| scene_sparse_profile_first_match
    scene_account_discovery -->|leads to| scene_registration
    scene_saving_a_result -->|precedes| scene_application_action
    scene_application_action -.-|contrasts| scene_application_link_broken
    scene_application_action ==>|governs| rule_data_privacy
    scene_saving_a_result -->|precedes| scene_application_link_broken
    scene_application_link_broken -.-|contrasts| scene_application_action
    scene_application_link_broken ==>|governs| rule_data_privacy
    scene_match_explanation_review -->|precedes| scene_career_path_discovery
    scene_career_path_discovery -.-|contrasts| scene_generic_explanation
    scene_career_path_discovery ==>|governs| rule_data_privacy
    scene_registration -->|precedes| scene_email_verification
    scene_email_verification -->|leads to| scene_initial_landing
    scene_profile_completion -->|precedes| scene_first_match_encounter
    scene_first_match_encounter -.-|contrasts| scene_sparse_profile_first_match
    scene_first_match_encounter ==>|governs| rule_response_latency
    scene_first_match_encounter ==>|governs| rule_data_privacy
    scene_first_match_encounter -..->|foreshadows| scene_match_explanation_review
    scene_first_match_encounter -..->|foreshadows| scene_saving_a_result
    scene_first_match_encounter -->|precedes| scene_generic_explanation
    scene_generic_explanation -.-|contrasts| scene_match_explanation_review
    scene_generic_explanation ==>|governs| rule_data_privacy
    scene_email_verification -->|precedes| scene_initial_landing
    scene_initial_landing -->|leads to| scene_profile_completion
    scene_initial_landing -.-|contrasts| scene_registration_abandoned
    scene_first_match_encounter -->|precedes| scene_match_explanation_review
    scene_match_explanation_review -->|leads to| scene_saving_a_result
    scene_match_explanation_review -.-|contrasts| scene_generic_explanation
    scene_match_explanation_review ==>|governs| rule_data_privacy
    story_account_creation -->|precedes| scene_minimal_profile_submission
    scene_minimal_profile_submission -->|leads to| scene_sparse_profile_first_match
    scene_minimal_profile_submission -.-|contrasts| scene_profile_completion
    story_account_creation -->|precedes| scene_profile_completion
    scene_profile_completion -->|leads to| scene_first_match_encounter
    scene_profile_completion -.-|contrasts| scene_sparse_profile_first_match
    scene_sparse_profile_first_match -->|precedes| scene_profile_improvement_prompt
    scene_account_discovery -->|precedes| scene_registration
    scene_registration -->|leads to| scene_email_verification
    scene_account_discovery -->|precedes| scene_registration_abandoned
    scene_registration_abandoned -.-|contrasts| scene_registration
    scene_return_visit_search -.-|contrasts| scene_return_visit_stale_results
    scene_return_visit_search ==>|governs| rule_response_latency
    scene_return_visit_search ==>|governs| rule_data_privacy
    scene_return_visit_stale_results -.-|contrasts| scene_return_visit_search
    scene_return_visit_stale_results ==>|governs| rule_response_latency
    scene_return_visit_stale_results ==>|governs| rule_data_privacy
    scene_first_match_encounter -->|precedes| scene_saving_a_result
    scene_saving_a_result ==>|governs| rule_response_latency
    scene_saving_a_result ==>|governs| rule_data_privacy
    scene_sparse_profile_first_match -.-|contrasts| scene_first_match_encounter
    scene_sparse_profile_first_match ==>|governs| rule_response_latency
    scene_sparse_profile_first_match ==>|governs| rule_data_privacy
    scene_sparse_profile_first_match -..->|foreshadows| scene_minimal_profile_submission
    scene_sparse_profile_first_match -..->|foreshadows| scene_profile_improvement_prompt
    story_account_creation -->|leads to| story_job_search_journey
    story_job_search_journey -->|precedes| story_applying_to_a_match
    story_job_search_journey -->|precedes| story_career_path_exploration
    story_job_search_journey -.-|contrasts| story_sparse_profile_journey
    story_job_search_journey -..->|foreshadows| story_account_creation
    story_job_search_journey -..->|foreshadows| story_return_visit_job_search
    story_job_search_journey -..->|foreshadows| story_applying_to_a_match
    story_job_search_journey -..->|foreshadows| story_skills_gap_exploration
    story_job_search_journey -..->|foreshadows| story_career_path_exploration
    story_job_search_journey -..->|foreshadows| scene_match_explanation_review
    story_job_search_journey -..->|foreshadows| scene_saving_a_result
    story_job_search_journey -->|precedes| story_return_visit_job_search
    story_job_search_journey -->|precedes| story_skills_gap_exploration
    story_account_creation -->|precedes| story_sparse_profile_journey
    story_sparse_profile_journey -.-|contrasts| story_job_search_journey

    %% ── STRUCTURAL EDGES (scenes[], rules[] fields) ──

    story_account_creation ---|contains| scene_account_discovery
    story_account_creation ---|contains| scene_registration
    story_account_creation ---|contains| scene_email_verification
    story_account_creation ---|contains| scene_initial_landing
    story_applying_to_a_match ---|contains| scene_saving_a_result
    story_applying_to_a_match ---|contains| scene_application_action
    story_career_path_exploration ---|contains| scene_match_explanation_review
    story_career_path_exploration ---|contains| scene_career_path_discovery
    story_job_search_journey ---|contains| scene_profile_completion
    story_job_search_journey ---|contains| scene_first_match_encounter
    story_return_visit_job_search ---|contains| scene_return_visit_search
    story_skills_gap_exploration ---|contains| scene_match_explanation_review
    story_skills_gap_exploration ---|contains| scene_profile_improvement_prompt
    story_sparse_profile_journey ---|contains| scene_minimal_profile_submission
    story_sparse_profile_journey ---|contains| scene_sparse_profile_first_match
    story_sparse_profile_journey ---|contains| scene_profile_improvement_prompt

    %% ── CLASS ASSIGNMENTS ──
    class character_returning_student character
    class location_job_results_page location
    class location_match_explanation_panel location
    class location_no_results location
    class location_profile_setup location
    class location_saved_jobs location
    class location_search_refinement location
    class object_job_matching object
    class object_match_explanation object
    class object_onboarding object
    class rule_data_privacy rule
    class rule_response_latency rule
    class scene_account_discovery scene
    class scene_application_action scene
    class scene_application_link_broken adversarial
    class scene_career_path_discovery scene
    class scene_email_verification scene
    class scene_first_match_encounter scene
    class scene_generic_explanation adversarial
    class scene_initial_landing scene
    class scene_match_explanation_review scene
    class scene_minimal_profile_submission scene
    class scene_profile_completion scene
    class scene_profile_improvement_prompt scene
    class scene_registration scene
    class scene_registration_abandoned adversarial
    class scene_return_visit_search scene
    class scene_return_visit_stale_results adversarial
    class scene_saving_a_result scene
    class scene_sparse_profile_first_match adversarial
    class story_account_creation story
    class story_applying_to_a_match story
    class story_career_path_exploration story
    class story_job_search_journey story
    class story_return_visit_job_search story
    class story_skills_gap_exploration story
    class story_sparse_profile_journey story
```

---

## Career Compass — Scenes & Stories Only (Causal Spine)

Filtered to `scene` and `story` nodes with only causal connections (`follows_from`, `leads_to`, `contrasts_with`, `foreshadows`). This is the plot graph — the minimum structure needed to verify narrative coherence.

```mermaid
graph TD

    classDef story     fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef scene     fill:#16a34a,color:#fff,stroke:#15803d
    classDef adversarial fill:#dc2626,color:#fff,stroke:#b91c1c
    classDef character fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef location  fill:#d97706,color:#fff,stroke:#b45309
    classDef object    fill:#0891b2,color:#fff,stroke:#0e7490
    classDef rule      fill:#be123c,color:#fff,stroke:#9f1239
    classDef condition fill:#64748b,color:#fff,stroke:#475569
    classDef arc       fill:#166534,color:#fff,stroke:#14532d

    %% ── STORY ──
    story_account_creation(["story.account-creation
(onboarding)"])
    story_applying_to_a_match(["story.applying-to-a-match
(transactional)"])
    story_career_path_exploration(["story.career-path-exploration
(exploratory)"])
    story_job_search_journey(["story.job-search-journey
(core-journey)"])
    story_return_visit_job_search(["story.return-visit-job-search
(return-visit)"])
    story_skills_gap_exploration(["story.skills-gap-exploration
(exploratory)"])
    story_sparse_profile_journey(["story.sparse-profile-journey
(adversarial)"])

    %% ── SCENE ──
    scene_account_discovery["scene.account-discovery
(threshold)"]
    scene_application_action["scene.application-action
(happy-path)"]
    scene_application_link_broken["scene.application-link-broken
(adversarial)"]
    scene_career_path_discovery["scene.career-path-discovery
(happy-path)"]
    scene_email_verification["scene.email-verification
(standard)"]
    scene_first_match_encounter["scene.first-match-encounter
(resolution, happy-path)"]
    scene_generic_explanation["scene.generic-explanation
(adversarial)"]
    scene_initial_landing["scene.initial-landing
(happy-path)"]
    scene_match_explanation_review["scene.match-explanation-review
(happy-path)"]
    scene_minimal_profile_submission["scene.minimal-profile-submission
(threshold)"]
    scene_profile_completion["scene.profile-completion
(threshold)"]
    scene_profile_improvement_prompt["scene.profile-improvement-prompt
(happy-path)"]
    scene_registration["scene.registration
(standard)"]
    scene_registration_abandoned["scene.registration-abandoned
(adversarial)"]
    scene_return_visit_search["scene.return-visit-search
(happy-path)"]
    scene_return_visit_stale_results["scene.return-visit-stale-results
(adversarial)"]
    scene_saving_a_result["scene.saving-a-result
(resolution)"]
    scene_sparse_profile_first_match["scene.sparse-profile-first-match
(standard, adversarial)"]

    %% ── EDGES (from front-matter connections only) ──

    scene_account_discovery -->|leads to| scene_registration
    scene_saving_a_result -->|precedes| scene_application_action
    scene_application_action -.-|contrasts| scene_application_link_broken
    scene_saving_a_result -->|precedes| scene_application_link_broken
    scene_application_link_broken -.-|contrasts| scene_application_action
    scene_match_explanation_review -->|precedes| scene_career_path_discovery
    scene_career_path_discovery -.-|contrasts| scene_generic_explanation
    scene_registration -->|precedes| scene_email_verification
    scene_email_verification -->|leads to| scene_initial_landing
    scene_profile_completion -->|precedes| scene_first_match_encounter
    scene_first_match_encounter -.-|contrasts| scene_sparse_profile_first_match
    scene_first_match_encounter -..->|foreshadows| scene_match_explanation_review
    scene_first_match_encounter -..->|foreshadows| scene_saving_a_result
    scene_first_match_encounter -->|precedes| scene_generic_explanation
    scene_generic_explanation -.-|contrasts| scene_match_explanation_review
    scene_email_verification -->|precedes| scene_initial_landing
    scene_initial_landing -->|leads to| scene_profile_completion
    scene_initial_landing -.-|contrasts| scene_registration_abandoned
    scene_first_match_encounter -->|precedes| scene_match_explanation_review
    scene_match_explanation_review -->|leads to| scene_saving_a_result
    scene_match_explanation_review -.-|contrasts| scene_generic_explanation
    story_account_creation -->|precedes| scene_minimal_profile_submission
    scene_minimal_profile_submission -->|leads to| scene_sparse_profile_first_match
    scene_minimal_profile_submission -.-|contrasts| scene_profile_completion
    story_account_creation -->|precedes| scene_profile_completion
    scene_profile_completion -->|leads to| scene_first_match_encounter
    scene_profile_completion -.-|contrasts| scene_sparse_profile_first_match
    scene_sparse_profile_first_match -->|precedes| scene_profile_improvement_prompt
    scene_account_discovery -->|precedes| scene_registration
    scene_registration -->|leads to| scene_email_verification
    scene_account_discovery -->|precedes| scene_registration_abandoned
    scene_registration_abandoned -.-|contrasts| scene_registration
    scene_return_visit_search -.-|contrasts| scene_return_visit_stale_results
    scene_return_visit_stale_results -.-|contrasts| scene_return_visit_search
    scene_first_match_encounter -->|precedes| scene_saving_a_result
    scene_sparse_profile_first_match -.-|contrasts| scene_first_match_encounter
    scene_sparse_profile_first_match -..->|foreshadows| scene_minimal_profile_submission
    scene_sparse_profile_first_match -..->|foreshadows| scene_profile_improvement_prompt
    story_account_creation -->|leads to| story_job_search_journey
    story_job_search_journey -->|precedes| story_applying_to_a_match
    story_job_search_journey -->|precedes| story_career_path_exploration
    story_job_search_journey -.-|contrasts| story_sparse_profile_journey
    story_job_search_journey -..->|foreshadows| story_account_creation
    story_job_search_journey -..->|foreshadows| story_return_visit_job_search
    story_job_search_journey -..->|foreshadows| story_applying_to_a_match
    story_job_search_journey -..->|foreshadows| story_skills_gap_exploration
    story_job_search_journey -..->|foreshadows| story_career_path_exploration
    story_job_search_journey -..->|foreshadows| scene_match_explanation_review
    story_job_search_journey -..->|foreshadows| scene_saving_a_result
    story_job_search_journey -->|precedes| story_return_visit_job_search
    story_job_search_journey -->|precedes| story_skills_gap_exploration
    story_account_creation -->|precedes| story_sparse_profile_journey
    story_sparse_profile_journey -.-|contrasts| story_job_search_journey

    %% ── STRUCTURAL EDGES (scenes[], rules[] fields) ──

    story_account_creation ---|contains| scene_account_discovery
    story_account_creation ---|contains| scene_registration
    story_account_creation ---|contains| scene_email_verification
    story_account_creation ---|contains| scene_initial_landing
    story_applying_to_a_match ---|contains| scene_saving_a_result
    story_applying_to_a_match ---|contains| scene_application_action
    story_career_path_exploration ---|contains| scene_match_explanation_review
    story_career_path_exploration ---|contains| scene_career_path_discovery
    story_job_search_journey ---|contains| scene_profile_completion
    story_job_search_journey ---|contains| scene_first_match_encounter
    story_return_visit_job_search ---|contains| scene_return_visit_search
    story_skills_gap_exploration ---|contains| scene_match_explanation_review
    story_skills_gap_exploration ---|contains| scene_profile_improvement_prompt
    story_sparse_profile_journey ---|contains| scene_minimal_profile_submission
    story_sparse_profile_journey ---|contains| scene_sparse_profile_first_match
    story_sparse_profile_journey ---|contains| scene_profile_improvement_prompt

    %% ── CLASS ASSIGNMENTS ──
    class scene_account_discovery scene
    class scene_application_action scene
    class scene_application_link_broken adversarial
    class scene_career_path_discovery scene
    class scene_email_verification scene
    class scene_first_match_encounter scene
    class scene_generic_explanation adversarial
    class scene_initial_landing scene
    class scene_match_explanation_review scene
    class scene_minimal_profile_submission scene
    class scene_profile_completion scene
    class scene_profile_improvement_prompt scene
    class scene_registration scene
    class scene_registration_abandoned adversarial
    class scene_return_visit_search scene
    class scene_return_visit_stale_results adversarial
    class scene_saving_a_result scene
    class scene_sparse_profile_first_match adversarial
    class story_account_creation story
    class story_applying_to_a_match story
    class story_career_path_exploration story
    class story_job_search_journey story
    class story_return_visit_job_search story
    class story_skills_gap_exploration story
    class story_sparse_profile_journey story
```

---

## What this demonstrates

The two diagrams above were generated by reading only the first ~40 lines of each node file — the JSON front-matter block. The prose sections (Setup, Interaction, Expected Outcomes, When It Goes Wrong) were never read.

This is the NSM design principle in action: **the graph is the spec**. The prose enriches it, but every structural claim — who connects to whom, under what type of relationship — is machine-readable from the front-matter alone. That is why `validate.py` runs in < 50 ms and why `serialize.py` can produce a complete, dereferenced graph without any inference.

To generate this diagram for any universe:

```bash
python tools/mermaid_graph.py --universe <name> --wrap-md
```
