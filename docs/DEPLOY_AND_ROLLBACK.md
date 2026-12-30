# Going live, and going back
**Only after the owner writes a clear yes to that exact commit.** ChatGPT never deploys. Claude deploys what was approved, nothing else.

## Before
1. `python kit/run_all.py` passes, and `tests.yml` is green on the branch.
2. The commit on the approval is the commit on the test output. Any later change to an app file means testing again.
3. Safari and the real board pass on that commit (`rulecheck.yml` on `audit20-fixes`, run = `live`).
4. The slips on the board before and after are compared. A change to Auto that was not announced stops the release.
5. No football or NBA kickoff in the next hour, and no frozen check running.

## Release
1. Put only the approved app files on `main`: `engine.py`, `news.py`, `index.html` (for the waiting fixes).
2. Start `refresh.yml`. It rebuilds the board and the page. Check that it passes.
3. Restart `news.yml` if `news.py` changed, `live.yml` if `live.py` changed: a running one keeps its old code.
4. Page only change: start `page.yml`, no odds requests.
5. Open the page on a phone: picks, Customize, Record, My slips.

## Going back
1. Restore those files from the last good commit: `git checkout d009b9fd8a2727b5e618016df5fd0f348103eb53 -- engine.py news.py index.html`, commit to `main`.
2. Start `refresh.yml`, restart `news.yml`.
Never roll back the `history` branch. Tested on the sample: the older engine reads what the newer one saved, 198 slips and 2,157 lines, 0 changed, and 0 results changed going forward again. The only loss is the tag that says a line was graded with the new checks.

## What was checked about going back (Audit 22)
- **Phone:** slips and checkout amounts saved on the live version and on the fixed one come through going back, closing, reopening and going forward again, letter for letter. Size, bet, boost and Your picks too. A lock survives a refresh.
- **Results:** real saved days in both sports. Everything graded before going back keeps its result and money. Open slips are finished by the live version.
- **New fields:** the live engine and page ignore them. Every tab draws with either page on either board.
- **Alerts:** each watcher reads the other's memory and sends nothing twice.
- **What going back does bring back:** the old faults. Results still open then are graded the old way, where a missing box score could read as 0 or void.

`python kit/rollback_sample.py` repeats the engine part on any change.
