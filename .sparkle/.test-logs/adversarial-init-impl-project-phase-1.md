# Adversarial verification: init-impl-project, phase 1
# mutation: n/a - mutmut is not installed and has no [tool.mutmut] config; adding a dependency is forbidden.
# Variants below are hand-broken edits of tools/init_impl_project.py, each restored after its run
# (md5 da72595cb28d13b938d394d0e46bcd7d before and after).

CANDIDATE: test_universe_name_that_is_a_file_under_the_root_exits_1_and_creates_nothing
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (VA: line 64 universe_dir.is_dir() changed to universe_dir.exists(); the 12 original tests all pass on it)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_template_comes_from_the_tool_not_the_current_directory
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (VB: line 48 _TEMPLATE changed to Path("templates") / "CLAUDE.md", read from the cwd; the 12 original tests all pass on it)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_root_failure_prints_the_engines_message_verbatim_and_runs_no_exporter
Technique: fault-injection
Disposition: kept
Clean run: pass
Variant run: fail (VC: line 60 prints a fixed "Error: universes_root could not be resolved" instead of the engine's message, which the 12 original tests all pass; also VE: the try/except at lines 57-61 removed)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_a_failed_export_does_not_install_claude_md
Technique: fault-injection
Disposition: kept
Clean run: pass
Variant run: fail (VD: CLAUDE.md copy block at lines 76-81 moved before export_context; the original stdout-order tests also catch this one)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_empty_universe_name_exits_1_and_creates_nothing
Technique: edge-case
Disposition: discarded
Clean run: fail (DEFECT: init_project("", out) returns 0 and writes a merged export of every universe under the root; not committed, because it fails on unmodified code)
Variant run: fail (not run as a proof; this is a real defect, routed to the fix loop)

CANDIDATE: test_dot_universe_name_exits_1_and_creates_nothing
Technique: edge-case
Disposition: discarded
Clean run: fail (DEFECT: same root cause as the empty name; init_project(".", out) returns 0)
Variant run: fail (not run as a proof; same defect as above)

# ── Run 2 (after the fix loop added the direct-child check at line 66) ──
# mutation: n/a for mutmut (still not installed). 18 hand-made variants of tools/init_impl_project.py,
# each restored after its run (md5 cd935db6e227570a06f96a76ca78f18f before and after).
# The 20 tests killed 11/18. Survivors: V1 line 66 `universe_dir.parent != root` (no resolve),
# V2 line 66 `universe_dir.resolve().parent != root` (root not resolved), V3 line 66
# `universe_dir.parent.resolve() != root.resolve()`, V9 line 66 lexical name check
# (`universe_name in ('', '.') or '/' in universe_name`), V10/V11 line 36 SystemExit(0)->(1)/removed
# (equivalent: main() always raises SystemExit, so runpy.run_module never returns),
# V12 line 79 exists()->is_file(). With the two kept tests below: 15/18 killed.
# fault-injection: the only raise named (line 36) is unreachable (V10/V11), so there is no seam to inject a fault into; no candidate.

CANDIDATE: test_a_universe_root_reached_through_a_link_still_exports
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (V2: line 66 `!= root.resolve()` changed to `!= root`; a root that is a symlink/junction then refuses a real universe; the 20 tests all pass on it)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_a_universe_linked_in_from_outside_the_root_exits_1_and_creates_nothing
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (V1: line 66 `universe_dir.parent != root`; also V3 `universe_dir.parent.resolve()` and V9 lexical name check; the 20 tests all pass on each)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_a_name_windows_maps_onto_a_universe_exits_1_and_creates_nothing[three-pigs ]
Technique: edge-case
Disposition: discarded
Clean run: fail (DEFECT, Windows only: init_project("three-pigs ", out) passes line 66 because Windows strips the trailing space for is_dir()/resolve(), then export_context finds no nodes and exits 1 after line 73 has created out/ and out/story-spec/; not committed, because it fails on unmodified code)
Variant run: fail (not run as a proof; real defect, routed to the fix loop)

CANDIDATE: test_a_name_windows_maps_onto_a_universe_exits_1_and_creates_nothing[three-pigs.]
Technique: edge-case
Disposition: discarded
Clean run: fail (not a defect: Windows maps "three-pigs." onto three-pigs and the full, correct export is written with exit 0; the candidate's expectation was wrong)
Variant run: fail (not run; discarded)

# ── Run 3 (after fix-loop iteration 2 added the exact-name check: `universe_name in listed`, line 66) ──
# mutation: n/a for mutmut (still not installed). 12 hand-made variants (W1-W12) of the new check,
# each restored after its run (md5 2052a0655e9e9145bab64616f6abc2fe before and after).
# With the 23 tests (Windows): 5/12 killed (W1 removed, W2 strip(), W8 resolve-parent removed,
# W10 check moved after mkdir, W12 or->and). On Linux the only kill of W1 (the "three-pigs " test)
# does not discriminate, because "three-pigs " is no directory there. Survivors: W3 case-insensitive
# compare, W4 p.stem for p.name, W5 exact-name check moved last, W9 rstrip('/\') before the compare.
# Equivalent (not counted as gaps): W6 is_dir() removed, W7 is_dir filter on the listing removed,
# W11 listing root.resolve() - the exact-name match against a directory-only listing implies both.
# With the three kept tests below: 9/12 killed, the remaining 3 equivalent.
# Case on Windows: "Three-Pigs" opens three-pigs, but with the check removed the export is labelled
# "Three-Pigs" (universe.json universe.name, context.md heading) - the same for "three-pigs/".
# Refusing every alias (exit 1, nothing written) matches Linux, where the name is no directory.
# fault-injection: the only new dependency call is root.iterdir(); its OSError has no handler (the
# known OSError/traceback class, not re-filed), so there is no handling to assert; no candidate.

CANDIDATE: test_an_alias_of_a_universe_name_exits_1_and_creates_nothing
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (W1 exact-name check removed - also on Linux via "three-pigs/" and "./three-pigs"; W3 case-insensitive compare; W9 rstrip('/\') before the compare; W10, W12)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_a_universe_folder_name_with_a_dot_exports
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (W4: line 63 listing built from p.stem instead of p.name refuses "three-pigs.v2"; the 23 tests all pass on it)
Kept as: tests/test_init_impl_project.py

CANDIDATE: test_an_unlisted_stream_name_is_refused_before_the_filesystem_is_asked
Technique: edge-case
Disposition: kept
Clean run: pass
Variant run: fail (W5: exact-name check moved after is_dir()/resolve(); is_dir() on "three-pigs::$DATA" raises PermissionError on Windows; the 23 tests all pass on it)
Kept as: tests/test_init_impl_project.py
