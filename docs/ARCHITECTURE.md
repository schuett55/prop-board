# How it works
```
PropLine odds ──> run.py ──> engine.py (Underdog) ──┐
box scores ─────────────────> engine.py APP=pp ─────┴─> locked board.json ──> GitHub Pages ──> index.html on the phone
                                  │                                                              ^
                                  └─> log/ (slips, lines, results) ──> locked `history` branch   │
news.py: injuries, low lines, good prices ──> asks for a new board, sends alerts                 │
live.py: scores and live lines ──> locked `live` branch ─────────────────────────────────────────┘
```
| Part | Job |
|---|---|
| `common.py` | Settings, odds calls, the passcode lock (AES-GCM, PBKDF2) |
| `run.py` | Pulls events, injuries, odds and weather, runs the engine twice (Underdog, PrizePicks), locks the board and history |
| `engine.py` | Box scores, fair chances, slips, grading, Record. One pass, writes `data.js` and `log/` |
| `index.html` | The whole page. Unlocks the board in the browser. Holds its own copy of the slip rules |
| `news.py` | Runs 8 AM to 10 PM. Injuries, low lines, good prices, asks for refreshes |
| `live.py` | Runs while games are on. Live scores and lines, halftime alerts |
| `alerts.py`, `sw.js` | Web push to up to four phones |

**Rules that catch people out**
1. Slip rules exist twice, `engine.py` (graded) and `index.html` (shown). Change both together. The list is in RULES_NOW.md, "Working rules".
2. Fair chance = the median of the sportsbooks' prices with their cut removed. Value = fair x multiplier / .5373.
3. `kit/run_sample.py` finds the clock line in `engine.py` by its exact text. Leave that line alone.
4. `PAGEVER` in index.html is stamped at publishing. Leave it.
5. Graded results are never edited or dropped. A new grader marks its own work (`gv`) and leaves the old alone.
6. A result is given only when the box score is final and adds up. Missing is "waits", never 0.
7. NFL and NBA rankings are separate experiments. A finding in one does not move the other.
8. History has saved fields older pages do not know. New fields are fine, renaming or removing one is not.
