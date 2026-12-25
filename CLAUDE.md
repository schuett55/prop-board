# Pops & Props: notes for editing

Private-use NFL and NBA pick'em board for a parent and adult son. Free tools only, no AI in the daily run. The owner edits from an iPhone and has no computer, so make the changes for them and keep replies short.

## How it runs
- `.github/workflows/refresh.yml`: hourly 9 AM to 9 PM Central, plus Run workflow. Needs secrets PROPLINE_KEY and BOARD_PASS. Pushing alone does not update the live page: start the workflow after a push and check that it passes.
- `run.py`: pulls odds, injuries and weather from PropLine (free plan: 1,000 requests a day; quarter, half and team lines ride in the same request, so keep it to one odds request per game), runs the engine, encrypts the results into `site/board.json` and the history into the `history` branch.
- `common.py`: PropLine calls and the passcode lock, shared by `run.py` and `live.py`.
- `.github/workflows/live.yml`: starts hourly 10:43 AM to 10:43 PM Central, stays up while games are on, and leaves if none are close. A running watcher keeps its old code, so after changing live.py cancel it and start it again.
- `engine.py`: box scores (nflverse, SportsDataverse), fair chances, injury bump, best slips, grading, record.
- Phones cache the page for about 10 minutes. run.py stamps the published page (PAGEVER) and board.json with the same version, and an older page refetches itself once. Leave PAGEVER as is in index.html.
- `index.html`: the whole page. Unlocks board.json in the browser with the passcode.

