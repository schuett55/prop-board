# Alternate number trial (The Odds API, free plan). RESEARCH ONLY
Started by hand, no schedule. Knows nothing about the app: no app code, no app passcode, no PropLine key. Nothing here reaches the board, Auto, Record or Customize. Never merge.
Asks for one game's Underdog numbers and nine sportsbooks, encrypts the answer and saves it on `audit-export-out-altlines-*`. The public log shows counts only. Raw data is never posted or passed on (the provider bars redistribution).
PASS MARKS, set Dec 29, 2026 before any sample was seen, for each sport on its own, against his Underdog screens taken within 3 minutes of the pull:
1. 95%+ of the player, stat, side and number choices on screen are in the sample.
2. 95%+ of the multipliers that are there match within .02.
3. Nothing in the sample as open that the app shows closed (the provider has no documented open flag, so a missing number counts as closed).
4. Standard and alternate are told apart, 95%+ agreeing with his screen. Their alternate list also holds STANDARD numbers that do not pay 1x, so being in that list proves nothing. A number is an alternate only if it differs from the standard number. One it cannot tell counts against them.
5. Fresh: their stamp is 5 minutes old or less at the pull, AND three pulls 2.5 minutes apart say what the stamp means. If it only says when they last looked, it is never shown as when a price changed; we note changes ourselves between pulls.
6. At least 40 REAL alternates, 2+ besides the standard number on at least 4 players, or the result is "too few", not a pass.
(4 and the changes in 5 and 6 were added Dec 29, 2026, 8:38 PM, his ask, before any sample.)
Two games can check the FEED. They cannot check whether the chances are right: that needs 500+ graded numbers over many days.

## Result, The Odds API, Dec 29, 2026, 8:45 PM: OUT for alternates
One NFL and one NBA game, 18 credits. 97 player bets, every one with ONE number, 0 real alternates. Its alternate list held 50 standard numbers that do not pay 1x and nothing else. Fails mark 6 before any screen is needed. Stopped there: the three timed pulls were not run. All lists carried one shared stamp 38 to 43 seconds old, which looks like last look, not last change (not proven).

## UnderdogAPI.com, set up Dec 29, 2026, 8:55 PM, no data yet
Same pass marks. Added before any sample: open or closed is checked against their `available` flag, `source_updated_at` is tested as the change time and `observed_at` as the look time, and two 3 pick slips built only from alternates must show the total we work out (6.5 x the multipliers) within 2% at his checkout, not placed, no boost, different games.
Their terms allow apps, models and analysis, no resale of raw feeds. They say they are not approved by Underdog. Underdog's terms bar automated copying and allow manual use or approved APIs. So Underdog's permission is NOT confirmed. Their privacy page says every request with a key must carry a short task summary, kept 35 days: we send none unless refused, then only "Look up current player lines" (his yes, 8:51 PM). Documented API only. NFL and NBA reported apart.

## Result, UnderdogAPI.com, Dec 29, 2026, 8:59 PM: NOT PASSED
NFL 67 of 100 lines marked as having alternates, NBA 76 of 100, but 4 marked bets (2 each) came back empty, 0 numbers. Their changes list gave 503 twice. 12 credits left. No screens needed. Open: not collected, or paid only. Ask them before anything else.

## Second round of providers, Dec 29, 2026, 9:05 PM (their pages only, no sign up)
- Prop Professor: says Underdog (Alt) picks come one by one with their own multiplier, NFL and NBA. 5,000 free credits once, a pre-game board costs 25 per league and book. Paid from $99. Own use only. No Underdog sample shown, history from Dec 15, 2026 with Underdog not named. "Alt" may only mean standard lines that do not pay 1x, the same trap: check the NUMBER first. NEXT to test, needs his yes.
- Betstamp: says it has Underdog alt ladders, NFL and NBA. Price by demo only, main screen about $249 a month by others' reports. Multipliers not mentioned.
- OpticOdds: lists Underdog (Multipliers). No public price, others report about $5,000 a month. Out.
- SharpAPI: Underdog off for now. ParlayAPI: alternates still not stated. SportsGameOdds: placeholder prices. Scrapers on Apify: one shows real ladders, but it copies Underdog's site by machine, which Underdog's terms bar. Not used.
- None shows Underdog's permission.
## Manual track
manual.py reads screens.csv (tests in manualtest.py), rules at its top. lab.html is the private builder's page without its data (never commit the filled one: odds). Judged at 60+ alternates a sport.

## Result, Prop Professor, Dec 29, 2026, 9:23 to 9:31 PM: OUT for alternates
223 of 5,000 free credits. Its Underdog board twice, then its whole price list for 4 stats a sport: no bet had a second number. "Underdog (Alt)" = standard lines that do not pay 1x. Its updatedMs is hours old and differs by line, which fits a change time.
His recordings (9:12 to 9:15 PM) went to ChatGPT, not here. ChatGPT: 61 numbers, 7 bets, 6 players. The app opens on a different number (Henry 49.5) than Underdog's 1x line in all four feeds (47.5).

