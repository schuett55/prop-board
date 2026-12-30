# Correction to the past games test. Clock when this was written: 2026-12-29 22:33 CST. Committed BEFORE the rerun
Asked for by the outside audit. curves.py, CURVES.md and RESULTS.md stay as they were; curves2.py is new.
TIME: CURVES.md says 10:35 PM. That was typed by hand and wrong. The clock on commit d1bf6ab is 10:25:31 PM, and the job started after it. Times are taken from the clock from now on.
1. MISSING IS NOT ZERO. The first run scored a stat as 0 when none was found, in football even for stat types we do not keep. Now football results come from nflverse's official weekly file. No row there counts as 0 only if the player had an offensive snap that day, and only for catching, rushing and passing. Everything else unknown is left out and counted. Basketball needs a box score row with minutes and every needed column filled, and one player by that name that day.
   Also shown: the same with every filled in 0 left out. That leans the other way on purpose (it drops real zeros), so the truth sits between.
2. REAL MILESTONES ONLY: prices the book itself names "10+ points". A plain Over whose Under is missing is counted apart and not used.
3. NO STALE FILES: each extraction gets its own new folder and a random token, must end without an error, must hold the token, 1,000+ rows and the right season. Anything else stops the job with an error and prints no result.
4. COVERAGE counts every bet, also those where no center number exists.
5. GAPS: how far one sided and two sided chances sit apart on the same number, with the share over 5 points, not just the middle.
Pass marks for one sided prices: unchanged from CURVES.md.
THE LIKELY UNDER FINDING SURVIVES only if, with 1 and 2 in place, overs said 10 to 30% still miss by 1.0 point or more to the low side, with the whole day range under 0, in NBA first half, NBA second half AND NFL 2026, and the NFL one also holds with filled in zeros left out. Even then it is a lead for new games, not a rule: it was found on these same games.