## Rules that matter
- Fair chance = median no-vig price across sportsbooks. Value = fair x Underdog multiplier / 0.5373. Best slips need 3+ books, one pick per player, spread across games, no questionable players, no passing or receiving overs in 15+ mph wind (tiny lines excepted).
- Quarter and half player lines (market key plus @q1 or @h1) and team bets live only in the Team/1Q tab. They can enter Best slips under the same 3+ books rule, with one team bet per game. The Record tab grades them in their own tables, so they never mix into the full-game angles.
- "2+ catches" style prices have no under, so quarter and half chances take .92 of the raw price (.875 at BetMGM). Measured Dec 2026 on about 1,400 lines that had both.
- PropLine does not send Underdog's team prices. Team payouts are estimated as .49 / fair chance, so a team bet always scores a little under fair and cannot win a spot on a guessed price. If real prices show up, use them.
- As of Dec 2026 Underdog posts NFL quarter and half player lines but not NBA ones in the feed. The NBA lines show the sportsbooks' number and cannot be added until Underdog posts them.
- NBA quarter stats come from SportsDataverse play-by-play. Lines wait, not zero, when that file is missing.
- "Pairs to be careful with" (Picks tab, once called Legs that fit) warns about same-team pairs that hit together more often. FIT in engine.py holds the tested pairs and strengths. Checked Dec 2026 on box scores with stand-in lines, not real betting lines: QB pass yards with his top receiver's yards hit together about 26-29% more often than chance in both halves. Two receivers on one team, NBA teammates' points and two rebounders showed nothing, so they are left out. QB pass yards with his own RB's rush yards hit together less.
- Underdog lowers the payout for pairs like these and the amount is not in the feed. Owner's test, Dec 25, 2026: Allen pass yards + Moore receiving yards + Nix 1Q pass yards paid 4.54x, not 6.5x, about 73 cents per $1. Three unrelated legs from the same game paid the full 6.5x. So Best slips never put a passer with his own team's catcher (tied() in engine.py and index.html), and the section is a warning, not a suggestion.
- The Hail Mary (NFL) and The Buzzer Beater (NBA) are the long shot slips, 3, 4 and 5 legs, opening on the biggest one there are enough good legs for: harder full-game overs at 33-48% from any number 3+ sportsbooks post, each with 2+ reasons (hit it in half his last 10, top-8 soft matchup, 10%+ more playing time, a regular out per the injury bump, game script, weather). At least one must be about the player, not just the game. NBA starters are skipped when the spread is 12 or more. The injury, weather, total and NBA script reasons were not part of the test below. No passing TD, interception or defensive lines, no one with a gap in his games. swing() and pickswing() in engine.py build it, one overall and one per game; the page only shows it. Saved as sizes 9, 94 and 95 in slips.json. Never pad one with a leg that has fewer than 2 reasons. The owner asked for believable numbers, not lottery tickets.
- Tested Dec 2026 on harder stand-in lines: 0 reasons went over 38-39%, 1 reason 42-43%, 2 reasons 46-48%, 3 reasons 51-52%, in both sports and both halves. Those were not real betting lines, so the page uses the sportsbooks' chance and claims no edge. Judge it by the leg hit rate in Record.
- Anytime TDs (NFL) show in Lines and can be Hail Mary legs at 30-55%, two at most. They stay out of Best slips. Most books post only a yes price, so it is cut to .95. TD reasons: scored in 4 of 10, 5+ chances inside the 10 in 5 games, team expected to score 26+, soft matchup, more playing time, favored RB. Tested Dec 2026 on 2021-26: they find likelier scorers but do not beat a basic price, so never call them an edge.
- The owner compares our payout with Underdog's by eye and turned down a box for typing it in, and a live slip tracker.
- The Record tab counts every pair, not just the ones shown.
- Player history is this season only and counts games he played. Each bar shows date and opponent (@ means away), with a Last 5, Last 10 and Season switch that changes only the view; picks still use the last 10. "Careful" notes flag missed games (last 2+ NBA or 1+ NFL, or 3+ of the team's last 10) and new teams. They are warnings and do not remove a pick.
- Slip worth on the Picks tab covers Standard, Flex and a boost the owner types in. From Underdog's help pages, Dec 2026: a boost token adds its % of the profit (winnings minus entry) as bonus cash. Flex pays 3.25/1.09, 6/1.4 and 10/2.5 for 3, 4 and 5 legs. On a Flex miss, legs over 1x add nothing. Check these pages again if payouts look off. The Record tab still tracks Standard with no boost.
- The Game picker (all tabs but Record) limits everything to one game. A one-game slip skips the spread-across-games rule, must use both teams, and will not pair a QB's pass yards with his own RB's rush yards. It is not the graded Best slip.
- Started games are hidden everywhere but Live now (button by Reload). `live.yml` runs `live.py`, which follows games under way and rewrites the locked `live.json` on the `live` branch. The page reads it from GitHub, so nobody has to sign in. It compares Underdog's live full-game player lines with 3+ sportsbooks and drops pregame-only books and books over 5 minutes behind. Live lines are not graded.
- A live bargain is usually one side running behind. Dec 25, 2026: a slip showed 122 cents and was gone two minutes later, with books read up to 135 seconds apart. So live.py drops book prices over 2 minutes old, and the page calls a price good only if it also beat fair in the pull before. New ones say "Just popped up, wait" and stay out of Closest live 3.
- live.py pulls about every 2 minutes at halftime, otherwise every 2.5 to 15. Each pull of a game costs two requests (odds and live stats) plus one for scores. pace() spreads what PropLine says is left until it resets (midnight UTC, 6 PM Central in winter) or the games end, keeps 35 an hour for the board, and falls to halftime only when short.
- Live now shows "Has 4, needs 2 more" from the live box score, which can trail by a minute or two. Lines with fewer than 3 books sit in a folded list with no price check and cannot be added to a slip.
- PropLine cannot be called from the page (the owner's phone test failed Dec 25, 2026), so the key is never put in the board or the page. Keep it that way.
- The slip rules exist twice, in `engine.py` (graded slips) and `index.html` (what is shown). Change both together.
- Never edit or drop graded results, and never delete the `history` branch.
- Test a new rule on past games first when the data exists. Keep it only if it beats what the books expected over 500+ graded lines. Change one rule at a time.
- The injury bump was fitted on past seasons and is shown but does not affect picks yet. The Record tab tracks it.
- Never print picks, odds, the key or the passcode in the public run log. Never ask the owner for the key or passcode.
- Show honest odds. No profit promises. Small stakes.

## Ideas not built
Beat-the-close check, Betr and PrizePicks payouts, own projections (last, only if tested). The owner does not want a personal slip log.
