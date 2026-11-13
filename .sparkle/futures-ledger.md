# Futures Ledger

One structural reading per closed task, appended by `/sparkle:close`.
Append-only: never edit or delete a row — the series IS the signal, and a
corrected row destroys the trend it was correcting. `git log` is the timeline.

Every gate in sparkle asks *does it work?*. This file is the other half of the
question — *what did shipping it cost the structure?* — and it is worthless on
the day it starts, load-bearing three months later.

Columns are the components, and nothing sums them: a composite cannot tell you
which dimension is drifting. `Large` counts production files
over the scanner's line limit; `Hotspots` are the production files that task
touched, which is what makes "the same file, K close-outs running" answerable.

| Date | Task | Large | MaxLines | MaxImports | Test% | TODOs | Hotspots |
|------|------|------:|---------:|-----------:|------:|------:|----------|
| 2026-11-13 | init-impl-project | 4 | 1019 | 19 | 87 | 0 | tools/init_impl_project.py |
