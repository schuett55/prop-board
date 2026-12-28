# Pops & Props: notes for editing

Private-use NFL and NBA pick'em board for a parent and adult son. Free data and hosting plus PropLine Hobby ($9 a month), no AI in the daily run. The owner edits from an iPhone and has no computer, so make the changes for them.

**How to talk to him** (his ask, Dec 27, 2026: one chat was too quiet, he liked the one that explained). Talk like a friend who knows the numbers. Answer first, then why, in plain words with the real numbers ("hit 40%, needed 44%"). When he sends a slip, go leg by leg: good, fine or weak, and the reason. Say what you'd do. Say what is not sure and correct your own mistakes. While working, say what you're checking and why. About a screen or two on a phone, bold for the main points, a small table when comparing. No jargon, file names or code. End with one clear next step or question when there is one.

This file is what is true now. The story behind each line (full numbers, dates, payouts, slips) is in `NOTES.md`: search it, do not read it all. Keep this file short: a new test gets one line here with its final result, the details go at the bottom of NOTES.md. When a result changes, replace the line here.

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
- `past.yml` (Tuesdays 5:44 AM, or by hand): saves finished NFL games, Underdog's number history and the books' history in the `past` branch, then tests. PropLine drops number history after about 30 days, so do not skip weeks. hist.py ids() finds new games. `score_only`, `share_only`, `catch_only` pull nothing; catch_only runs whichever one-off script its last step names (now twoprice.py). trial.py builds today's board with two engines and compares the slips without publishing (needs main's engine saved as engine_old.py). Finished box scores carry quarters and halves.
- Test scripts: past, study, hist, moves, offs, share, catch, mix, safe, mixes, allmix, ours, season, deep, tds, q1td, q1own, q1first, q1rush, check, check1q, safer, legs28, dive, twoprice, betteras, tackle, yesterday (one day's totals: python yesterday.py nfl DATE). Nothing in them reaches the app.
- `scout.yml` (9:23 AM, 1:23, 5:23 PM, `research` branch): hockey, college basketball, esports. `esports.yml` and `sports.yml` by hand, own branches.
- `h2h.py` builds h2h.json.gz: run it each summer with the new last seasons, and fix the "last 5 seasons" wording if the span changes.
- slips.json sizes: 3, 4, 5 Best; 9, 94, 95 long shots; 103 to 105 Price + Hot; 203 to 205 Game + Players; 303 to 305 Shuffle (`k` which one, `ov` Overs only).

## Prices and chances
- Fair chance = median no-vig price across sportsbooks. Value = fair x Underdog multiplier / .5373. The feed's 1x is Underdog's 1.87x. Break-even per leg about 53.5% for 2 to 4 legs, 55 for 5.
- Books on another number count after being moved to Underdog's (moved(), MVK, `mb`): full-game player lines only, not team bets, quarters, halves, TDs or sacks. Long shots use exact numbers.
- One-way "2+" prices: x .92 (.875 at BetMGM). TD yes prices x .95 (TDCUT). Over .5 receiving yards in a quarter or half: 1+ catch odds times CY. First TD lists shrunk to 95% (fair1()).
- BOOKS: never add a copy, it fakes the 3-book rule (Elabet, SevenBet = Bet99; LowVig = BetOnline; Bally, Unibet = BetRivers; Courtside = mostly DraftKings). No weighting, the average beats nearly every book. Kalshi and Polymarket held back: check on a full Sunday board, and TDCUT would cut their TDs too far.
- PropLine does not send Underdog's moneyline, spread or total prices: shown as .514 / fair (GPAY), scored as .49 (GCUT). Checked Dec 27, 2026: five team picks from five games paid 26.9x, GPAY said 26.4x, so the estimate is right and team-only slips from different games are not cut. Use real ones if they show up. Its easier and harder numbers are not in the feed either. No NBA quarter or half lines from Underdog as of Dec 2026, so those cannot be added.
- With no book on a line (n = 0) the chance comes from Underdog's own prices: "No sportsbook price", sorted last, out of slips, Small early lines and Record's tables.

## Slip rules now
**Best 3, 4, 5** (keep all three sizes)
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

**Hail Mary (NFL), Buzzer Beater (NBA)**: swing(), pickswing(), one overall and one per game. The owner wants one whenever there are games, believable, not lottery tickets.
- Overs at 40 to 50%, TDs 35 to 55%, 3+ books, ranked by matchup, then reasons, then price. At least one reason about the player. One-reason legs say they are thinner. Opens on the biggest size where every leg has two reasons and no tough matchup, else 3.
- Reasons: hit in half his last 10, top 8 soft matchup (NBA only), 10%+ more playing time, a regular out, game script, weather. TDs: scored in 4 of 10, 5+ chances inside the 10 in 5 games, team expected 26+, favored RB.
- No full-game leg worth under .9 when Underdog has a price (TDs excepted). No passing TD, INT, sack, tackle or first TD lines, no one with a gap in his games, no NBA starters with a spread of 12+.
- Saves two spots (one on 3 legs) for TDs paying 2 to 2.6x by a player who scored in 4+ of 10. Early lines: two at most, Underdog price required, two reasons when under 3 books; a saved spot on 5 legs, on 4 only when no TD fits. Swap and Shuffle keep the TD spots; neither is graded.

**Others**
- Price + Hot: overs worth .93+ cleared in 60%+ of his last 10 (8+ games), no TDs or team bets. One-game version fills up to 5 with looser picks marked "Fills the slip"; the graded one stays strict. Says "for fun" in football.
- Game + Players: one spread or total, from a game the players are not in when possible, plus the best priced players. Payout is an estimate, always shows a pass-under number, and since Dec 27, 2026 says Underdog can pay less with a team pick. Nobody has checked whether Underdog pays a mixed slip in full.
- Shuffle: up to 6 more from the top 24 players at .88+, .03 off per reuse. Main slip graded, tapped or not, only in its own tables; folded slips' Shuffle not graded.
- Refill at kickoff (live Dec 27, 2026, the owner's yes): Price + Hot, Game + Players and the Hail Mary come ready-made on the board, so a kickoff used to hide all three until the next one. Now the page refills them from games not started: hotfill(), mixfill(), swfill() (copies of hotslip(), the MIX pick and pickswing(), change both together). Only with All games showing, never graded.
- One-game slips skip the spread-across-games rule, use both teams, no QB pass yards with his own RB's rush yards. Several games checked: slips use just those.
- Small early lines (`sm`): low 1Q and 1H overs with an Underdog price, 45%+, worth .9+, any number of books. Not over .5 1Q rush yards, not 1H receiving yards against rank 25+. `uc` (1Q over .5 catches, usually has one, pays 1.7x+) goes first.
- Underdog looks low (`lo`, low()): early lines 30%+ under every book; full game 10%+ under 3+ books in the last 3 hours, or when the books went up and Underdog did not.
- Sacks: Lines tab and by hand only, half sacks counted, with a note that overs run bad. First TD: for looking only.
- For looking only, never touch picks: H2H, yellow movable line, `sh` share line, Good and Tough notes, game script, injury bump, Study pick tags (why(), WHY: update its typed-in numbers when a test is rerun; football only until the NBA has study rules).

## Payouts
- Flex pays 3.25/1.09, 6/1.4, 10/2.5 for 3, 4, 5 legs; on a miss, legs over 1x add nothing. 4 legs lean Standard, 5 lean Flex; safe low-paying legs go on Standard. A boost adds its % of the profit.
- Underdog cuts slips with legs from one game and the feed does not show it, so go by the slip total. Different games and NFL + NBA mixes paid in full, including TDs and a 1H line (31.4x). QB + his catcher + a third leg cut 30%. NBA same-game pairs cut 10% or more every time. NFL same-game slips ran from full to 30% off. The cut belongs to the pair; other legs do not change it. Same-game payouts say "up to" with a pass-under number (.9 of full).
- 6 to 8 legs (Underdog's help page, Dec 2026): Standard 35x, 65x, 120x; Flex 25/2.6/.25, 40/2.75/.5, 80/3/1. Break-even per leg: 2 to 4 Standard 53.5 to 53.7, 6 Flex 53.8, 5 Flex 54.7, everything else 55 or more. One site says 4 Flex pays 1.2x on a miss since Nov 25, help page still 1.4x: check on his phone, FLEX uses 1.4.
- How many legs, our picks replayed (legs28.py, season): back per $1 at 3 legs 1.23, 4 1.14, 5 .94, 6 Flex 1.01, 7 and 8 all over the place. More legs is not better. Other tools do what we do (sportsbook price without the cut against break-even) and size bets at 1 to 2% of the bankroll.
- A mixed slip needs a team pick plus two or more players from different teams.

## Test results (final). "said" = books' chance, or "needed" = break-even, then what hit
**Football, full season 2026 (228 games, 10,155 closing overs) unless noted**
- All overs 49.5 said, 47.6 hit. Good matchup 49.8, 49.1: no boost. Tough 49.3, 44.5.
- Rushing overs against a top 8 run defense: yards 48.9, 34.5; attempts 49.6, 36.9; longest 49.9, 39.1. Unders on Underdog's numbers 54.3, needed 53.0 (293; attempts alone 49.0). KEPT at .07. Good form or a dropped line does not change it (dropped 10%+: 50.0). Top 4 defense and 5 or fewer of 10: 66 to 67.
- Cold receiving yards under: 61.1, said 51.3 (229); Underdog 57.5, needed 54.4 (179). Over in 1+ of his last 3: 63.6 and 62.7. In none: 52.3 and 42.2. KEPT as `cu`.
- Hot 6+ of 10: 50.8, 48.9. Nothing, and the form nudge made football picks worse (58.9 against 60.1 without). Hot players at 1.4 to 1.7x: a trap in the month (56.7, needed 63.6), did not hold over the season.
- Share of the offense: mostly priced in. The two `tp` traps held on both sources: attempts overs 30.8 and 39.7, catches overs 43.4 and 32.3. A rising target share: overs 46.3.
- Overs over 2.1x: 37.0, needed 42.4 and 38.9, 44.4. The 1.95x cutoff on rebuilt slips: 3 legs all hit 17.6% against 14.5, 5 legs 5.4 against 4.1, helps Overs only most. BUILT.
- Price is what matters: worth .95+ hit 55.6, needed 54.4; .88 to .91 45.8, 55.9. Best lead: pass yards overs worth .95+ 63.8, needed 53.3 (188). 7+ other books 59.7, 54.2 (350).
- Price mixes: no mix of prices made money in both halves. Mixing changes how often a slip hits, not its worth. "Books agree near 2x" did not hold; 1.6 to 1.75x worth .95+ did (65.3, needed 59.3, 170). No Mixed slip.
- Safer picks (under 1.5x) lose less: legs 1.35 to 1.5x hit 71.6, needed 70.2; five of them hit 22.7%, back .84 per $1 Standard. Not a profit. Legs at 3x+ are bad (.58 to .78). Rerun Dec 27, 2026 (safer.py): overs at 1.3 to 1.75x need a good price, worth .95+ with 3+ books 64.3, needed 62.0 (421 season) and 61.8, 60.3 (123 Underdog); under .92 they lose (.90). All-safe slips hit more and give back less. Half safe, half as now: 4 legs all hit 12.6% against 9.0, pays 9.3x against 11.6, but weak in the second half and few days fit. Lead, NOT built. LEAD: tackle overs at 1.5 or 2.5, paying 1.3 to 1.75x: 66.4, needed 60.6 (128, both halves, one month of Underdog only).
- Hail Mary range (40 to 50%): worth under .9 back .77, .9+ .86, .96+ .93. BUILT as the .9 floor.
- TDs 2 to 2.6x, scored in 4+ of 10: 48.1, needed 44.2 (54) on Underdog, but 42.7, needed 45.1 (82) at the books. About break-even at best. 2.6x and up worse. Anytime TD overall 20.1 said, 18.4 hit. Scoring chances, team points, defense, hot or due: all in the price.
- 1Q TDs 5.9, needed 7.6; 1H TDs 10.2, needed 12.4: leave out. First TD worth 45 to 81 cents; a knack for it does not carry over. Favorites score first 59%.
- 1Q over .5 catches, usually has one, 1.7x+: 64.9, needed 48.5 (114), but ten years of play by play say expect low 50s. Under 1.7x it loses. KEPT as `uc`.
- 1Q rush yards overs: over .5 24.5, needed 35.4: out. 1.5 to 9.5 close to fair, stay. 10.5+ 42.1, needed 53.0. Lead backs no better. Nothing changed.
- 1H overs: receiving yards 49.8, 45.5; rush yards 49.8, 45.5. 1Q pass yards 50.0, 43.7. Sack overs 39.3, 32.1. 1Q catches and receiving yards fair.
- Small names in the 1Q: 2x+ 30.2, needed 32.3, no. Paying 1.9 to 2.3x 55.4, needed 48.1 (168), one month, not built.
- Ball first at the coin toss matters, but it is OUT: slips go in early and guessing it did not beat prices. Do not offer it again.
- Underdog out of step: early lines 10%+ under a book 57.7, needed 54.1 (666), 30%+ 61.2, 55.1 (206). Full game 53.7, 55.6 (218), but books went up and Underdog late 62.1, 54.9 (103), last 3 hours 64.7, 54.9 (34). BUILT as `lo`. Underdog lowering its own number is not an edge (51.0, needed 53.6). Most are gone in 5 minutes.
- One book off from the rest: 51.9 to 53.0, no edge. Moving numbers (moved()) missed by a bit less (.248 against .253): kept, small gain.
- Nothing found: a regular out at his spot (overs 47.7, 727), playing more lately, favorites, home, totals, bye, domes, yards per touch, how close the books are to each other.
- Other unders worth .95+: 51.8, needed 51.8 (5,017), even. On Underdog all overs are worth .91 to .93, unders .94 to .95.
- The approved rules together, best 10% of near-even lines each day: 52.2 before, 59.4 with the soft matchup, tough run defense and unders rules (same games they were found on, expect less).
- Leads only, could be luck: catches under at safe prices 73.6, needed 65.4 (212); 1Q rush yards under 81.1, 72.3 (95); 1H receiving yards under 73.9, 69.9 (180); favored lead backs' 1Q rush unders 66.7, 53.4. Receiving yards at 6+ of 10 against a top 8 defense: the UNDER hit only 46.0 and 37.0, which goes against the tough nudge, so watch it.
- Tackles again (tackle.py, Dec 27, 2026): too few saved with 3+ books (70 overs 55.7, needed 52.0; solo 47.8, 51.3; the 66.4 lead had only 6), so still not settled and not in slips. Only DraftKings and Novig among our books post them, so check the price without the copy books.
- Kickers, tackles, INTs, pass TDs, rush + rec, longest completion: nothing to add. Targets cannot be tested, no book posts them. Fumbles lost and defender INTs left out.
- Weather (2021-26): 15+ mph wind, rain, snow, freezing hurt passing and kicking; wind and rain hurt catching; wind does not lift rushing, snow might. Calm or indoor is never a reason. On real lines catching in wind was even (285). Rushing unders in 15+ wind 62.1 (103): watch.
- Game script overs that fit 49.5, 54.4 (147), against it 49.1, 48.3: too few, not used for picks. Quarterback run script and "underdog, so more passing" did not hold. Motivation and contracts: no data.
- Split backfields: not a reason to skip a back. H2H and player against opponent: NFL nothing, NBA slight, backwards on real lines. Division games: 1 to 2 fewer points, already in the line; no prop effect held.
- Looked good, then faded, NOT used: rushing unders for underdogs, QB rushing, first game back catching, carry share up.
- Pairs: QB pass yards with his top receiver hit together 26 to 29% more than chance, and Underdog cuts it, so "Pairs to be careful with" is a warning (FIT).
- Reasons test on stand-in lines: 0 reasons 38 to 39%, 1 42 to 43, 2 46 to 48, 3 51 to 52. Not real lines, so no edge claimed.

- ALL RULES TOGETHER, slips rebuilt from the first rules to today's (check.py, Dec 27, 2026; same games the rules came from, so expect less). Season, best slip plus shuffles, all legs hit: 3 legs 11.1 to 17.9%, 4 legs 5.8 to 9.0, 5 legs 2.7 to 5.0; legs 49.7 to 56.1, needed about 54. The 1.95x cutoff helped most. Underdog's month (16 days) agrees. Ten more ideas (4 or 5 books, .95 floor, tough nudge off or doubled, no attempts unders, unders last) did nothing steady: NOT changed. Hail Mary TD spots pay more but did not hit more.
- That covers full-game legs only. 1Q and 1H legs reach 3 books live because one-way "1+" prices count, and only 27 such lines were saved. With any books, 1Q over .5 catches worth .93+: usually has one (`uc`) 70.4, needed 49.5 (54), the rest 39.9, needed 44.4 (213, both halves). Other early overs worth .93+ 48.0, needed 49.9 (2,069).
- PAIRS THAT WIN TOGETHER (dive.py, Dec 27, 2026, 228 games, 364 pair types, closing lines; all held in both halves): a team covering with its kicker's points over +30%, its back's attempts over +28%, his rush yards over +25% (the same for the under when the team does not cover), QB pass yards with his WR's yards +31%, QB attempts over with his own back's attempts under +24%. DEAD for now: Underdog cuts at least as much. QB and his catcher about 30%; Ravens -3.5 (2.02x alone) with their kicker (1.76x) and a pick from another game (Gray, 1.74x on his page) paid 4.48x of 6.19x, 28% off (Dec 27, 2026, all three prices read off his phone). PLAYER PAGES CAN SHOW A LOWER x THAN A SLIP USES: Gray 1.74x and Jeanty 1.8x on their pages, but a players-only slip pays the feed's multipliers. Settled Dec 27, 2026: Gray, Jeanty and Granderson showed 5.39x, exactly 6.5 x .83 (page prices would be 4.85x). So worth in the app is right for players-only slips. A slip with a team pick seems to use the lower page prices. Not known yet whether a team pick with players from OTHER games is cut too. Players-only slips from different games still pay the feed's price (16.6x that morning, 31.4x the night before).
- When to bet: hits the same a day out or at kickoff (our picks 59.6 and 58.6), but Underdog's number later moves our way 28% and against us 12% from a day out. Learned score (ridge on everything we know): did not beat the books on new games (.68548 against .68486) or our rules (3 legs all hit 21.6% against 24.3). Keep our rules.
- UNDERDOG'S TWO PRICES (twoprice.py, Dec 27, 2026, 63 games, slip prices rebuilt from its own price, 77% exact against saved ones, no lean): a slip pays a flat 1.87x while Underdog's own chance is 47.75 to 52.25, about .90 worth above that, .91 from 43 to 47, .78 under 42. Taking the side it leans to at a flat 1.87x is NOT an edge: 50.0, needed 53.5 (4,354). The sportsbooks' price is what works: overs worth .95 to .97 54.3, needed 53.1 (598), under .91 lose. LEAD WITH 500+: overs Underdog itself puts under 42.5% give back .81 (1,100), under 36% .63 (1,178), early ones worth under .88 28.7, needed 40.8 (1,612), all in both halves. BUILT as `lc`. With real slip prices the month's slips are more modest: 3 legs all hit 17.0% back 1.11, 4 legs 8.0 .99, 5 legs 6.2 1.27.

- 5 AGAINST 4 (betteras.py, Dec 27, 2026, 1,091 slips): 5 legs 5.0% all hit, back .94; without the lowest chance leg 10.6%, 1.16; Overs only 4.5%, .82 to 9.2%, .98; both halves. Underdog's month (112 slips): hits more, but all slips together made less (1.65 to 1.27). A fifth leg needs about 60% at a normal price.

- COMBINATIONS (combos.py, combos2.py, Dec 28, 2026): leaving out full-game yards overs with a line under 20 (any cutoff from 10 to 30 helps) moves the normal box, season back per $1, 3 legs 1.11 to 1.14, 4 .93 to 1.01, 5 .87 to 1.00; Underdog's month 1.38 to 1.57, 1.19 to 1.44, 1.27 to 1.74. Both halves level or up but one. Overs only: 3 and 4 legs up, 5 legs season worse (.99 with the two fixes to .68). Most ranges still include no change. BUILT as `sy` for the normal box and 3 and 4 leg overs. Did not hold on both sources: only catches and attempts, only yards, no longest lines, 5+ books, one safe leg, a must-have pass yards leg.
- Overs worth .95+ by type, season: pass yards 58.3, needed 51.3; kicking points 61.8, 51.2; field goals 61.9, 54.3 (kickers under 100 bets each half); pass attempts 38.8, 51.0; rush yards 44.3, 50.8; rush attempts 45.3, 50.3. Rush yards lines under 10: overs 35.6, 52.5 (152) and 38.1, 52.3 (105).
- DEEP DIVE (overtax.py, Dec 28, 2026, 239 games): overs run 1.65 points under the books' chance (7,745 bets), by bet type -4.2 to about 0. Learned from earlier days only, taking that out by bet type helps the OVERS ONLY box: season back 3 legs .95 to 1.01, 4 .88 to .98, 5 .91 to 1.02; Underdog's month .96 to 1.21, 1.16 to 1.19, .51 to 1.45 (same days, same number of slips; most ranges still include no change). Not steady for the normal box: leave it. Heavier cuts (1.5, 2) are noisier. BUILT as `tx`.
- Backs with under 3 carries a game in his last 4: rush YARDS overs 35.6, needed 52.1 (99) and Underdog 38.6, 52.0 (70), both halves of both. Not attempts or longest. Mostly quarterbacks (combos.py), so say "players", not backs. Under 500, so a guardrail only. BUILT as `tp` 2.
- What drags Overs only: yards lines under 20 hit 46.3, needed 53.9 (359 bets, both halves). Pass yards overs still best, 68.9, 53.8 (132). A line far from his usual number means nothing.
- Our rules on games they were not found on (Dec 26 and 27, 11 games): tough run defense overs 42.6, unders 57.4; cold receiving overs 31.8, unders 66.7: held. Share trap overs hit 60.5 (25 bets): ran backwards, watch it.

**NBA (22 games only, Dec 20 to 23, 2026)**
- Good matchup 49.4 said, 55.2 hit (576); tough 48.9, 44.7 (488). Threes 47.7, 63.7 (80), forwards 59.9, guards 49.2, points 50.0. So the NBA keeps the nudge. More playing time: nothing. Hot streaks: not settled.
- PENDING: a scheduled message on Mon Dec 28, 2026, 9:10 AM Central starts the full-season NBA test. If it finds rules, add them to why() and WHY.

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
- Best 5 easiest and toughest matchups, Fits the game script, Price + Hot (compare with Best at 500+), Best price, Hot but pricey, Flex or Standard (50+ slips a size), Did we beat the line (100+ picks; beat(), log/clv.json; "Every line" is the yardstick; under legs and Game + Players are not in it), Shuffles (150+ legs a row), Small early lines as a whole.
- Drop the rule if, at 150+: Yards overs, line under 20 hits 52%+; Skipped, hardly runs it, rush yards over hits 50%+; Rushing under, tough defense is under 54%; Receiving yards under, cold, or Cold but over in his last 3, under 54%; Skipped for his share overs hit 50%+; Overs past 1.95x beat the books' number; 1Q catches, left out of slips, hit more than about 46%.
- Judge at 150+: Underdog looks low; Looks low, last 3 hours; Early line far under a sportsbook; 1Q over .5 catches 1.7x+; 1H receiving yards under, tough; TD 2 to 2.6x (needs about 44%). Sack lines before any sack goes in the Hail Mary.
- The injury bump is tracked, not used. Record counts every pair, tracks Standard with no boost, and grades the app's own choices only.

## The page
- Tabs: Picks, Lines, Games, Trends, Injuries, Record, plus Live now (yellow and "Halftime" at a half). Started games show only in Live now.
- Game menu (gset(), gname(), games_()): any number of games, every tab but Record. Lines opens on the first day with games; picking a bet type sorts by Most likely.
- Picks: slip on top as a ticket, bet box and Flex under it, folds for the other slips (foldh()), jump buttons, Overs only box (#oo), Shuffle. A leg opens the player card (card(), chart(), facts() follow the side picked).
- Your picks bar (mine(), mybar(), mysheet(), S.card): the son's own picks, up to 5, both sports. Share is an icon that opens the phone's menu with the picture, no Send text.
- Live now holds one game or several (live Dec 28, 2026, the owner's yes): S.lg is a list of games or 'half' (every game at halftime), chosen in a checklist (lgames_(), #lgk). Each live line knows its game (gid) and box score (H), use LG(d), never one global game. livebest() takes one per game first, so Underdog has less to cut. The list shows 30 at a time (lmax). Any live player opens whyl(): after halftime and whole game, last 10. Several write-ups fold by game (lsums()).
- Live now slip (livebest()): 3+ books at 40%+, then fewer books, then 25 to 40%, then just popped up, each marked. Summary bubble (hsum()): a few sentences, numbers folded. Leg cards: whyl(), lwhy(). `lv` and `lg` in the board carry each player's and game's pregame facts.
- "Updated" is `at` in board.json. Refresh and pull down only check for a newer board, they never start one or use a request. Messages show in place of the Updated line.
- Under every bar of a player graph is the team he faced, on H2H too (since Dec 27, 2026; his old team there confused the owner). Games with an old team are said in a line under the H2H graph (oldtm()).
- History is this season only and counts games he played. "Careful" notes flag missed games and new teams and do not remove a pick.
- Turned down, do not offer again: a personal slip log, typing in Underdog's payout, a live slip tracker, a price on each line, cents, circles for teams, a flame for hot players, a note for one player on two slips, a floating message bubble, "hit all / miss one" chances under Flex, fantasy points unless they can be accurate.

## Ideas not built
Good price only button, Betr and PrizePicks payouts, own projections (last, only if tested), injuries on the other defense, pass rush against the line. Test before any of it touches picks.

## Open
- Dec 27, 2026, none of the slips hit: the owner's A 1 of 3, B 2 of 3 (J. Herbert 213 of 221.5), Kittle slip 2 of 4, halftime 2 of 4 (Godwin, called weakest, hit); the son's 2 of 5 and 1 of 6. K. Herbert played 49% of the snaps and got no carries. That day football overs hit 43.9, said 49.9 (626, 3+ books); worth .95+ 51.2, needed 53.5 (127); unders worth .95+ 65.8, 53.7 (79). NBA overs worth .95+ 60.5, needed 54.9 (129).
