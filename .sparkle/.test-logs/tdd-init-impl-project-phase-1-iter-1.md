TDD FIX - init-impl-project-phase-1 - Iteration 1
Trigger: Step 8b defect
Fix Applied: yes
Reproduction: python -m pytest tests/test_init_impl_project.py -k not_a_direct_child (4 failed, code 0 not 1); or python tools/init_impl_project.py --universe "" --output <dir>
Root Cause: init_project built universe_dir = root / universe_name and only checked is_dir(). For "" and "." (and "a/..") the path IS the root, which is a directory, so the check passed and the exporters merged every universe under the root. Names with a separator ("a/b", "../x") are also accepted when they point at an existing directory outside the root's direct children.
Falsifying Observation: the 4 new parametrized cases ("", ".", "three-pigs/characters", "three-pigs/..") all returned 0 on unmodified code (so the is_dir()-only check was the sole gate); after adding the direct-child check all 4 return 1 with nothing created, and the existing three-pigs happy-path runs still return 0.
Hypotheses Eliminated:
- the CLI argument parsing swallows the empty value -> argparse passes "" through; init_project("") reproduces in-process with no CLI involved
- resolve_universes_dir returns a wrong root -> the other tests that use it pass; the root is correct, the child check is what is missing
Fix: require universe_dir.resolve().parent == root.resolve() in addition to is_dir(), before any write; same error message and exit 1.
