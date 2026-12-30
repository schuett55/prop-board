# Customize Slip: the agreed plan

Design finalized by the owner Dec 29, 2026, 1:41 PM. **2:04 PM: he approved building in the isolated copy now, one step at a time, checks after each. January 11 is the release readiness review, not the start. Nothing goes live, no automatic release, without his explicit yes.** NFL checks are not complete until the full football board on January 3. No more features: anything not on this page needs his yes first. The tappable sample is `design/customize-sample.html` (made-up players), the numbers behind it are in NOTES.md, search "Customize slip".

## Order. One step at a time, each one live and checked before the next
1. Legs from one game: APPROVED Dec 29, 2:04 PM, rules just below.
2. The NFL overs correction, stored and versioned.
3. Customize on Main slip, NFL and NBA.
4. Check it all, in the app and on graded games.
5. The others, one at a time: Price + Hot, Hail Mary and Buzzer Beater, Game + Players. Never Game Story.

(Steps 2 and 3 are his "build Customize into Main slip". The correction goes first so the change in Auto's shown chance is not mixed up with a new feature.)

## Always true
- Auto picks what it picks today. Only a correction he approved by name may change it.
- One fold-out row on Picks. No new tab. Dark mode, player cards and the page layout stay.
- Standard numbers only. No alternate numbers until the feed has both the number and what it pays.
- Customize never mixes players from one game, and uses no extra PropLine requests.
- Auto, Record, the shadow branches and `movelog` never see a customized slip or My slips.
- Injury, stale board, 3+ sportsbooks and eligibility rules are the ones Auto uses.
- No profit promises. A higher chance is never shown as better value.

## Step 1. Legs from one game, as approved
- Keep every tested link. Keep multiplying other players who share a game, and keep checking it, five legs above all.
- Kicker links are UNVERIFIED until we have real kicker lines. The app says so where one is used.
- A game bet with a player from that game: no slip chance, no advice that needs one, in every place in table D. Each leg keeps its own chance, the payout stays "up to".
- Payouts on slips that share a game are estimates, never shown as confirmed.
- The new links in table C stay in research until they hold on new games.
- Customize never searches a game bet with a player from that game, so its slider ends only come from slips we can put a chance on.

## Step 1, the older version (REPLACED, kept for the record)
Today every slip multiplies its legs' chances, one game or not. Places: main slip and Shuffle, Better as a 4, Your picks bar and sheet, Hail Mary and Buzzer Beater, Price + Hot, Game + Players, Both, the Live now slip, and every shared picture and text.
**Done when**
- If any two legs share a game, team picks included, none of those places shows a chance, "1 in", break-even against it, average back or return for the slip. It says "Not shown", and why, in one sentence.
- Each leg still shows its own chance. The payout says "up to".
- Slips with every leg from a different game show exactly the numbers they showed before.
- Game Story still shows only its tested rate, with "tested".
- Advice that needs the slip's chance (Better as a 4, Flex or Standard) stays quiet when the chance is not shown.
- The picks themselves are the same before and after, on the same board.

## Step 2. NFL overs correction, once
Today `tx` only reorders the Overs only slip (scv() and pscore()). The chance shown is the sportsbooks'.
- Each NFL over keeps **both**: `f`, the sportsbooks' chance, never changed, and `fa`, the adjusted one (`f` + `tx`). **The under is always 1 - `fa`** (fixed Dec 29, 2026: this line used to say unders have no correction, which would make the two sides add to less than 1). The NBA, game bets and touchdowns have none.
- `fa` is the one number for the slip chance, average back, return and the Customize search, for the custom slip and for Auto alike. A leg's card can show both, "Sportsbooks say 54%, we use 51%".
- Ranking in Auto stays on scv() and pscore() as now, so the picks do not move. Customize searches on `fa` and never also on scv(), pscore(), the matchup nudge, `ru` or `cu`.
- **Version.** Every board, saved line and graded slip carries `cv`, the correction's version: 0 before this step, 1 for the TAX and TAXE tables on that day. Any change to those tables is a new number, with its date and tables written in NOTES.md.
- Old graded results are never recalculated or edited. A row with no `cv` is 0. Record never adds "said" across versions: hits can be counted together, said against hit is split by version.
**Done when**
- For every NFL player over but touchdowns, `fa` - `f` equals its version's number, once. Its under is 1 - `fa`. For everything else nothing changes.
- One hand-worked slip matches the app to the last shown digit: chance, average back, return.
- Auto's slips on the same saved boards are identical before and after, every size, both kinds, both sports, both apps.
- Record's old totals are identical before and after.

## Step 3. Customize on Main slip
**The row.** Under Overs + unders / Overs only, closed, saying Auto. Auto looks as clean as today: nothing else is added to it.
**Three choices.** Auto. Hit chance: aim for a chance, get the best payout near it. Payout: aim for a payout, get the best chance near it.
**Slider.** The ends are what that night's lines can really reach for the legs, kinds, games, lowest leg chance and locked players chosen. A mark shows where Auto sits. It searches real combinations and says how much slips near that payout differ.
**Entry amount** beside the slider, the same amount as Your bet, with the dollars back.
**Lock** on each leg, only while customizing. **Shuffle** keeps the target. **More options**, folded: lowest chance for any leg (Any, 45, 50, 55%), skip players in slips played today.
**Compare with Auto**, folded, only while customizing: chance to hit, pays, if it hits, needed to break even, average back, average return. One sentence in plain words says the trade.
**From 30% up**: "we have limited history to check this against." It does not say the number is wrong.
**One game chosen**: the sliders are off and it says why. **PrizePicks**: no Payout slider, standard picks all pay the same. **Both**: the row is hidden.
**I played this** asks what went in and what it pays at checkout, compares that with our estimate, and saves to My slips under Record. This phone only.
**Done when**
- Auto is identical with Customize never opened, opened, and used then set back to Auto.
- The slip shown is the best one: on 20 saved boards it matches a slow search of every combination, within 1 point of chance or 3% of payout of the target.
- The slider never offers a value it cannot fill. Locking or unlocking a player moves the ends.
- No player, game or leg appears twice, and every leg passes Auto's eligibility rules.
- Chance is the legs' `fa` multiplied, payout matches the app's own payout for those legs, needed is 1 / payout, average back is entry x chance x payout, return is average back / entry - 1. Checked by hand on 5 slips a sport.
- Too few lines, one game, a stale board, a player ruled out and a kickoff all leave a clear sentence, never a blank or a broken slip.
- Under a quarter of a second a move on his phone. Works at 360 wide, light and dark, no sideways scroll, no page errors.
- My slips survives a refresh and a new version, can be undone, and nothing of it leaves the phone.

## Step 4. Checking it
- Before live: replay on saved games. In both choices said and hit stay as close as they were on Dec 29: NFL overs + unders legs within about 1 point, slips at 10, 20 and 26% within the ranges in NOTES.md. NFL overs only must land closer with `fa` than the 3 points low they were with `f`.
- After live: two weeks on Main slip before the next slip type. Any wrong number is fixed first.
- His own slips are for him. They are too few to judge the tool and are never used to change it.

## Step 5. The others
| Slip | Keeps | Limits |
|---|---|---|
| Price + Hot | its own pool | short range |
| Hail Mary, Buzzer Beater | overs at 40 to 50%, its reasons and saved touchdown spots | short range, 3 legs about 12% at most |
| Game + Players | the game pick | payout is an estimate, no chance shown if a player is in that game |
| Game Story | everything | never a slider: one game, only its tested rate |

## Audit of same-game chances (Dec 29, 2026, 2 PM). FOR HIS REVIEW, nothing approved, nothing changed
Test: sg_nfl.py on branch `samegame-nfl`, sg_nba.py on `samegame-nba`, dev/impact.py on `customize-dev`. Real closing lines, saved games, no requests. NFL 648 games (2024 to 2026), 33,177 bets; NBA 405 games of this season, 28,569 bets. "Link" 0 = unrelated. Ranges are 95%, by game.

**A. Pairs with a tested link (keep)**
| Pair | App uses | Real lines | Pairs | Both over: multiplied, app, hit |
|---|---|---|---|---|
| QB pass yards + top receiver's yards | .22 | .33 [.28, .38] | 1,208 | 25.0, 30.5, 32.6 |
| QB pass yards + 2nd or 3rd receiver's yards | .18 | .24 [.20, .28] | 2,320 | 25.0, 29.5, 31.1 |
| QB completions + top receiver's catches | .21 | .25 [.19, .30] | 1,168 | 24.6, 29.8, 28.3 |
| QB pass yards + his back's catches | .08 | .14 [.09, .19] | 1,549 | 24.7, 26.6, 28.0 |
| QB pass yards + his top back's rush yards | -.08 | -.07 [-.12, -.01] | 1,185 | 25.0, 23.0, 23.6 |
| NBA top passer's assists + top 2 scorers' points | .067 | .08 [.02, .14] | 1,058 | 24.3, 26.0, 26.0 |
| NBA top passer's assists + top 3 shooters' threes | .051 | .06 [.02, .10] | 1,816 | 23.1, 24.3, 24.8 |
| QB or back + own kicker | .07, .09 | not checked, no kicker lines in these files | | |
Same sign in every season (NBA: both halves). The app's numbers are right or a bit careful.

**B. Pairs the app only multiplies, and multiplying holds up**
Players on opposite teams: NFL +.006 [-.002, .013] (427,161), NBA -.005 [-.012, .001] (558,424). Teammates: NFL +.022 (364,629), NBA -.011 (483,324). Largest small ones: NFL passing + rushing teammates -.06, rushers on opposite teams -.05, NBA two scorers on one team -.03, assists + points +.04.
Whole player slips, hit against multiplying honest leg chances, ONE game (different games): NFL overs only 3, 4, 5 legs .98, .96, .94 (1.01, 1.00, 1.04), overs and unders 1.00, .98, .98; NBA overs only 1.04, .98, .95, overs and unders 1.01, .97, 1.06. Every range holds 1. Legs drawn at random inside the app's shape, not its own top picks. 5 legs is the least sure ([.84, 1.05]).
NFL overs miss because overs run under the books, not because legs share a game: 3 legs said 12.4, hit 10.6 in one game and 10.9 across games. That is step 2.

**C. Pairs the app only multiplies, and multiplying is wrong**
| Pair | Link | Pairs | Both: multiplied, hit |
|---|---|---|---|
| NFL game total over + passing over | .12 [.09, .16] | 5,793 | 25.0, 29.1 |
| NFL game total over + catching over | .09 [.07, .11] | 19,294 | 24.8, 27.2 |
| NFL game total over + rushing over | .04 [.01, .06], 2024 was -.02 | 7,113 | 24.9, 25.6 |
| NFL his team covers + rushing over | .13 [.10, .16] | 7,024 | 24.9, 26.8 |
| NFL his team covers + passing over | -.05 [-.09, -.02] | 5,720 | 25.0, 23.6 |
| NFL his team covers + catching over | none | 19,019 | |
| NBA his team covers + assists, combined, points, rebounds over | .12, .10, .09, .06 | 3,856 to 9,809 | 24.7, 27.2 (assists) |
| NBA game total over + points, combined, assists over | .09, .07, .07 | 3,875 to 9,807 | 24.6, 26.9 (points) |
| NBA game total over + rebounds over | -.07 [-.10, -.04] | 4,492 | 24.7, 22.4 |
| NFL passer + own catcher, the kinds not in A | about .13 | 91,796 with A's | 24.8, 26.6 |
The other way round (total under + player over) the slip hits LESS than shown. The last row is only in slips he builds by hand, tied() keeps it out of ours. Moneylines not tested, they should lean like the spread. Touchdowns not tested, no lines in these files.

**D. What each place does with the slip's chance**
| Place | What it does with it |
|---|---|
| Picking legs: main, Shuffle, Swap, One to add, one-game slips, Price + Hot, Game + Players, Hail Mary, Buzzer Beater, Live now and halftime slips | NOTHING. Legs are ranked one at a time |
| fits(), one-game slips | the tested -.08 pair is never put together. Real evidence, keep |
| tied() | passer + own catcher never put together, because of the payout cut |
| Good, Normal, Low price; needed payout, "pass if under"; average back | ADVICE |
| Flex or Standard; Best use of the boost now; Better as a 4 | ADVICE, it ranks sizes and types |
| Your picks bar and sheet, edited slips | ADVICE, same formula |
| "1 in N", Both, shared pictures and texts, folded slips | shown only |
| Hail Mary, Buzzer Beater, and the fair payout on PrizePicks | shown only, plain multiplying even when a tested pair is in it |
| Live now and halftime | shown and price advice, plain multiplying, links never apply. Phone alerts send single legs, no slip chance |
| Flex on 5 legs, two misses | plain multiplying while the rest uses the links. Tiny |
| Record, "said" for slips | plain multiplying, so it can differ a hair from what the page said. Hits, misses and money do not use it |
| Game Story | its own tested rate, never multiplied |

**E. Our own graded slips** (Underdog board, to Dec 28): sharing a game 131, said 10.0 wins, won 5; different games 134, said 11.4, won 8. Overlapping slips from a few nights: too few to judge either.

**F. What changing it would do**, all main and shuffle slips that share a game (NBA live board Dec 29, 376 slips; NFL practice board, 123)
| Change | Picks | Price word | Flex or Standard | Better as a 4 | Largest move in chance |
|---|---|---|---|---|---|
| Take the tested links out | 0 | NFL 1, NBA 0 | 0 | NFL 3, NBA 1 | 6% |
| Add the measured links in B and C | 0 | NFL 18, NBA 49 | NFL 9, NBA 64 | NFL 2, NBA 7 | NFL 25%, NBA 40% |
| Hide the chance on every shared slip (old step 1) | 0 | all go quiet | all go quiet | all go quiet | - |
A game bet with a player from that game was in 18 of 123 and 110 of 376. "Largest move" is of the chance itself, 5% can become 7%.

**G. Suggested, his call**
1. Keep the tested links.
2. Keep multiplying for players who share a game. It is supported now, so do not hide it. Label it an estimate, more so at 5 legs.
3. A game bet with a player from that game: the one real gap. Show no slip chance or slip advice there until links from table C pass on new games (week 17 on for the NFL, Dec 30 on for the NBA), then add them as a named correction.
4. The big same-game problem is the PAYOUT: cuts of 0 to 42%. Keep "up to", and let him type the checkout payout in.
5. Record and the page should use one formula from a set date on, old rows untouched.

## Pass or fail, both sports. One fail = it does not go live
| # | Check | NFL passes when | NBA passes when |
|---|---|---|---|
| 1 | Auto is the same as production, same board, every size, kind and app | 0 picks differ on 3 boards, one a full Sunday | 0 picks differ on 3 boards, one with 6+ games |
| 2 | Approved corrections only | each difference is on the list below, by name | same |
| 3 | Overs correction | `fa` - `f` = the version's number on every player over, once; under = 1 - `fa`; one hand-worked slip matches | `fa` = `f` on every line |
| 4 | Sliders | never offers an end it cannot fill, 20 boards; result within 1 point of chance or 3% of payout of a full search | same |
| 5 | Lock | locked legs stay through Shuffle, rebuild, new board and slider moves, 200 random tries, 0 lost; one that is ruled out or started is dropped with a sentence | same |
| 6 | Safeguards | 0 legs that Auto would refuse: 3+ books, questionable or out, started, stale board, weather, hardly runs it | 0 legs that Auto would refuse: 3+ books, questionable or out, started, stale board |
| 7 | Said against hit, saved games | overs + unders legs within 1 point, overs only with `fa` within 1.5 | legs within 1.5 points |
| 8 | Same-game slips | follow the rule he picks from G, in every place in table D | same |
| 9 | Checkout payout | saved apart from our estimate, never overwrites it, survives a refresh, never sent anywhere | same |
| 10 | The page | 390 and 360 wide, light and dark, no sideways scroll, 0 page errors, every tab reads the same as production | same |
| 11 | Nothing else touched | 0 requests, 0 writes, graded results and both shadows unchanged | same |

## The development copy: branch `customize-dev` (made Dec 29, 2026, NO FEATURE IN IT YET)
| Worry | Answer | How we know |
|---|---|---|
| Production files | cannot change them | the other 12 workflows are deleted there; GitHub gives its one check a read-only pass ("Contents: read") |
| Shared data (`history`, `live`, `news`, `past`, `nbapast`, `movelog`) | reads `history` only, cannot write | same pass |
| Scheduled jobs | none | GitHub runs schedules from `main` only, and the copy has none |
| Odds requests | none | the odds key is not given to it |
| Phone alerts | none | the phone codes are not given to it |
| Shadow engines | not read, not touched | own branches, own logs |
| His phone | its settings live with the web address, so a test page must NEVER be put on the app's address. He sees pictures or a private sample | rule |
The check (dev/isolated.py) fails the run if any of this changes. It holds as long as nobody adds a workflow to the branch, which that check looks for first.
**Merging:** only index.html, engine.py and docs, one step at a time. Never merge the branch itself, it would delete main's workflows.

## Baseline (Dec 29, 2026)
- App code: main at `2c85636` (docs after that do not change the app).
- dev/baseline.py runs the real page with the clock stopped and writes down every pick, swap, one to add, Shuffle, Price + Hot, Game + Players, Hail Mary, Buzzer Beater, Game Story, the words on each slip with and without Flex and a boost, and every tab, for both apps. Same answer twice in a row. Production against the copy, live board of 1:54 PM: 0 of 2,021 differ (fingerprint `df92f6b1fd003d70`).
- It compares both pages on the same board on every run, so it does not go stale.
- Graded slips: Underdog 265 (`17aa690b503221a6`), PrizePicks 60 (`e9418f7c1e668e9f`).
- STILL NEEDED: a full NFL board. Today's has almost no football, so the NFL was only run on a saved two-game practice board. Do it Sunday, Jan 3.
- engine.py changes also need trial.py with the old engine on ONE saved set of odds, no repeated pulls.

## Step 1 result (Dec 29, 2026, 2:30 PM)
| Check | NFL (4 saved games) | NBA (live board, 9 games) |
|---|---|---|
| Picks that differ from production | 0 | 0 of 2,022 items |
| Slips checked for the rule, wrong | 0 | 0 |
| Engine: board and slips the same but for the mark | yes, both apps | yes, 1 game |
| Page errors, sideways scroll at 390 and 360 | 0 | 0 |
STILL OPEN: the full football board on Jan 3. Checks: dev/step1.py, dev/baseline.py, dev/engine_same.py. The engine check caught one crash before it got anywhere (the game list has no date).

## Step 2 result (Dec 29, 2026, 2:35 PM). Numbers PROVISIONAL, shown = off
**Built.** correction.json holds the numbers by version, and three switches: `rank` (what Auto's Overs only ranking uses, 1), `store` (what is saved as `fa` beside `f`, 1), `shown` (does the app show `fa`, false). A new version can be stored and shown without moving Auto. Lines, slip legs and the log get `fa` and `cv`. Old rows have neither: version 0. Record's "said" stays on `f`. Prop of the day stays on `f`, it is graded that way.
**Over and under.** One of the two must happen on a .5 line, so under = 1 - over, raw and corrected. An over 2 points lower is an under 2 points higher. On a whole number a tie voids the pick for both sides, and both chances already leave the tie out, so the same holds. All 11,039 Underdog bets of the month were on .5 lines.
| Check | Result |
|---|---|
| Engine, step 1 against step 2, both apps | same boards and 176 slips, only the new fields differ |
| A made up version 2 stored and shown, rank left on 1 | same picks everywhere |
| Page with `shown` off against step 1 | 0 of 661 items differ |
| Page with `shown` on | 0 picks moved in 72 (NFL) and 132 (NBA) sets, each chance the legs multiplied once, NBA unchanged |
| Over + under = 1 | every line, on and off |
| Hand-worked slip | .335 x .519 x .543 = .0944, x 6.5 = .614 back, needs 10.59x, matches |
| Live NBA board, production against the copy | 0 of 2,022 picks differ |

**Is the correction the right size? Not settled** (overs, hit minus said, 95% range by game)
| | Bets | Books' chance | Corrected (v1) | Half of it |
|---|---|---|---|---|
| 2024 | 7,371 | -1.5 [-3.3, .3] | +.6 [-1.0, 2.4] | -.4 |
| 2025 | 14,923 | -3.1 [-4.3, -1.7] | -1.0 [-2.2, .4] | -2.0 |
| 2026 (v1 was learned here) | 10,883 | -1.5 [-2.9, -.1] | +.3 [-1.0, 1.8] | -.6 |
| Underdog's month (part of 2026) | 5,519 | -.5 [-2.4, 1.4] | +1.5 [-.6, 3.7] | +.5 |
The month is 75 games, so it cannot tell the three apart. On log loss half the correction beat the books' chance in all four, v1 clearly in two and even in two. Half was tried after seeing the numbers, so it is a candidate, not a finding. By bet type: catches look too small in v1 (-.5; seasons -2.6, -4.6, -.9), longest catch too big (-4.0; -.5, -2.7, -2.9), rush yards and carries about right. **Before `shown` goes on:** new games from week 17 on, v1 against half against none, named now.

**NFL 40% target, 60 of 72: do not trust it, no bug found.** 72 is 26 different slips (22 won) of 51 different picks on 9 days; 45 come from three Sundays in 2024, the same slip counted once for each of five books and three tries. Those picks were said 73, hit 92. No slip was in a game with odd prices. Even counted once the run is unusual (about 1 in 1,000), but it is one of about 40 targets looked at.
**NBA 30% target, 0 of 19: bad luck is enough to explain it.** 8 different slips, 23 different picks, 7 days. If every chance were right, 0 comes up about 1 time in 16. Its picks were said 66, hit 48, the same way NBA 65 to 70% ran low (66.3, 58.8 of 68), so keep the "limited history" words from 30% up in the NBA.
**For step 3:** count different slips and days, not tries, in every replay table.

**Links when one leg is over and the other under: they flip.** It is exact math, and the games agree:
| Pair, one over and one under | Pairs | App now (multiplied) | Flipped | Hit |
|---|---|---|---|---|
| QB yards + top receiver's yards | 1,208 | 25.0 | 19.5 | 16.8 |
| QB yards + 2nd or 3rd receiver's yards | 2,320 | 25.0 | 20.5 | 18.9 |
| QB completions + top receiver's catches | 1,168 | 25.0 | 19.8 | 18.8 |
| QB yards + his back's catches | 1,549 | 25.1 | 23.1 | 21.5 |
| QB yards + top back's rush yards | 1,185 | 25.1 | 27.1 | 26.8 |
| NBA assists + top scorers' points | 1,058 | 25.0 | 23.3 | 23.0 |
| NBA assists + top shooters' threes | 1,816 | 25.0 | 23.7 | 23.5 |
Changes the chance and the advice words only, no picks. His yes 2:38 PM.

## Links turned around: result (Dec 29, 2026). Finished before Customize was started
- Same coefficients. Same side: as tested. Opposite sides: the sign flips.
- **Bounds.** A pair can never hit more often than its less likely leg, or less often than a + b - 1. The limit is now in the formula. It is never needed when both legs are 20 to 80%; with the .22 link it can be at the edges, such as 15% with 90%.
| Check | Result |
|---|---|
| 21,609 made up pairs, all four corners (over/over, over/under, under/over, under/under) | all inside the bounds, corners add to 1 and to each leg's own chance |
| 256 real board pairs a board, two boards, books' and corrected chances | right sign, right size, third leg untouched |
| 768 Flex sums a board | never past 1 |
| 400,000 drawn pairs against the formula | .2106 and .2101, .2356 and .2359, .2585 and .2583 |
| Auto picks against step 2 and against production, two boards | 0 of 661 and 0 of 1,146 moved |
| Words against step 2 | 1 changed: a 5 leg PrizePicks Flex says 14.4x, was 14.3x |
| Steps 1 and 2 again | pass |
That one is on purpose: Flex with two misses now uses the links like the rest, it multiplied plainly before.

## Step 3 result (Dec 29, 2026, 3:20 PM): Customize on Main slip, in the copy
**How it treats the limits.** One pick a game, players only. So no two legs ever share a game: no link, no same game cut and no unproven chance can enter a slip or a slider end. Game bets stay out because what they pay is our estimate. Every leg comes from the list Auto fills from first (3+ books, not questionable or out, not started, weather, the football left out rules, two of a bet type at most). The chance is the one the app shows, the payout the app's own. Kicker links cannot come up.
| Check | Result |
|---|---|
| Auto: never opened, opened, used then set back, every size, both kinds and apps | same picks and same words |
| Page against the copy before this step, 4 saved football games | 0 of 661 items differ |
| Against a slow search of every combination, full and thinned out boards, 3 to 5 legs | 0% worse in 44 million combinations on the made up nine game board, 1.3 million on the football board |
| Slider stops | every one filled: within .6 points of the chance, 2.7% of the payout |
| Locks | 560 random taps on two boards: none lost, a lock never changes the slip on screen |
| Locked player out, questionable, started, number moved | let go with a sentence, or kept on his new number |
| Legs Auto would refuse, two from a game, a player twice, three of a bet type | 0 |
| Chance, payout, average back against the app's own numbers | same on every stop |
| One game, too few games, no lines, Both, PrizePicks (no Payout) | each says why, Both stays on Auto |
| My slips | checkout total kept apart from the estimate, survives a refresh, undo and delete, skip played players works |
| Live NBA board, 3:35 PM: all of the above, steps 1 and 2 and the links | pass, 0 of 2,025 items had a changed pick, 0% worse in 11 million combinations, 840 random taps |
| Speed, nine games, browser slowed 4 times | about 10 ms a slide, up to .8 s the first time a mode is opened |
| 390 and 360 wide, light and dark | 0 errors, no sideways scroll |
| Limited history note | from 30% up |
**Found and fixed on the way:** the slider took .9 s a move on a big NBA night; a locked player whose game started stayed locked when too few games were left; the slider text quoted another slip after a lock.
**Not real boards:** the nine game board is one real practice game copied with nudged numbers. "20 saved boards" in the plan is met with thinned out copies of real ones, not 20 different nights. The full football board on Jan 3 still counts.
## Step 4 result (Dec 29, 2026, about 4 PM). NBA passes check 7, FOOTBALL FAILS IT. Nothing changed because of it
The copy's real page (22eaa6a) on past nights: 537 boards, every slider stop, 3 to 5 legs, both kinds, first slip, against Auto on the same board. All payouts SIMULATED. Corrections off. Driver on branch `step4-replay`, file sent as Audit 6. Each night counts once, ranges from redrawing nights. 0 sums that did not match, every outcome found in the box scores agrees.
| | Nights | Slips | Said | Hit | Back | Auto back |
|---|---|---|---|---|---|---|
| NFL, sportsbook prices | 50 | 34,065 | 12.3 | 10.3 [8.6 to 12.0] | .68 [.58 to .80] | 1.03 |
| same, 2024 + 2025 only | 32 | 23,759 | 12.1 | 9.0 [7.3 to 10.7] | .59 | .91 |
| NFL, Underdog's month | 6 | 705 | 13.1 | 16.9 [6.7 to 28.4] | .85 | 2.05, too few |
| NBA, sportsbook prices | 30 | 18,844 | 12.2 | 14.5 [12.1 to 17.0] | 1.09 [.88 to 1.33] | 2.02, 1.39 without its best 2 nights |
| NBA, Underdog's month | 23 | 3,729 | 11.9 | 10.5 [7.0 to 14.4] | .83 [.51 to 1.20] | .48 |
- PICKS, check 7: NFL overs + unders 52.0 said, 50.0 hit [gap -3.4 to -.7], allowed 1 point: FAIL. Overs only 52.0, 49.6, cannot be judged as written while the correction is off. NBA 51.9, 52.4 and 51.0, 51.1: PASS.
- WHY football: overs + unders is still 90% overs, since only the two tested unders may enter. Its overs 51.8 said, 49.2 hit [-4.0 to -1.1], worst at 40 to 50% (47.9, 43.7), its unders 50.6, 54.9.
- MODES (NFL / NBA, sportsbook prices): Hit chance .66 / 1.02, Payout .70 / 1.16. Sizes 3, 4, 5: .75 .73 .61 / 1.07 1.17 1.01. Kinds: overs + unders .71 / 1.19, overs only .66 / .96.
- Set near Auto's own chance, football 3 legs did the same as Auto (1.06, 1.05). Stops worth .90+ gave .81, all stops .68: much of the loss is far ends of the slider at a poor price.
- ODD RESULTS: NFL 60 of 72 is GONE: slips said 30%+ 89, said 33, won 35 (39%), picks 63.4 said, 65.3 hit. The prototype took any under, the real one does not. NBA 0 of 19 is SMALLER BUT THERE: 128 slips, said 33, won 25 (20%), by night 17.7 [9.7 to 26.1], 136 picks 65.2 said, 56.6 hit, 9 dates, some the same nights, so a re-check and not new proof. Keep the 30% note.
- NBA stand-in prices promise too much (Auto 1.17 predicted), do not believe returns over 1.
- Missing: weather, questionable tags, NBA Nov 1 to 27 (under 3 books saved).

## Football with the correction off, half and full (Dec 29, 2026, 4 PM, his ask, sent as Audit 7, ChatGPT reviews it)
Same replay, slips rebuilt on each setting, sportsbook prices, 50 nights, simulated: none 12.3 said, 10.3 hit, .68; half 12.0, 11.0, .75; full 11.8, 11.3, .78; Auto 1.03 to 1.04. On 2024 + 2025, which it was not learned on: 12.2 / 9.0 / .59, 11.8 / 9.8 / .66, 11.6 / 10.4 / .72. So full closes most of the gap, but still paid less than Auto. Nothing decided: the frozen test and his review come first. Both corrections stay off.

## NBA release (candidate ready Dec 29, 2026, 4:30 PM, NOT LIVE, needs his yes)
- Branch `nba-release` = main + index.html (eafa1e7), one commit. The engine is NOT in it, so the lines, grading and Record stay as they are; the engine parts of steps 1 and 2 wait for football.
- `CZSP={nba:1}` on the page is the switch. In football the row is not there and a saved setting does nothing. My slips can only be saved from the NBA row. Football turns on with nfl:1, only after its own pass.
- ALSO in it, both sports, approved earlier: no chance on a slip with a game bet and a player from that game; links turned around for over + under; the kicker sentence.
- PASSED: live board (0 of 2,022 items with other picks, 73 with other words, all from the two corrections), 4 game and 9 game practice boards, steps 1 to 3 and links, dev/release.py (football off in every size, kind, app, Both, and coming back from the NBA), 26,790 NBA replay slips the same as Audit 6, put up and taken back on a made-up site: lines kept, main came back exactly.
- NOT CHECKED: a full football Sunday (Jan 3), a real iPhone, PrizePicks slips on past nights.
- TO GO LIVE, only on his yes: merge main into `nba-release` and run rulecheck on `customize-dev` again if main's page changed; merge to main; start page.yml (no requests); look at the live page; watch the first evening.
- TO UNDO: revert that one commit, start page.yml. A few minutes, plus up to 10 for the phone's saved copy.

## Release candidates, Dec 29, 2026, 4:30 PM (this replaces the first one above, NOTHING LIVE, needs his yes)
ChatGPT checked Audits 6 and 7 (his word, 4:08 PM).
**1. NBA, Underdog only: branch `nba-release`, ccd7861, main + index.html.** `CZSP={nba:1,nfl:0,pp:0}`. No row on PrizePicks or in football; dev/release.py proves both look and pick the same as Auto. Live board: 0 of 2,022 items with other picks, 73 with other words. New dev/iphone.py: 100 checks by touch in WebKit, Safari's engine, at iPhone 15 (light, dark, sideways) and SE size, all pass: opening, slider, locks, Shuffle, Payout, Compare, lowest chance, saving, reopening, deleting, tap sizes, typing size, sideways scroll. Rollback rehearsed, exact.
Still his: a try on his own iPhone. Practice copy with made-up numbers, a private page away from the app's address.
**2. Football beta: branch `nfl-beta`, d464e51, one commit on top of 1; tests on `nfl-beta-dev`.** `nfl:'beta'`: off until a phone turns it on under Record (pbbeta), so it can go to every phone and still be on only his. Says Beta and that slips hit about 10 in 100 when we said 12. Same chances as everywhere, corrections off. dev/beta.py. `nfl:0` takes it away. GO needs the full Sunday board check, Saturday Jan 2, 5:20 PM.
**PrizePicks (`pp`)** stays off until its own slips are replayed at its own payouts.

## Final checks before the NBA goes live (his list, Dec 29, 2026, 4:36 and 4:43 PM). Branch `nba-release`, rebuilt
Words only, no pick changed: combined chances say estimate; Compare names what is before and with the boost, and has the payout needed to break even; "Pass if under" says it is a guide for a normal cut, not the break-even. Boost checked on his checkout: 3.92x, 4.65x with 25%. A boost changes no pick and no chance, and both sides of Compare use the same one. Fixed on the way: a longer label pushed the big number out of the box. 152 iPhone checks. The nine game practice board fails dev/step1.py because 72 of its made-up lines share an id; real boards do not.
Football beta stays off: Saturday check, then a fresh Sunday board. Advice: paper only until its chances land closer.

## NBA CUSTOMIZE IS LIVE (his yes, Dec 29, 2026, 5:10 PM; up at 5:11 PM), Underdog only, commit f7bca81
Checked on the page that is up: it is main's page, 0 picks differ from the page before, 0 failed checks. The first board refresh after it passed. TO UNDO: revert f7bca81, start page.yml.
**Added 5:50 PM, his yes:** the small "Auto" over the slider was only a label and he took it for a reset. Now it is a button that does what the top Auto does (both tested as a full reset). 0 other words or picks change.

## Football next (his split, Dec 29, 2026, 5:14 PM)
- Beta on `nfl-beta-dev`, its words now say paper only. Checks: Thursday 4:50 PM, Saturday 5:20 PM, then Sunday's board. On Dec 29 no day on the live board had 3 football games with lines yet.
- With one player a game it can make nothing on a one or two game day. Picking several games by hand reaches other days.
- ChatGPT: Audit 7 for accuracy, Audit 2 and 3 for links, Audit 8 (new) for small slates, spreads and totals, and what the rules refuse. replay8.py on `step4-replay`.
- FOUND: Customize refuses 93% of football unders. Those said 50.2 and hit 51.3 to 53.1 by season (Underdog month 50.3, 50.1); overs held back 47, 42 to 44. So the limits on overs look right and the limit on unders is the one to test, on 2024 + 2025 first. Nothing changes before that.

## Football beta ready, NOT LIVE (Dec 29, 2026, 6:45 PM). Branch `nfl-beta-rc`, tests on `nfl-beta-dev`
Live since 6:21 PM, his yes: the small Auto resets in place (f019311).
- Off on every phone until turned on under Record. 3+ games: sliders, labeled Beta, chance runs high, paper only. One game, or too few: a Paper slip from Auto's one game rules with lock, swap, Shuffle and lowest chance. NO combined chance, payout, share or "I played this" there. Auto unchanged.
- PASSED: 9 past nights (six of 10 to 14 games, one of two, two of one) with the beta's own checks and by touch in Safari's engine; the live board, 0 other Auto picks. That board had no football games up, so real lines wait for Thursday 4:50 PM, Saturday 5:20 PM and Sunday.
- Also in it: the big numbers wrap on the smallest phones, a small slip up from today's longer label.
- Unders research and one game replay: RESEARCH9.md on `step4-replay`, sent as Audit 9. More unders NOT in the beta. Forward test frozen for games from Dec 31.
- TO UNDO: nfl:0 or revert, then page.yml.

## LIVE Dec 29, 2026, 8:45 PM (his yes, 7:52 PM): Customize fixes aea1161, football beta 0bf72ef
Found by ChatGPT, him and the new tests, all fixed:
- Two locked players of one game could get into a slip with a chance. Now locks, held slips, Swap and the search go by one rule (czjoin, czfit): one player a game whenever a chance shows.
- Swap could take a second player from a game, go under the lowest chance or take out a locked player.
- An open page did not notice a game starting until a tap, and showed old numbers on coming back. Now it looks every 10 seconds and at once on coming back; away 2+ minutes it looks for a newer board (no odds request).
- Opening a newer board dropped every lock without a word. Now they stay and are checked again. The reload after 15 minutes keeps Customize too.
- A dropped lock is always explained, box open or closed. Out, questionable and started beat a lock. A used player who is locked stays, and it says so.
KEPT FOR EVERY UPDATE, in dev/ and in rulecheck on `nfl-beta-dev`: trans.py (random walk over every button, both sports, 3 to 5 legs), clock.py (real clock past start times, background, ruled out while away), iphone.py, iphone_nfl.py, beta.py. fulltest.py on `step4-replay` runs them on 9 past football days (6 of 10 to 14 games).
TO UNDO: football only, revert 0bf72ef; both, revert aea1161 too; then page.yml.
Review at 300 new unders is a MILESTONE, not an approval (his words, Dec 29).

## The three way correction test (branch `corrtest`, frozen Dec 29, 2026, fingerprint a04a0a866320)
None, half and full version 1 on new football games from Dec 31. It reads the app's own saved lines and results, no requests, read only. First look at 2,000 overs or after the Super Bowl. It may stay too close to call this season. `shown` stays off until he has seen it.

## Rollback
Each step goes to main as one commit of its own. To undo: revert that commit, start page.yml (page only, no requests) or refresh.yml (engine), then run the baseline check: 0 differences from the step before. `cv` on old rows stays. My slips on the phone are kept, just not shown. Whole thing: app files back to `2c85636`.

## Differences from production, on purpose
These are in the copy only. Production has none of them.
1. **Step 1, Dec 29, 2026 (his yes, 2:04 PM).** Slips with a game bet and a player from that game: "Not shown" for the chance, no price words, no Flex or Standard advice, no Better as a 4, on the slip, Your picks, Game + Players, Both, and shared pictures and texts.
2. **Step 1.** A slip or pair card using a kicker link says it is not checked on real lines yet.
3. **Step 1.** "Normal price" on a slip sharing a game now adds "if it pays in full", as "Good price" already did. Your picks says "up to" on those.
4. **Step 1.** Record: new slips of that kind carry a mark (`un`). They count in hits and money, "Expected" leaves them out and says how many it covers. Slips graded before have no mark and do not change.
5. **Step 2 (his yes, 2:29 PM).** Each NFL line, slip leg and log row also saves the corrected chance and its version. Nothing on the screen changes while `shown` is off.
6. **Links (his yes, 2:38 PM).** They flip when one leg is over and the other under, stay inside the bounds, and count for two misses on Flex. The kicker note shows on those too.
7. **Step 3.** A Customize row on Main slip, closed and on Auto when the app opens. My slips on top of Record, only once one is saved.
Later differences get a line here with the date and his yes.

## Later, only when he asks
- Export and import for My slips: one button that saves a small file or a code, and one that reads it back, merging without doubles. The phone's storage can be cleared, so say so under My slips until then.
- NBA price check like the football one of Dec 29 (latecheck.py): saved start against the real tip-off, games with far too many 65%+ lines, prices that knew too much, then the main NBA results again without them. Read only, no requests, so it can run any time.
- Alternate numbers, when the feed has them with prices.

## Known limits to keep saying
- NBA 65 to 70% picks ran low: 66.3 said, 58.8 hit, only 68. NFL 66.7, 67.3 (446). Past 70%: no clean count.
- Slips past about 32%: too few to check.
- NBA money is judged on stand-in prices except for one month of Underdog's own.
- These slips were honest, not profitable: the football replay gave back 80 to 93 cents per $1.

## Priorities set Dec 29, 2026, 8:26 PM (Underdog first, PrizePicks parked)
1 validate football Customize Thu, Sat, Sun. 2 frozen chance, unders and one-game research goes on. 3 alternate numbers. 4 easier 3 to 5 leg slips. 5 real checkout payouts. ChatGPT audits, nothing unvalidated goes live, no new paid plan without his yes.
ALTERNATES: PropLine still has only Underdog's main number (0 of 53 player bets had a second one, NBA, Dec 29). Two providers document real ones with a multiplier: The Odds API (free 500 credits, $30 plan has history, props since May 2023, start of Underdog alternates not stated) and UnderdogAPI.com (free 25 credits, $49, since Nov 6, 2026). No sample seen. Underdog's terms bar automated access and no provider showed its permission. Pass mark: 95%+ of numbers on his screen present, 95%+ of multipliers within .02, both sports.
EASIER 3 TO 5 LEG SLIPS (easyslip.py on step4-replay, run 52663097079): DOES NOT PASS. No 2025 data at 3+ books. 2026, football, price guessed: legs said 78.5 hit 82.2 (4,610, players repeat). Slips at 80 to 90% a leg: 3 legs 69% won, 1.27x, .87 (7 days); 4 legs 67%, 1.36x, .90 (6); 5 legs 60%, 1.32x, .79 (6). At 65 to 72%: 42%, 2.54x, 1.07 [.58 to 1.64] (10); 23%, 3.33x, .77 (6); 17%, 4.02x, .68 (5). Audit 10.

ALTERNATE TRIAL RESULT (Dec 29, 9 PM, branch altlines-trial, never merge): The Odds API OUT, 0 real alternates in 97 player bets, its alternate list is standard lines that do not pay 1x. UnderdogAPI.com NOT PASSED, marks 67 (NFL) and 76 (NBA) of 100 lines as having alternates but returned none for 4 of them. No provider has shown a real Underdog alternate yet. Underdog permission still open. Audit 11.

ALTERNATES, TWO TRACKS (Dec 29, 9:20 PM): feeds: Prop Professor is next to test (free credits, needs his yes, check the number is really different). By hand: his screens go through manual.py on altlines-trial against 3+ sportsbooks on the exact number; private page "Alternate line lab" is the research builder, never on the app address. First target Ravens at Bengals Dec 31. Judge our price guess at 60+ alternates a sport.

PROP PROFESSOR OUT (Dec 29, 9:31 PM): 594 Underdog bets (NFL 470, NBA 124), none with a second number. No feed tested has a real alternate. HIS RECORDINGS (9:12 PM, ChatGPT has them, not redone here): our price guess (.93 / chance) too high on 53 of 60 sides, 17 within .02. Do not quote guessed payouts as real, and Audit 10 (easier slips) used that guess, so its money back is likely too rosy. Three lines kept apart: Underdog 1x line, the number the app opens on, the books own line. NEXT: numbers from the recordings as a table, then checkout pairs (same players, standard and easier). Payouts and chances are judged separately.

HIS SCREEN PRICES (Dec 29, 9:12 PM, Ravens at Bengals, read by ChatGPT, compared here, Audit 12): 72 sides with 3+ books. Guess .93 / chance too high on 64, but middle miss .04; 65 to 90% picks within .02 on 12 of 13, long shots (10 to 35%) none, miss .20. Chance x price: standard .900 (18), alternates .900 (54), 65 to 90% .922, long shots .861. One game, prices only. CORRECTED 9:40 PM: the 1.80 / 1.74 on 1x lines are PAGE prices. Settled Dec 27 already (NOTES.md, "PLAYER PAGES CAN SHOW A LOWER x"): players-only slips from different games pay the feed, five of five within .3%. So app payouts stand. Page margin: standard 10.9%, alternates 10.4%, rushing 9.4, receiving 10.9, long shot overs worst. NOT KNOWN: what a slip pays for an alternate. Test: three picks, three games, standard and then one step easier, page prices and both totals.

WHOLE ENTRIES (Dec 29, 9:45 PM, his ask): app payouts stay as they are. No Customize growth until the alternate payout formula is settled: entry.py on altlines-trial, three formulas fixed before the first alternate checkout, right = within 1% on 5+ entries from different games, 2+ days, both sports. A pick worth .92 is an entry worth .78 on 3, .72 on 4, .66 on 5 if every pick is worth that and the slip pays page prices.

MIXED ENTRIES (Dec 29, 9:50 PM, his yes): four formulas frozen in entry.py, commit a66b4b3 on altlines-trial. Per sport apart: 5 entries choose, 3 blind confirm, 2+ days. One day = five players in five games, a 3 pick standard control plus four entries (5 picks with 2 easier, 5 all easier, 4 with 2, 3 with 1). First: NBA Dec 30 before the 6 PM tip. NFL: any five Sunday games. Goal later: Customize over standard and alternate numbers. Audit 13.

MIXED ENTRIES VERSION 2 (Dec 29, his ask 9:44 PM), commit 8b63073 on altlines-trial, replaces the version 1 line above: five formulas (SUBSET added), tie and size bugs fixed, standard only checkouts of 3, 4 and 5 picks needed per sport, blind entries need the payout written first. One day = seven checkouts, same five players in five games. Payouts and chances stay two separate tests. Audit 14.

MIXED ENTRIES VERSION 3 (Dec 29, 9:47 PM, his ask), commit 4d37d16 on altlines-trial, replaces version 2: ledger.py keeps an append only, time stamped log; choice and predictions are saved before the blind checkouts; bash anchor.sh LOG note after every step. The log is private (players, prices), send him a copy after each sitting. The seven checkout plan stands. Audit 15.

MIXED ENTRIES VERSION 4 (Dec 29, 9:51 PM, his ask), commit 97d78a0 on altlines-trial: repeats refused (player, stat, direction, exact line, game with date), log checked against the published fingerprint before every step (ledger.Log publishes by itself, no anchor.sh). Real log: /home/claude/alt/payout.jsonl, not started. Send him the log and its fingerprint after each sitting. Throwaway branches alt-smoke, alt-smoke2 can be deleted. Audit 16.
