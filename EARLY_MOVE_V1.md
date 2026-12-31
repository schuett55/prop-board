# NBA 12 hour price movement: FINAL rules, version 1
December 31, 2026, saved before the run. One run. Development data November 29 to December 28. Offline, no results opened, no requests. **Not a test of an edge.**

**Signals (5):** own rate, season average, pace, minutes left open, unsteady minutes. Closing study's formulas with the cutoff's number. Game total and team points are left out: no price for them exists at the cutoff.

**Quotes.** The price standing at a moment is the last change on file at or before it. Usable: a half number, over and under both there, both sides together 100 to 120%. If the standing price is not usable the book is MISSING at that moment. No older price is put in its place.
**Panel.** The books with a usable price at exactly 12:00:00 before the scheduled tip. Fixed there. Copies are one book. A line qualifies with 3+ panel books on one number, L0 (most books, then the lower number).
**End.** Strictly before the scheduled tip. SURVIVING = panel books with a usable price at the end. Under 3: left out and counted.

| | A. Number | B. Chance on the same number |
|---|---|---|
| Outcome | Up, same, down: most common number of the surviving books at the end against the same books at the cutoff | Middle chance of the books that are on L0 at BOTH moments, end less cutoff. The same 3+ books each time |
| Main score | Multiclass Brier: sum of (chance given - what happened) squared over up, same, down | Mean absolute error, in percentage points |
| Baseline 1, no movement | Up and down equally likely. How often a number moves is fitted on the first 14 days | Always 0. Nothing to fit |
| Baseline 2, plain drift | Up, same, down by a line on the cutoff chance, fitted on the first 14 days | A line on the cutoff chance, least absolute error, first 14 days |
| All five signals | Baseline 2 plus the five, fitted on the first 14 days | The same |

**Together PASSES** for A or B only if, on the last 14 days, it beats BOTH baselines with the whole 95% range better.
**One signal at a time, 10 looks.** Slope next to the cutoff chance, all days. A LEAD needs all four: 99.5% range off zero, same direction in the first and last 14 days, the top against bottom fifth pointing the same way, and big enough:
- **A: 5 points** of NET upward movement (share up less share down), top fifth less bottom fifth.
- **B: 0.5 percentage points** of chance, top fifth less bottom fifth.
Off zero but smaller: "real but too small". Ties at the edge of a fifth all count.
**Unit:** whole days, redrawn 4,000 times, seed 1. By game shown, not judged. The version with books that joined later is shown, not judged.

**Earlier games.** Used only if scheduled to start 4+ hours before the cutoff. **That is a stand-in for "over", not proof.** When each box score came out was not recorded, so point-in-time availability is NOT verified.
**Who he is** comes from earlier games only, never from tonight's box score. Two men with one name on these teams, a missing number, under 8 games: refused and counted.

**History limits, reported with the result.** The file holds price CHANGES. It never says a line was taken down, so a price that did not change may be still, stale or gone. Reported: panel books missing at the end, books with no change after the cutoff, and how old the end price is.
