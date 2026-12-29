# Pops & Props: notes for editing

Private-use NFL and NBA pick'em board for a parent and adult son. Free data and hosting plus PropLine Hobby ($9 a month), no AI in the daily run. The owner edits from an iPhone and has no computer, so make the changes for them.

**Names** (his ask, Dec 28, 2026): the two kinds of slips are "Overs + unders" and "Overs only". Never call them his or his son's, in the app or in chat. Live the same day (his yes): a two-way switch under the sizes (#ou) in place of the two checkboxes. In football Overs + unders means our two tested unders; in the NBA any under. S.ov and S.oo still hold it.

**How to talk to him** (his ask, Dec 27, 2026: one chat was too quiet, he liked the one that explained). Talk like a friend who knows the numbers. Answer first, then why, in plain words with the real numbers ("hit 40%, needed 44%"). When he sends a slip, go leg by leg: good, fine or weak, and the reason. Say what you'd do. Say what is not sure and correct your own mistakes. While working, say what you're checking and why. About a screen or two on a phone, bold for the main points, a small table when comparing. No jargon, file names or code. End with one clear next step or question when there is one.

This file is what is true now. The story behind each line (full numbers, dates, payouts, slips) is in `NOTES.md`: search it, do not read it all. KEEP THIS FILE UNDER 45,000 CHARACTERS (it hit 108,000 on Dec 28, 2026 and slowed every chat; check with wc -c before each push). A new test gets ONE line here with its final result, the write-up goes at the bottom of NOTES.md. When a result changes, replace the line, do not add under it.

**How they bet** (his words, Dec 28, 2026): mostly $2 to $5 a slip, now and then $6 to $15 on ones they like or build themselves, with the app as their compass. Happy winning $15 to $75. No payout target on any slip. The 2 pick Locks is where he'd bet $10 to $25.

**One chat changes the app at a time** (Dec 28, 2026): one chat does slips and fixes, another does research only and does not touch the app. Pull before every push.

## Never
- Never print picks, odds, names, the key or the passcode in a public run log. Never ask the owner for the key or passcode.
- PropLine cannot be called from the page, so the key never goes in the board or the page.
- Never edit or drop graded results. Never delete the `history` branch, or the `alerts` branch (every phone would have to sign up again). `diag` is a leftover, safe to delete.
- Show honest odds. No profit promises, no "edge". Small stakes.
- No real logos or player photos.

## Working rules
- Slip rules exist twice, `engine.py` (graded) and `index.html` (shown). Change both together: score()/sc(), pool(), best(), options(), tied(), high() (with noc() and `lc`), lowfirst()/lows1(), shuf(), ease(), tdleg()/tdl(), FLEX, GCUT. LOWS and NAME in news.py match LOWS in engine.py.
- Test a new rule on past games first when the data exists. Keep it only if it beats what the books expected over 500+ graded lines. Change one rule at a time. A result must hold in both halves of the data; with 100 looks a few hold by luck. Month-only results flatter overs.
- Show the owner a sample before a layout change. Write app text in plain sentences: contractions, last names, no labels like "Soft matchup:", "fewest" not "least", no cents (use Good, Normal or Low price). Prices show Underdog's way (px() = feed x 1.87).
- Requests: 5,000 a day, resets midnight UTC (6 PM Central in winter). On game days leave at least 1,500 for the afternoon and night: research pulls ran it dry on Dec 26 and stopped everything. PropLine's chat tools spend the same requests, and big bulk answers break them, so run those in a workflow. If Hobby ends, the limit is 1,000.
- After a push nothing is live until a workflow runs:
  - index.html only: start `page.yml` (keeps the lines, no requests).
  - engine.py or run.py: start `refresh.yml`. Check that it passes.
  - live.py or news.py: cancel the running watcher and start it again, it keeps its old code.
- Leave PAGEVER as is in index.html. sw.js must never cache pages. Never sort or change the list open_() returns, copy it first.

