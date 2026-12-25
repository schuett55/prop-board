# Pops & Props: notes for editing

Private-use NFL and NBA pick'em board for a parent and adult son. Free tools only, no AI in the daily run. The owner edits from an iPhone and has no computer, so make the changes for them and keep replies short.

## How it runs
- `.github/workflows/refresh.yml`: hourly 9 AM to 9 PM Central, plus Run workflow. Needs secrets PROPLINE_KEY and BOARD_PASS. Pushing alone does not update the live page: start the workflow after a push and check that it passes.
- `run.py`: pulls odds, injuries and weather from PropLine (free plan: 1,000 requests a day), runs the engine, encrypts the results into `site/board.json` and the history into the `history` branch.
- `engine.py`: box scores (nflverse, SportsDataverse), fair chances, injury bump, best slips, grading, record.
- `index.html`: the whole page. Unlocks board.json in the browser with the passcode.

## Rules that matter
- Fair chance = median no-vig price across sportsbooks. Value = fair x Underdog multiplier / 0.5373. Best slips need 3+ books, one pick per player, spread across games, no questionable players, no passing or receiving overs in 15+ mph wind (tiny lines excepted).
- The slip rules exist twice, in `engine.py` (graded slips) and `index.html` (what is shown). Change both together.
- Never edit or drop graded results, and never delete the `history` branch.
- Test a new rule on past games first when the data exists. Keep it only if it beats what the books expected over 500+ graded lines. Change one rule at a time.
- The injury bump was fitted on past seasons and is shown but does not affect picks yet. The Record tab tracks it.
- Never print picks, odds, the key or the passcode in the public run log. Never ask the owner for the key or passcode.
- Show honest odds. No profit promises. Small stakes.

## Ideas not built
Beat-the-close check, same-game legs that fit together, Betr and PrizePicks payouts, own projections (last, only if tested). The owner does not want a personal slip log.
