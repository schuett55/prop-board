# Who moved? A forward test. Frozen Dec 29, 2026, before the first new game

Research only. Nothing here is read by the app, the board, the alerts or either shadow copy. Code: branch `movestudy`. Log: branch `movelog` (locked). The discovery sample (196 NBA and 66 NFL games to Dec 28, 2026) stays in `clockpast` and is never mixed in.

**The question.** When a pick looks good on Underdog because the SPORTSBOOKS moved and Underdog did not, does it hit more than it needs to? Main test: NBA, overs and unders together. Everything else is a side question.

**New games.** Games that start on or after Dec 30, 2026, 12:00 AM Central, and are not in the discovery sample. Full game player numbers only, no touchdowns or sacks. A game waits until its box score is in.

**One pick per prop.** Looked at 4, 3, 2, 1, half and a quarter hours before the start. A prop (player, game, bet type) is logged once: the first look where a side is worth 1.00 or more (books' chance x the listed payout) with 3 or more books. If both sides are, the one worth more. Later looks at the same prop are ignored, whatever group they would be in.

**Books' chance.** The middle of the no-vig chances of up to 11 sportsbooks, each moved to Underdog's number when it is on another one (the app's own method).

**A real move.** Everything is read at Underdog's number at the moment of the look, now against 15, 30, 45 and 60 minutes earlier. Underdog moved: its own chance changed 3 points or more. The books moved: their middle chance changed 2 points or more. Same cut offs as the discovery run.

**Feed swaps are not moves.** A source that is on a number and price (within 1 point) it already showed 1 to 3 hours before the look counts as not having moved.

**Groups.** Books only, Underdog only, neither, both, uncertain. Uncertain: both moved within 2 minutes of each other, or the only move came within 2 minutes of the look, or a move's time cannot be found, or a price from an hour before is missing, or the feed does not show Underdog's line still up at the look (last seen before it, or the bet type was pulled).

**Logged for each pick.** Sport, date, player, bet type, side, number, group, minutes before the start, books' chance then, books' chance at the start on the same number, Underdog's listed payout and the estimated slip payout, break-even for both, how many books, how far apart, move times, how many minutes that number and payout stayed up, injury and lineup news for his team with its time, stat, hit or miss. A stat exactly on the number is a push and is kept out of the rates.

**Payouts.** PropLine drops Underdog's multiplier when a game ends. `listed` is the American price it keeps. `slip` is our estimate of what a slip leg pays, from 1,882 lines read on Dec 27, 2026, checked against his slips. Real totals can differ.

**Confidence.** 95% ranges come from redrawing whole games and whole days, and the wider one is used, so several props from one player, game or night do not count as separate proof. Also shown: players and games behind each group.

**Milestones.** 300 new picks in a group is a first review, not proof. The main test is read once, on the first 300 NBA books only picks. Weekly numbers are for watching. No cut off, group or look time changes because of a result. A bug fix is written below with its date, and the old rows stay.

**Rows are never changed or removed.** Every row carries the fingerprint of the method that made it, and the run stops if the fingerprint is not the frozen one.

**Known blind spot.** The feed does not show Underdog hiding one player's line for a few minutes and putting it back, so a logged price may not always have been open to bet. The old sample had no check at all when it was found; a check on its 142 NBA games from Dec 8 on had the line still up later for 313 of 316 books only picks.

**The old sample under these exact rules** (for comparison only, never pooled): NBA books only 409 picks, said 50.6, hit 62.1, needed 49.3 listed and 52.0 on the slip estimate; Underdog only 434, 48.7, 41.0, 47.6 and 50.8; neither 3,042, 48.4, 47.9, 47.8 and 51.0. NFL books only 51 picks hit 43.1, needed 50.5. The two cut offs were chosen on that sample, so new games are expected to come in lower.

## Changes
Jan 1, 2027: bug fix in the collector only (movepull.py). A list of saved news and the function that reads Underdog's last seen times shared one name, so the first collection stopped before it saved any game. The name was changed. No rule, cut off, group or look time changed, movestudy.py is untouched and the fingerprint is the same.

Jan 1, 2027, 11 AM Central: bug fix in movestudy.py, the collect step only, approved by the owner for this branch. The study scripts it runs reuse short names (k, L), which overwrote the saved row count and, for football, the log itself, so its own safety check stopped it. The collect step now keeps its own names. All 17 functions, every cut off and constant, the payout map and the grading files are identical, and the moved steps match line for line. No rule, group, look time, price formula or grading changed.
Fingerprints: 227ddfd74bd7 (Dec 29, 2026, to Jan 1, 2027, no game and no pick logged under it) and c0891dfaec3d (from Jan 1, 2027). Before the change the saved log was opened and held 0 games and 0 picks (logcheck.py, run 53170311808). That log is kept on branch movelog-before-c0891dfaec3d. No result had been read.