## How it runs
- `refresh.yml` (hourly 8:07 AM to 9:07 PM Central) runs `run.py`: PropLine odds, injuries and weather, then the engine, then a locked `site/board.json` and the `history` branch. One bulk odds request per sport (/sports/{sport}/odds with markets and bookmakers); a game missing from it is asked for alone. Weather kept 3 hours, 1 near kickoff. If PropLine does not answer, the board is left alone. Secrets: PROPLINE_KEY, BOARD_PASS.
- `common.py`: PropLine calls, BOOKS, passcode lock.
- `engine.py`: box scores (nflverse, SportsDataverse), fair chances, slips, grading, record. NBA quarter stats come from play-by-play; lines wait, not zero, when that file is missing. Tied ranks go by team name. Names also match by team and last name. A kickoff lists the kicker's team as the defense; put() adds the parts up (kicker and tackle grades before Dec 26, 2026 may be wrong and stay).
- `index.html`: the whole page, unlocks board.json with the passcode. open_(), day(), ngames() are kept for a second (once()) for speed. Phones cache it about 10 minutes; run.py stamps PAGEVER and an old page refetches once.
- `live.yml`/`live.py` (hourly start 10:43 AM to 10:43 PM, stays while games are on): locked, zipped `live.json` on the `live` branch, read from GitHub (needs iOS 16.4+). Pulls about every 80 seconds at halftime with 1,200+ requests left (RICH), else 110; otherwise 2.5 to 15 minutes by pace(). Drops book prices over 2 minutes old. Also sends NFL halftime alerts (no NBA on purpose): score, who is behind, up to two overs close to hitting (3+ books, 45 to 75%, worth .9+, good for two checks); games starting within 30 minutes share two buzzes; `bz` and `half` sit outside the lock.
- `news.yml`/`news.py` (8:12 AM to 10 PM): injuries every 10 minutes in the 4 hours before a game, else 30; NFL inactives every 5 in the last 100 minutes; NFL line check every 5 (paused at 400 requests left). "Out" goes to anyone with a line today, "questionable" only for players in today's slips. Buzzes 3 a day for `lo` and `uc` lines on the board, plus 5 a day for lines far under the books, once per line unless it falls lower. Starts a fresh board when a slip player is ruled out, a low line shows, or Underdog posts a new player (2+ bets, within 12 hours), 25 minutes apart at most. Sent items are in the `news` branch; the first look after that branch is made only takes notes.
- `alerts.py`, `sw.js`, `alerts.yml`: web push, Home Screen app only, iOS 16.4+. Each phone's code is a secret, ALERT_PHONE_1 to 4. The public key is ALERTPUB in index.html. Tapped alerts open ./?go=early, low, picks, injuries or half with &s=nfl or nba (openAt()).
- `past.yml` (Tuesdays 5:44 AM, or by hand): saves finished NFL games, Underdog's number history and the books' history in the `past` branch, then tests. PropLine drops number history after about 30 days, so do not skip weeks. hist.py ids() finds new games. `score_only`, `share_only`, `catch_only` pull nothing; catch_only runs whichever one-off script its last step names (whatever the combos branch names). trial.py builds today's board with two engines and compares the slips without publishing (needs main's engine saved as engine_old.py). Finished box scores carry quarters and halves.
- Test scripts: past, study, hist, moves, offs, share, catch, mix, safe, mixes, allmix, ours, season, deep, tds, q1td, q1own, q1first, q1rush, check, check1q, safer, legs28, dive, twoprice, betteras, tackle, yesterday (one day's totals: python yesterday.py nfl DATE). Nothing in them reaches the app.
- `nbapast.yml` by hand (`pull` uses requests): nbapast.py saves finished NBA games in the `nbapast` branch, nbastudy.py tests them. Underdog's NBA history also drops after about 30 days.
- `scout.yml` (9:23 AM, 1:23, 5:23 PM, `research` branch): hockey, college basketball, esports. `esports.yml` and `sports.yml` by hand, own branches.
- `h2h.py` builds h2h.json.gz: run it each summer with the new last seasons, and fix the "last 5 seasons" wording if the span changes.
- slips.json sizes: 2, 3, 4, 5 Best; 9, 94, 95 long shots; 103 to 105 Price + Hot; 203 to 205 Game + Players; 302 to 305 Shuffle (`k` which one, `ov` Overs only); 403 to 405 Game story.

## Prices and chances
- Fair chance = median no-vig price across sportsbooks. Value = fair x Underdog multiplier / .5373. The feed's 1x is Underdog's 1.87x. Break-even per leg about 53.5% for 2 to 4 legs, 55 for 5.
- Books on another number count after being moved to Underdog's (moved(), MVK, `mb`): full-game player lines only, not team bets, quarters, halves, TDs or sacks. Long shots use exact numbers.
- One-way "2+" prices: x .92 (.875 at BetMGM). TD yes prices x .95 (TDCUT). Over .5 receiving yards in a quarter or half: 1+ catch odds times CY. First TD lists shrunk to 95% (fair1()).
- BOOKS: never add a copy, it fakes the 3-book rule (Elabet, SevenBet = Bet99; LowVig = BetOnline; Bally, Unibet = BetRivers; Courtside = mostly DraftKings). No weighting, the average beats nearly every book. Kalshi and Polymarket held back: check on a full Sunday board, and TDCUT would cut their TDs too far.
- PropLine does not send Underdog's moneyline, spread or total prices: shown as .514 / fair (GPAY), scored as .49 (GCUT). Checked Dec 27, 2026: five team picks from five games paid 26.9x, GPAY said 26.4x, so the estimate is right and team-only slips from different games are not cut. Use real ones if they show up. Its easier and harder numbers are not in the feed either. No NBA quarter or half lines from Underdog as of Dec 2026, so those cannot be added.
- With no book on a line (n = 0) the chance comes from Underdog's own prices: "No sportsbook price", sorted last, out of slips, Small early lines and Record's tables.

## The two apps (live Dec 28, 2026, his yes)
- A switch at the top, Underdog or PrizePicks, on every tab but Live now. Every phone starts on Underdog and remembers its own choice (S.ap; AP is the one showing). The son is banned there, so never move his phone to it or suggest it for him.
- run.py runs engine.py twice on the same prices: once as always, once with APP=pp into work/pp. The second board goes in board.json as `pp`, its slips, record and lines log in the history branch as pp/log. If it fails the Underdog board still goes up and the switch hides.
- Page: APPS holds payouts and break-evens (same as PP in engine.py), book() loads one app's rows, swapbook() keeps changed slips, Your picks and wins apart (S.kept, S.bk). Live now always loads Underdog.
- PrizePicks: standard picks only (standard() in engine.py), all at one price. Power 3, 6, 10, 20x for 2 to 5; Flex 3/1, 6/1.5, 10/2/.4 (PrizePicks' own help page, Dec 28, 2026). Picks that share a team or game can pay less, its page says so. Never copy a payout off a slip with a shared game into the table. Needs 55.0 a leg on 3, 56.2 on 4, 54.9 on 5, 5 Flex 54.3. No 2 legs there.
- Not in the feed: game lines, football quarters and halves, what demons and goblins pay, live lines (not checked during a game yet). Demons only show in the long shots, with a fair price in place of a payout. No sportsbook on a number = 50%, marked as a guess.
- PrizePicks payout cuts, read off his phone Dec 28, 2026: the SAME PLAYER twice is what cuts (Bey PRA + Bey points on a 5 pick: Power 12x of 20x, Flex 5/1.75/.4; a 6 pick with him twice 22.5x of 37.5x, Flex 13/1.75/.4). With Bey on once, the 5 pick paid the full 20x even with players from one Pelicans at Raptors game on it. 3 pick with two Pelicans: Power full 6x, Flex .75x on a miss, not 1x. Its page says teammates and same-game players can pay less, so keep "up to" with a pass-under number. Football same-game not seen yet.
- Alerts: injuries cover both apps. A player only in a PrizePicks slip buzzes only the owner's phone, phone 1 (set in news.yml, PP_PHONES; the repo variable cannot be set from here). Line buzzes are Underdog only.

## Slip rules now
**Best 2, 3, 4, 5** (keep all sizes)
- 2 legs (live Dec 28, 2026, his yes): szs() in both files. Football only, two or more games left that day, always from two different games, never loosened. Sizes 2 and 302 in slips.json, own Record rows.
- 3+ books, players from two teams, one pick per player, one per game when there are enough games (loosen only when short), one team bet per game, two of a bet type at most. No questionable players, no TDs, no overs in weather that hurts them (weather(), badwx(), `wx`; tiny lines excepted).
- Never a passer with his own team's catcher, either side (tied()). QB pass + rush yards counts as a passer.
- Matchup nudge .037 x ease. Football: no credit for a soft matchup (nosoft()), tough still counts. NBA: both ways, plus a small recent form nudge (NBA only).
- `ru`, rushing overs (yards, attempts, longest) against a top 8 run defense: lose .07 (RUNW), out of long shots and Price + Hot; their unders gain .07 and may enter slips. Lines, Trends and Games never show that over (Injuries does).
- `cu`, receiving yards for a player over in 3 or fewer of his last 10 (5+ games): the over loses .07 (COLDW), out of long shots. 1 = over in 1+ of his last 3, the under gains .07 and may enter slips. 2 = in none, no under and no Study pick tag.
- `tp`, trap(): rush attempts overs when his share projects 25%+ over the line and catches overs when 25%+ under it stay out of every prebuilt slip.
- `tp` 2, fewrun() (live Dec 28, 2026, the owner's yes): rush YARDS overs on a player under 3 carries a game in his last 4 stay out of every prebuilt slip too. Mostly quarterbacks.
- `tx`, TAX, TAXE, tax() (same day, his yes): football overs run under the books' chance, by bet type. Only the Overs only box ranks by it: scv() in engine.py, pscore() on the page. The chance shown stays the books'. Early lines use TAXE, else the lower of their full-game number and -.0165; early lines were NOT in the slip test. Team bets carry the all-overs number, or a long moneyline floats into the overs slips. Update TAX when overtax.py is rerun.
- `sy`, nosy()/pools() (live Dec 28, 2026, his yes): full-game yards overs with a line under 20 stay out of Best and Shuffle unless a slip would come up short. Not the 5 leg Overs only box, not Price + Hot, Game + Players or the Hail Mary.
- high(), HICAP: football full-game player overs over 1.95x stay out of Best, Shuffle, One to add, Price + Hot and Game + Players unless a slip would come up short. Not other early lines, team bets, unders or NBA.
- longc(), LONGC, `lc`: football overs (early lines too) that Underdog's own price gives less than 42.5% stay out of the same slips the same way, and out of the Hail Mary altogether (built Dec 27, 2026, the owner's yes). Touchdowns and `uc` are exempt. They still show in Lines, Games and Small early lines.
- noc(): football 1Q catch overs that are not `uc` stay out of the same slips the same way (built Dec 27, 2026, the owner's yes). They can still be in Small early lines, Lines, Games and the Hail Mary.
- Quarter and half player lines and team bets live in the Games tab, may enter Best under the same rules, and have their own Record tables.

- Better as a 4: four(), box #b4 under a 5 leg slip (live Dec 27, 2026, the owner's yes). Names the leg with the lowest chance, both chances and payouts, a button to take it off; shows when the 4 is worth 3%+ more. On a 4, One to add says a 4 is usually the better deal. Never suggests going from 4 to 3.

**Hail Mary (NFL), Buzzer Beater (NBA)**: swing(), pickswing(), one overall and one per game. The owner wants one whenever there are games, believable, not lottery tickets. HIS ROLES (Dec 28, 2026): 3, 4 and 5 legs are the everyday slips, 6 to 10x is plenty; the Hail Mary and Buzzer Beater are the long shots that need a perfect game.
- Overs at 40 to 50%, TDs 35 to 55%, 3+ books, ranked by matchup, then reasons, then price. At least one reason about the player. One-reason legs say they are thinner. Opens on the biggest size where every leg has two reasons and no tough matchup, else 3.
- Reasons: hit in half his last 10, top 8 soft matchup (NBA only), 10%+ more playing time, a regular out, game script, weather. TDs: scored in 4 of 10, 5+ chances inside the 10 in 5 games, team expected 26+, favored RB.
- No full-game leg worth under .9 when Underdog has a price (TDs excepted). No passing TD, INT, sack, tackle or first TD lines, no one with a gap in his games, no NBA starters with a spread of 12+.
- Saves two spots (one on 3 legs) for TDs paying 2 to 2.6x by a player who scored in 4+ of 10. Early lines: two at most, Underdog price required, two reasons when under 3 books; a saved spot on 5 legs, on 4 only when no TD fits. Swap and Shuffle keep the TD spots; neither is graded.

**Game story** (football, Underdog only, live Dec 28, 2026, his yes): #sy in More slips, own game menu (#syg), sizes 3, 4, 5.
- STORY in engine.py picks and grades, story()/storypick() on the page only show it. Change STP (how often it hits: .17, .10, .06), STC (.67, what was left after the cut on the slip he placed) and STU (play it only at 6, 10, 17x or better) together.
- Every game with a favorite of 3 to 7 (`fv` on the game: favorite, by, total). Legs: the favorite's back with the highest carries line, his kicker's points, the other quarterback's attempts, all overs. No matchup, form or price rules on purpose. 4 legs = back + other quarterback from two games the same day, 5 = the 3 + that pair. 4 and 5 say "Still testing", payout never seen. Careful note over 47 points.
- slips.json sizes 403 (one per game, `g`), 404, 405, `cut` in the payout. Own Record table, kept out of Best, Shuffle and Flex tables. In injury alerts as "Game story".

**Others**
- Price + Hot: overs worth .93+ cleared in 60%+ of his last 10 (8+ games), no TDs or team bets. One-game version fills up to 5 with looser picks marked "Fills the slip"; the graded one stays strict. Says "for fun" in football.
- Game + Players: one spread or total, from a game the players are not in when possible, plus the best priced players. Payout is an estimate, always shows a pass-under number, and since Dec 27, 2026 says Underdog can pay less with a team pick. Nobody has checked whether Underdog pays a mixed slip in full.
- Shuffle: up to 6 more from the top 24 players at .88+, .03 off per reuse. Main slip graded, tapped or not, only in its own tables; folded slips' Shuffle not graded.
- Refill at kickoff (live Dec 27, 2026, the owner's yes): Price + Hot, Game + Players and the Hail Mary come ready-made on the board, so a kickoff used to hide all three until the next one. Now the page refills them from games not started: hotfill(), mixfill(), swfill() (copies of hotslip(), the MIX pick and pickswing(), change both together). Only with All games showing, never graded.
- One-game slips skip the spread-across-games rule, use both teams, no QB pass yards with his own RB's rush yards. Several games checked: slips use just those.
- Small early lines (`sm`, new list live Dec 28, 2026, his yes; for single legs in slips they build, never a whole slip): football 1Q only, Underdog price, a book on the number, 45%+, worth .9+. Two groups: `uc` (1Q over .5 catches, usually has one, 1.7x+), no limit, then "About even, your call" up to 3. Out: all 1H lines, other 1Q catches, quarterbacks' 1Q runs, over .5 1Q rush yards. `sm` is 2 on the new list, 1 on the old one; Record shows both.
- Underdog looks low (`lo`, low()): early lines 30%+ under every book; full game 10%+ under 3+ books in the last 3 hours, or when the books went up and Underdog did not.
- Good prices before kickoff (live Dec 28, 2026, his yes): `gdp` on a row (goodp() in engine.py: full-game unders, not under 1 catch, plus pass yards overs, 3+ books, worth .97+, under 1.95x). good() in news.py buzzes once per group of games 20 to 90 minutes before kickoff, on a board from inside 95 minutes; tap opens box #gd (goods()), shown only in the last 90 minutes. Underdog only, never used for slips. Replayed (buzz.py, 74 games): 33 buzzes in 18 days, 3 on a Sunday, about 8 picks each, 57.3 hit (253), needed about 54, back 1.06 [1.00 to 1.12], both halves; 92% still there 15 minutes later. Record row "Good price before kickoff": drop the alert if it is under 53% at 150+.
- Sacks: Lines tab and by hand only, half sacks counted, with a note that overs run bad. First TD: for looking only.
- For looking only, never touch picks: H2H, yellow movable line, `sh` share line, Good and Tough notes, game script, injury bump, Study pick tags (why(), WHY: update its typed-in numbers when a test is rerun; football only until the NBA has study rules).

## Payouts
- Flex pays 3.25/1.09, 6/1.4, 10/2.5 for 3, 4, 5 legs; on a miss, legs over 1x add nothing. 4 legs lean Standard, 5 lean Flex; safe low-paying legs go on Standard. A boost adds its % of the profit.
- Underdog cuts slips with legs from one game and the feed does not show it, so go by the slip total. Different games and NFL + NBA mixes paid in full, including TDs and a 1H line (31.4x). QB + his catcher + a third leg cut 30%. NBA same-game pairs cut 10% or more every time. NFL same-game slips ran from full to 30% off. The cut belongs to the pair; other legs do not change it. Same-game payouts say "up to" with a pass-under number (.9 of full).
- 6 to 8 legs (Underdog's help page, Dec 2026): Standard 35x, 65x, 120x; Flex 25/2.6/.25, 40/2.75/.5, 80/3/1. Break-even per leg: 2 to 4 Standard 53.5 to 53.7, 6 Flex 53.8, 5 Flex 54.7, everything else 55 or more. One site says 4 Flex pays 1.2x on a miss since Nov 25, help page still 1.4x: check on his phone, FLEX uses 1.4.
- How many legs, our picks replayed (legs28.py, season): back per $1 at 3 legs 1.23, 4 1.14, 5 .94, 6 Flex 1.01, 7 and 8 all over the place. More legs is not better. Other tools do what we do (sportsbook price without the cut against break-even) and size bets at 1 to 2% of the bankroll.
- TEAM + PLAYERS (Underdog's help pages, Dec 2026): a Combo needs 1+ team pick and 2+ fantasy players from two teams, 90% of the bet buys the team pick, 10% goes to the players. But ONE player pick is a Prediction (rush, pass and receiving yards, catches, pass TDs), and a prediction parlay can hold a team pick + one player pick, all must hit (sportshandle.com says so, Underdog's page does not spell it out). CONFIRMED on his phone Dec 28, 2026, 9:18 PM (not placed): Bengals to win + J. Hill over 39.5 rush yards, SAME game, went through as a Parlay, $25 pays $58.95, 2.36x, "Predictions powered by UDX", and there's a Singles tab, so one pick works too. Books: Bengals 77.8%, the over about 48% (same number as Kalshi and Polymarket, fantasy line is 37.5), so 37% if unrelated, needs 42.4, back .88 at best (Bengals ahead means fewer Ravens runs). Implied player price about 1.9x. Still needed: the Singles prices, asked.

## Test results (final, short). "said" = books' chance, "needed" = break-even, "back" = money back per $1
The full write-up of every line here, word for word, is in NOTES.md under "MOVED FROM CLAUDE.md, Dec 28, 2026": search it by script name or topic before retesting anything. Keep this section under 14,000 characters.

**What to tell him to expect (rulecheck.py, 2025 and 2024, seasons our rules were not found on).** 2026 replays run too rosy, never quote them as what to expect.
- Best slip of the day, 2025 / 2024: Overs + unders 2 legs won 26 / 24%, back .95 / .86; 3 legs 15.6 / 8.8%, 1.03 / .61; 4 legs 7.6 / 2.9%, .88 / .37; 5 legs 3.1 / 2.5%, .59 / .48. Overs only 2 legs .81 / .86; 3 legs .84 / .77; 4 .80 / .59; 5 .85 / .42. No proven profit; small sizes lose least.
- HOLDS: price (worth .95+ beats under .91), unders beat overs (about .98 against .90), hardly runs it rush yards overs lose (.80 / .77), star catches 5.5+ overs lose (.79 / .93), pass yards overs worth .95+ are the best overs, about even.
- SHRINKS: rushing under against a top 8 run defense 1.01 / .98, no better than other rushing unders. Cold receiving under 1.09 / .98.
- DOES NOT HOLD: the 1.95x cutoff, yards lines under 20, share traps. Still live in the app until he says otherwise.
- Overs land 1.5 to 2.5 points under the books' chance every season (rushing 3, pass yards none).

**Football, what is known**
- Nothing or already in the price: soft matchup, recent form, hot streaks, H2H, home, rest, bye, dome, division, day or kickoff time, playing more lately, a teammate out, backup QB, split backfields, one huge game, play calling, coaches, player style, blowout and luck measures, red zone share, moving lines, one book off from the rest, sharp books alone. Learned scores never beat the books. Ball first at the coin toss is OUT, do not offer it.
- Weather: 15+ mph wind, rain, snow hurt passing and kicking. Calm is never a reason.
- Tough defense hurts overs (49.3 said, 44.5 hit); rushing overs against a top 8 run defense worst (yards 48.9, 34.5).
- Kinds of overs worth .95+: pass yards best, kicking points good but few, carries, rush yards and throws poor.
- TDs about break-even at best at 2 to 2.6x for a player who scored in 4+ of 10; 1Q, 1H and first TDs lose. Touchdown + a catching over from another game .69.
- Early lines: 1H overs lose, `uc` (1Q over .5 catches, usually has one, 1.7x+) 63.4, needed 48.3 (131), but ten years of plays say expect low 50s.
- Underdog far under the books: BUILT as `lo`. Most are gone in 5 minutes.
- Unders worth .98 to 1.0 back 1.05 (7,284, all three seasons), overs at the same prices .86 to .94.
- 5 legs lose the most in every fresh season. Price mixes, safer legs, must-have kinds, waiting for a loaded moment: no gain.
- Boosts are the best math found: 20% on 3 legs takes back per $1 from about .97 to 1.13. A helper was turned down.
- When to bet: 1 hour before kickoff was best (1.14, 284, one month); a good price seen early should still be taken.
- NEAR MISSES ARE LUCK: 4 legs missed by one 31.1% of the time, luck 31.2.

- EVERY KIND OF PICK, FACTORS (factors.py, factorsnba.py, Dec 28, 2026, 3 seasons): main slip legs worth .95+: unders beat the books by 2.0 points, 1.01 (27,873), overs miss by 2.5, .92 (28,061); number of books changes nothing. Unders with a tough defense 1.03, overs into one .88, overs hit in 7+ of 10 .89. Hail Mary overs .88: tough defense .85, worth under .9 .80, 40 to 45% .83, catches .85, rushing .85, hit in 7+ of 10 .85, reasons no help; best pass yards .98 (268). TDs .91, soft defense .86. Buzzer Beater overs 46.6 said, 45.4 hit: starters with a 12+ spread miss by 5.2, minutes up by 2.5.
- MORE BOOKS (bookadd.py, bookboard.py, his ask 9:06 PM): PropLine sends about 30 graded books. ADD Fliff (.5 points off ours, on 5 kinds more games) and Kalshi (graded best in football, few lines; keep it out of TDs). HOLD Heritage (89% the same as DraftKings in football), Bet99 (2.5 to 3 points off, often far off; Sportzino, Elabet, SevenBet are the same book), Polymarket US (leans 3.4 points in the NBA). All five: NFL numbers with 3+ books 108 to 153, NBA 480 to 534, 5+ 234 to 471, chances move .17. Accuracy no better in the NBA (-.4 [-2.3 to 1.2]). NOT LIVE.

**Same-game slips**
- GAME STORY (live): favorite of 3 to 7, back's carries + his kicker's points + the other QB's throws, all overs. 19.0% on stand-in lines (1,759 games, 2006-26, luck 13.8), call it 17 on real lines. Favorites under 3 or 10+: no. Last 30 days 9 of 46. Easier numbers and extra legs made it worse.
- ITS PAYOUT, Giants at Lions, Dec 28, 2026, Standard, same three legs: 6.41x quoted midday, but the slip he PLACED at 3:04 PM paid 4.12x before a 25% boost (4.9x after), about a third cut. 17% needs 5.9x, so at 4.12x it loses (.70). NEXT: see it in Ravens at Bengals (Dec 31) and Sunday Jan 3. If it stays near 4x, offer to take the box off.
- Cuts seen: back + own passer 18%, three from one story 33 to 36%, four 40%, five 42.5%, QB + own catcher about 30%. Two picks from one game go to Underdog's prediction market. Two picks from two games (NBA) paid in full.
- DEAD: back over + other backs under + own passer under ("B", 7.2x): 12.7% on 1,000 older games, needed 13.9. Never suggest it. Also dead: two catchers of one team, both backs of one team, top receivers of both teams over.
- LEADS on Game story: 7+ of the twelve reasons 26.7% (191), favorite with 3+ more days of rest 26.6% (248). Count and grade them on week 17.

**Easier and harder numbers (alt lines)**
- They change how often a slip wins, not what it is worth. Keep overs on the regular number. Easier UNDERS kept their worth this season (1.12, 1.13) but only about fair before 2019.
- Underdog's easier prices are not in the feed. Good guess: .93 / the books' fair chance at that number, within .05 on yards and catches; kicks and throws cost about 6% more. Yards come in steps ending in 9.5. The easier number box was TURNED DOWN; he can send a screen and get the needed price in chat.
- EASIER LOCKS (locksalt.py): easier unders win more (69 said, 74 hit) but give back 1.00 to 1.02 at Underdog's prices. Idea dropped.

**Tested, waiting on him. Do not build without his yes**
- PICKY LIST + USAGE AND SITUATIONS (main35.py, main35b.py, Dec 28, 2026, 10 PM, at what an Underdog slip really pays, 65 days, 2024 to 2026): full-game unders but interceptions and .5 catches, plus pass yards overs, best price first, under 1.95x. 3 / 4 / 5 legs won 19 / 12 / 8.5%, back 1.20 / 1.39 / 1.59, against 14.6 / 7.1 / 4.0%, .90 / .80 / .75 as now; Underdog's month 1 of 9 days or fewer, too few. So it HOLDS at slip prices. REASONS that held in all three seasons (gap to the books, back): team behind by 3 to 6.5: run unders +6.7 1.11 (810), pass OVERS +7.5 1.11 (453), pass unders -6.2 .85; pass overs with a total of 41 or less +8.6 1.13 (281); snaps down 8+ points: unders +6.8 1.10 (707), overs .88; his work says 15%+ under a running line: under +8.4 1.14 (364), over .80. AVOID overs: run when favored by 7+ .83, catch when behind by 7+ .86 or team under 19 .88. Two or more reasons: unders 62.9 hit 1.18 (403), overs 65.2, 1.24 (243). Added to the picky list (.04 each): 23 / 14 / 8.4%, 1.44 / 1.58 / 1.55, but those reasons were picked after seeing all seasons; a list found on 2025 alone added nothing on 2024 and 2026 (3 legs 1.36 against 1.31, 4 legs 1.21 against 1.38). OVERS ONLY + reasons 18 / 9 / 5%, 1.15 / 1.05 / .92 against .87 / .77 / .76. More work lately, a teammate out, home, rest: nothing. Expect about 1.0 to 1.2 on 3 legs. OFFERED: picky list + those reasons, overs only with the reasons and the avoids. Branch `picky-test` has the old picky list, NOT LIVE.
- LOCKS, the history (full line moved to NOTES.md, search "LOCKS, OLD LINE"): the first rule (unders at 56%+ worth .93+, 49.4%, 2.85x, 1.36) used sportsbook prices; at what an Underdog slip really pays it is nearly always empty, so it is DEAD. Always test on slip prices (chance x payout about .895 on likely players, .961 on team bets) and on what the app's board had. The picky list's Underdog month has the same price problem. The double up version: likeliest two unders paying 1.8 to 2.2x, 58.7%, 1.86x, 1.09 [.91 to 1.27], 63 days, but 1.9x+ gives .84, so expect 45 to 50%, needs 54. Rushing only, 60%+, a third pick: nothing steady. See work list 3.
- Picks tab order, sample sent Dec 28, 2026, 2:35 PM: Game story, Game + Players, Price + Hot last, then the long shot. Never answered.
- HAIL MARY on 2024, 2025, 2026 (exam.py): 3 legs 8.2, 7.4, 10.1% won at 8.7x, back .72 [.51 to .99]; 4 legs 3.8%, .66; 5 legs 2.3%, .67. The old 1.16 was 2026 only. Its reasons do not help (legs with one .91, .83, .90, without .96, .88, .88), the saved touchdown spots do not either (.72 against .76), no overs version tried beat .96. So it is for fun: smallest size first, honest odds. Buzzer Beater never replayed; he wants the NBA left until football is done.
- Price + Hot is the weakest everyday box (.86, .79).
- NBA clean up, see the NBA lines below.
- He said Dec 28, 2026 to keep researching before building; do not ask again until he brings it up.

**Leads to finish (all could be luck)**
- Rushing unders with 3+ reasons for 1.14 (611). Unders on big play receivers 1.12 (236) and part time backs 1.08 (645). QB rush yards unders 60.4, needed 53.7 (194). Tackle overs: too few saved. PrizePicks plain picks the books put at .55+: 60.4 (192), needs 54 to 56.
- The quiet recipe: log/quiet.json, graded, never shown. python quietlog.py in a workflow. Report weekly, judge at 100+ slips a size.
- Same 4 players as two 2 leg slips win far more often than one 4. Not checked: whether Underdog trims overlapping slips.

**Saved data, do not delete**
- Branches `past`, `nbapast`, `lastyear` (524 games of 2024 to 2026 he paid $19 for; never pass those lines on or show them in bulk), `apps` (python shop.py pull adds games, one request each, stops at 1,800 left).
- Mitch Carl (DFSnDONUTS, MySpariEdge): self-reported 57.9% on single bets at 25+ sportsbooks. His gap to us is single bets and price shopping, not picking.

**NBA, full season to Dec 27, 2026 (478 games, nbastudy.py; Underdog's own prices for the last 30 days, 196 games, 21,057 bets). Replaces the 22-game look, about 500 looks in all**
- All overs 49.7 said, 49.1 hit (28,569). On Underdog overs are worth .92 (hit 47.5, needed 51.9), unders .97 (52.1, 53.8).
- Matchup in general: nothing. Soft 49.7, 49.8; tough 49.7, 49.0. The threes finding did not hold (soft 48.6, 48.3). Rebounds are the exception: overs against the 8 toughest 49.2, 44.5 (1,123, both halves), Underdog 42.9, needed 51.3 (736).
- Recent form: nothing. 6+ of 10 51.4, 50.8; 3 or fewer 47.7, 47.1. On Underdog hot 50.6, needed 54.9.
- Starters with a spread of 12+: overs 49.7, 44.6 (1,541, both halves), Underdog 44.2, needed 52.3 (997). Their rebounds 41.9, Underdog 34.4, needed 50.8 (122).
- Rebounds overs, 30+ minutes, second night in a row: 49.7, 41.3 (230), Underdog 38.7, needed 51.9 (155). Small.
- Playing more lately is NOT a reason: minutes up 10%+ 49.7, 47.8, Underdog 45.0, needed 51.8 (3,695). Shots up 20%+ 48.0, points only 46.2.
- Assists with a regular out 49.6, 52.5 (1,563, both halves), but Underdog has it priced: 50.5, needed 51.2.
- The matchup and form nudges on the best 5% of picks: 51.9 with both, 50.0 without, inside the noise. The 1.95x cutoff wins more often (3 legs 19.9 against 16.1%, Underdog 11.8 and 8.1) but pays less, no better for money.
- Underdog out of step: overs under every book 54.3, needed 56.4 (1,250): no NBA low line alert. Lead only: Underdog 5%+ over every book in the last hour, the under 62.4, needed 56.2 (348).
- OFFERED, not built, needs his yes: keep NBA overs out of every prebuilt slip for starters with a spread of 12+ and for rebounds against the 8 toughest; drop more playing time as a Buzzer Beater reason; drop the form nudge. Taking those overs out did not improve rebuilt slips (161 slips, too few to tell).

**Live and halftime** (live lines are untested and not graded, so never call them good bets or an edge)
- Down 7 to 13 threw more than usual after the half 66% of the time, down 14+ 72; ahead 7 to 13 ran more 64, ahead 14+ 70. Down but run heavy before the half only 57. So say "about 2 times in 3" and that it can flip.
- 4th quarter: trailing teams throw 26 to 44% more, leading teams run 22 to 40% more. Run heavy first halves are followed by 8 to 20% fewer throws. First half points do not carry over: about 23 come after halftime either way.
- A live bargain is usually one side running behind, so a price counts only if it also beat fair in the pull before.
- Dec 26, 2026, one night: prices were honest (Commanders at Vikings overs 47 of 90, said 45.1), the halftime lean ran backwards, 1 of 39 shuffles won. Proves nothing either way.
- To test: 1H catch overs hit 10 of 32 (books said 14.5) in two games Dec 26. Try all saved games, then games the script calls run heavy.

**Other sports** (show nothing until 500+ graded lines say it is worth it)
- Hockey: scratched from the app, scout still runs. 652 overs 46.5 said, 44.3 hit; matchup and form ran backwards. Overs priced badly, so it would need unders.
- College basketball: next in line. Overs 44, needed 52; unders 59, needed 55 (few posted). Closing prices are the follow-up.
- Esports (the son plays CS2, LoL, Valorant, Dota): no book prices maps 1+2. Against Courtside's per-map lines: 1+ kills over Underdog, overs 60.5, needed 53.6 (169); 2+ under, unders 60.4, 53.3 (135). Leads only, real kills needed first. One Valorant slip was cut to 3.99x of 6.5x.
- Soccer overs 23, needed 33. College football bowl overs worth .92, few reach 3 books. The owner dropped the search across other sports. Baseball in spring and college football in August are only ideas.

## Record: what to judge, and when
- Game story 3 legs at 50+ slips: expect about 17% all hit. What it needs is 1 / the payout (about 24% at 4.12x), so the payout decides first. Drop it if it is under 14% at 100+. Drop 4 or 5 legs if Underdog's payout is under the pass number.
- 2 legs at 50+ slips: needs about 29% all hit (Overs only 30%). Drop the size if it is under 26% at 100+.
- Best 5 easiest and toughest matchups, Fits the game script, Price + Hot (compare with Best at 500+), Best price, Hot but pricey, Flex or Standard (50+ slips a size), Did we beat the line (100+ picks; beat(), log/clv.json; "Every line" is the yardstick; under legs and Game + Players are not in it), Shuffles (150+ legs a row), Small early lines as a whole.
- Drop the rule if, at 150+: Yards overs, line under 20 hits 52%+; Skipped, hardly runs it, rush yards over hits 50%+; Rushing under, tough defense is under 54%; Receiving yards under, cold, or Cold but over in his last 3, under 54%; Skipped for his share overs hit 50%+; Overs past 1.95x beat the books' number; 1Q catches, left out of slips, hit more than about 46%.
- Judge at 150+: Underdog looks low; Looks low, last 3 hours; Early line far under a sportsbook; 1Q over .5 catches 1.7x+; 1H receiving yards under, tough; TD 2 to 2.6x (needs about 44%). Sack lines before any sack goes in the Hail Mary.
- The injury bump is tracked, not used. Record counts every pair, tracks Standard with no boost, and grades the app's own choices only.

## The page
- Tabs: Picks, Lines, Games, Trends, Injuries, Record, plus Live now (yellow and "Halftime" at a half). Started games show only in Live now.
- Game menu (gset(), gname(), games_()): any number of games, every tab but Record. Lines opens on the first day with games; picking a bet type sorts by Most likely.
- Picks: slip on top as a ticket, bet box and Flex under it, folds for the other slips (foldh()), jump buttons, the Overs + unders / Overs only switch (#ou), Shuffle. The reset button (#rs) sits under the Shuffle line and only shows when there is something to undo: "Undo my changes" or "Back to first slip". A leg opens the player card (card(), chart(), facts() follow the side picked).
- Your picks bar (mine(), mybar(), mysheet(), S.card): the son's own picks, up to 5, both sports. Share is an icon that opens the phone's menu with the picture, no Send text.
- Live now holds one game or several (live Dec 28, 2026, the owner's yes): S.lg is a list of games or 'half' (every game at halftime), chosen in a checklist (lgames_(), #lgk). Each live line knows its game (gid) and box score (H), use LG(d), never one global game. livebest() takes one per game first, so Underdog has less to cut. The list shows 30 at a time (lmax). Any live player opens whyl(): after halftime and whole game, last 10. Several write-ups fold by game (lsums()).
- Live now slip (livebest()): 3+ books at 40%+, then fewer books, then 25 to 40%, then just popped up, each marked. Summary bubble (hsum()): a few sentences, numbers folded. Leg cards: whyl(), lwhy(). `lv` and `lg` in the board carry each player's and game's pregame facts.
- "Updated" is `at` in board.json. Refresh and pull down only check for a newer board, they never start one or use a request. Messages show in place of the Updated line.
- Under every bar of a player graph is the team he faced, on H2H too (since Dec 27, 2026; his old team there confused the owner). Games with an old team are said in a line under the H2H graph (oldtm()).
- History is this season only and counts games he played. "Careful" notes flag missed games and new teams and do not remove a pick.
- Turned down, do not offer again: a boost helper, a personal slip log, typing in Underdog's payout, a live slip tracker, a price on each line, cents, circles for teams, a flame for hot players, a note for one player on two slips, a floating message bubble, "hit all / miss one" chances under Flex, fantasy points unless they can be accurate.

## Ideas not built
Good price only button, Betr and PrizePicks payouts, own projections (last, only if tested), injuries on the other defense, pass rush against the line. Test before any of it touches picks.

## Work list (his ask, Dec 28, 2026, 6:16 PM: break it up, stay on one thing). Work ONE number at a time, finish or park it before the next, and say which one you are on
1. Alert before kickoff: DONE, live. Judge in Record.
2. NOW: main slips, 3 to 5 legs (picky list, `picky-test`), then the Hail Mary. First retest at what a slip really pays, with team picks and favored backs' TDs let in, not only unders.
3. LOCKS (his name, Dec 28, 2026), PAUSED 9:40 PM, he asked to go to the 3 to 5 legs and the Hail Mary first; next step is the two choices OFFERED below plus the Singles prices: Underdog's version of a pro's single bet, no set x. NEW RULE in the test copy, branch `locks-test`, NOT LIVE, the likeliest two full-game unders of any kind, 3+ books, two games, paying 1.8 to 2.2x. lockp() marks rows (`lk`), lock2() picks the pair in engine.py, locks()/lockbox() on the page (#lk, top of Picks, both switches, hidden on NBA, PrizePicks and one checked game), graded as size 502, own Record table, injury alerts say Locks. FILTER REVIEW (his ask 8:59 PM; locksfactor.py): one by one the likely unders (3,070) said 59.6, hit 63.7, back .96, and NO factor moves that much: under in 7+ of 10 .95 (its pairs 67%, 1.26 look like luck), tough defense .98, soft .94, 5+ books .96, 3 or 4 .94, 60%+ .94, catches .94, rushing about 1.0, interceptions .93. Pairs with 5+ books 61.7%, 1.16 (60 days), no .5 lines 60.3%, 1.12. Pass TDs, kicks and tackles were NEVER in the test, so they should come out. The four changes together (5+ books, no .5 lines, no interceptions, tested kinds): 61.7%, 1.88x, 1.16 [.94 to 1.36], 60 days, Underdog's month 4 of 8, app's board 3 of 3. HIS WORDS 9:07 PM: it needn't be a certain pair or just unders, we stay trapped in a box. TEAM BETS (lockteam.py, closing lines since 2010, paid .961 / fair chance): TWO FAVORITES TO WIN from two games paying 1.8 to 2.2x, likeliest first: 363 days, 52.9% won, 1.87x, .98 [.89 to 1.06] (.95, .96, .94, 1.14 by era), aiming for exactly 2x .87, three favorites .96; spreads .94 to .98, totals .95 to .97. Dec 27 it won (1.84x), December 3 of 4. Players: any-side pairs .83, overs .61. PLAN OFFERED: Locks shows the best team pair AND the best player pair, two choices; HE WANTS one team to win + his favorite player prop (9:17 PM); I first said not allowed, it probably is as a prediction parlay, see Payouts. TRUE LOCKS STACKED TO 3X (his words 9:21 PM: "3 and higher when we can", "like a Gibbs touchdown"; tdlock.py, 2024 to 2026 at sportsbook TD prices): scorers at 50%+ .88 (704), but backs at 50%+ whose team is favored by 3+ said 59, hit 62, .99 (331), backs not favored by 3 .79, receivers .77, QBs .72. One favored back + 2 favorites, three games, 2.8 to 3.5x: 42%, 1.18 [.85 to 1.57], 43 days, but at 3.5 to 5x 17%, .61, so mostly luck. Favorites only at 3x since 2010: 3 picks 32.0%, 2.83x, .91 (306), 4 picks .90, 2 picks .90. So 3x hits about 1 in 3. TD-only stacks lose (.23 to .47). OFFERED: Locks as one favored back to score + 2 favorites at about 3x, next to the 2x single or pair. NOT CODED YET. The 2 leg size is gone there, old ones stay in Record. Chance shown = books' + 3 points a leg. To go live: merge the branch, start refresh.yml, restart news.yml. Judge at 50+: needs about 54%.
4. Small early lines: DONE, live Dec 28, 2026. Judge the new list in Record at 150+.
5. Game story: live. The twelve reasons are in the test copy. Needs payouts from Ravens at Bengals (Dec 31) and Sunday Jan 3.
6. Picks tab order: sample sent Dec 28, 2:35 PM, never answered.
7. Leads to finish testing: rushing under reasons, big play receivers and part time backs unders, tackles.
Waiting on games: the quiet test, Record. Parked: NBA clean up, PrizePicks easier numbers, Underdog's head to head picks (not in the feed).

## Open
- Dec 27, 2026, none of the slips hit: the owner's A 1 of 3, B 2 of 3 (J. Herbert 213 of 221.5), Kittle slip 2 of 4, halftime 2 of 4 (Godwin, called weakest, hit); the son's 2 of 5 and 1 of 6. K. Herbert played 49% of the snaps and got no carries. That day football overs hit 43.9, said 49.9 (626, 3+ books); worth .95+ 51.2, needed 53.5 (127); unders worth .95+ 65.8, 53.7 (79). NBA overs worth .95+ 60.5, needed 54.9 (129).