## Whole entries (entry.py, written Dec 29, 2026, 9:45 PM, before any alternate checkout)
Dec 27 math redone from the notes: 6.5 x 1 x 1 x .83 = 5.395, shown 5.39. Page way 1.74 x 1.80 x about 1.55 = 4.85, 10% under. The first two prices were read off his pages; the third is worked out from .83. The checkout picture itself is not in the files here.
Three formulas (PAGE, FEED, LIFT) are fixed before the test. PAGE and FEED sit within 1% of each other on 3 picks, 2% on 4, 14% on 5, so a 5 pick tells those two apart.

## FROZEN Dec 29, 2026, 9:55 PM (his ask, 9:39 PM): mixed standard and alternate entries, 3, 4 and 5 picks
entry.py is the rule, FREEZE.txt its fingerprint. It replaces the three formula draft of 9:45 PM: SPLIT added, rounding allowed for, sports judged apart, 5 to choose and 3 blind to accept. No alternate checkout had been seen. Made-up test, 400 tries each: entrytest.py.
Per sport: 1) 3 picks all alternates 2) 3 picks, 1 alternate 3) 4 picks, 2 alternates 4) 5 picks, 2 alternates 5) 5 picks all alternates, over 2+ days, plus one all standard 3 pick each day. Then blind: 3 with 2, 4 all, 5 with 3. One or two harder numbers among them.

## Which checkouts to take (design.py, 9:45 PM, made-up entries at his page prices, frozen rule unchanged)
Two 5 pick entries of the right kind told all four formulas apart in every try: 2 alternates + 3 standard, and all 5 alternates. A 3 pick can never tell FEED from SPLIT (they differ under 1%, so there it hardly matters). All alternates alone can never tell PAGE from SPLIT. Standard picks with a LOW page price (1.74, not 1.80) tell more.
ONE DAY, one sport, five players in five games, standard and easier price for each:
 0 control: 3 picks, players 1 2 3 standard. 1: 5 picks, 1 2 easier, 3 4 5 standard. 2: 5 picks, all easier. 3: 4 picks, 3 4 easier, 1 2 standard. 4: 3 picks, 5 easier, 1 2 standard.
Every alternate is used exactly twice, the most the rule allows. The fifth entry comes on a second day with its own control, then the 3 blind ones.

## VERSION 2, FROZEN Dec 29, 2026, before 10 PM, no real alternate checkout seen
The outside audit found two bugs in version 1 (a tie after five could be accepted after eight; 2, 3, 4 picks passed for 3, 4, 5) and a fifth formula, SUBSET. All three are in entry.py now, FREEZE.txt is new, entrytest.py keeps both bugs as tests. Added: blind entries need pred_x written first, and standard only checkouts of 3, 4 and 5 picks must be right before a formula can be chosen.
ONE DAY is now seven checkouts with the same five players: standard 3, 4 and 5 picks, then the four with alternates. 5 picks with 2 easier + 5 all easier told all five formulas apart in all 750 made-up tries.

## VERSION 3, FROZEN Dec 29, 2026, about 9:55 PM, no real alternate checkout seen
Third bug found outside: version 2 looked at everything at once, so standard checks added after the blind results still counted. Now ledger.py keeps an append only log, each step sees only what is above it. The choice is saved at once with its entry IDs, time and rule fingerprints. A prediction must stand in the log before its checkout. The log itself holds players and prices, so it stays private; anchor.sh puts only its fingerprint here after each step, before the next checkout is asked for.
STILL ON TRUST: whether a checkout was opened before the page prices were sent. For blind entries page prices come first, then the prediction, then the checkout.

## VERSION 4, FROZEN Dec 29, 2026, about 10 PM, no real alternate checkout seen
1. The same slip twice is refused in a sport, whatever its ID, order, spelling or day, across both stages. A pick is player + stat + direction + exact line + game with its date, so another line, side, stat or a later game of the same teams is a new pick. Games are written "Pelicans at Pistons 2026-12-30" and checked against the team list.
2. Before anything is added or any verdict is given, every fingerprint in anchors.txt on this branch must match the log, and the last must be the whole log. If GitHub cannot be read, nothing goes on.
Tried on the real GitHub on throwaway branches alt-smoke and alt-smoke2 with made-up players (safe to delete): price edited, line cut from either end, half a line, emptied, deleted, swapped, extra line. All refused.
STILL ON TRUST: the branch itself. Whoever can force push could rewrite anchors.txt together with a log. A copy of each fingerprint given to the owner and the auditor closes that.
