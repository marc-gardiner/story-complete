TDD FIX - init-impl-project-phase-1 - Iteration 2
Trigger: Step 8 review finding
Fix Applied: yes
Reproduction: python -m pytest tests/test_init_impl_project.py -q -k windows_maps  (red before the fix: output folder exists after exit 1)
Root Cause: the pre-write check in init_project used universe_dir.is_dir() and universe_dir.resolve().parent == root.resolve(). Windows drops a trailing space when it opens a path, so "three-pigs " passed both, mkdir then made the output folder, and export_context found no files in the literally-named path and exited the process with 1.
Falsifying Observation: the catching test failed on the unfixed code with captured stderr "Error: no nodes found in ...\universes\three-pigs " and the output folder present, so the check was passed and the failure came after the first write. After the fix the same test passes with the folder absent, and test_a_universe_linked_in_from_outside_the_root_exits_1_and_creates_nothing still passes, so the resolve check is still doing its own job.
Hypotheses Eliminated:
- export_context should be fixed to create nothing on failure -> it lives in tools/nsm_context.py (out of scope) and the promise is "refuse before the first write"
- iterdir alone is enough -> a link inside the root that points outside is listed by iterdir; the linked-in test needs the resolve check
Fix: also require the name to be in {p.name for p in root.iterdir() if p.is_dir()} before any write, keeping the existing checks and message.
