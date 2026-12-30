# Setup
Needs Python 3.12 or newer (built on 3.12, also run on 3.13). No keys, accounts or internet once the packages are in.
```
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r kit/requirements.txt
playwright install --with-deps webkit             # Safari's engine. Or use Chrome: ENGINE=chromium EXE=/path/to/chrome
python kit/run_all.py                             # everything, about 3 minutes
```
No browser? `QUICK=1 python kit/run_all.py` runs all but the page tests. Say so when you return the change.

| Command | What it does |
|---|---|
| `python kit/run_sample.py serve` | Builds both boards from the sample, opens the real page at localhost:8900. Passcode `made-up-board-only` |
| `python kit/run_sample.py compare` | Live engine against yours on the sample: every line, slip, chance, payout and result |
| `python tests/test_engine.py` | Grading, Record money, Prop of the day |
| `python tests/test_news.py` | Refresh requests, stale prices |
| `python tests/test_page.py` | Customize against exhaustive search, locks, ties, phone states |
| `python kit/page_sample.py` | Every tab in both sports, pictures in kit/out |
| `python kit/check_safety.py` | No keys, no publishing, no way out to the internet |

## Folders
- top level: the app (`engine.py run.py common.py live.py news.py alerts.py page.py index.html sw.js`) and about 170 research scripts, one question each
- `tests/` permanent regression tests, made-up data
- `kit/` sample data, offline runner, safety check; `kit/baseline/engine.py` is the engine that is live now
- `dev/` page checks that need a locked board; `audit20/` the scripts behind Audits 20 to 22
- `docs/live_workflows/` the real GitHub jobs as plain text, for reading only
- `research_branches/` code and method notes of the frozen experiments (kit only)

## Packages
pandas, pyarrow, numpy (engine), cryptography (the lock), playwright (page tests), pywebpush (alerts; never used by a test). The page has no packages and no build step.

## Sample data
`kit/sample/box`: public box scores from nflverse (CC BY 4.0) and SportsDataverse, cut to the columns the engine reads, every player renamed. `kit/sample/odds`: 14 games on December 27 in the shape the odds feed sends, with prices made up at random near 50%. **They say nothing about how the app performs.** Use them for correctness only.
