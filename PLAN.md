# Customize Slip: the agreed plan

Design finalized by the owner Dec 29, 2026, 1:41 PM. **Nothing here is built. Do not start until the last Week 18 game is graded AND he says go.** No more features: anything not on this page needs his yes first. The tappable sample is `design/customize-sample.html` (made-up players), the numbers behind it are in NOTES.md, search "Customize slip".

## Order. One step at a time, each one live and checked before the next
1. Stop showing a combined chance when legs share a game.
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

## Step 1. Legs from one game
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
- Each NFL over keeps **both**: `f`, the sportsbooks' chance, never changed, and `fa`, the adjusted one (`f` + `tx`). Unders and the NBA have `fa` = `f`.
- `fa` is the one number for the slip chance, average back, return and the Customize search, for the custom slip and for Auto alike. A leg's card can show both, "Sportsbooks say 54%, we use 51%".
- Ranking in Auto stays on scv() and pscore() as now, so the picks do not move. Customize searches on `fa` and never also on scv(), pscore(), the matchup nudge, `ru` or `cu`.
- **Version.** Every board, saved line and graded slip carries `cv`, the correction's version: 0 before this step, 1 for the TAX and TAXE tables on that day. Any change to those tables is a new number, with its date and tables written in NOTES.md.
- Old graded results are never recalculated or edited. A row with no `cv` is 0. Record never adds "said" across versions: hits can be counted together, said against hit is split by version.
**Done when**
- For every NFL over `fa` - `f` equals its `tx`, once, and for everything else they are equal.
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
**Past 30%**: "we have limited history to check this against." It does not say the number is wrong.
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

## Later, only when he asks
- Export and import for My slips: one button that saves a small file or a code, and one that reads it back, merging without doubles. The phone's storage can be cleared, so say so under My slips until then.
- NBA price check like the football one of Dec 29 (latecheck.py): saved start against the real tip-off, games with far too many 65%+ lines, prices that knew too much, then the main NBA results again without them. Read only, no requests, so it can run any time.
- Alternate numbers, when the feed has them with prices.

## Known limits to keep saying
- NBA 65 to 70% picks ran low: 66.3 said, 58.8 hit, only 68. NFL 66.7, 67.3 (446). Past 70%: no clean count.
- Slips past about 32%: too few to check.
- NBA money is judged on stand-in prices except for one month of Underdog's own.
- These slips were honest, not profitable: the football replay gave back 80 to 93 cents per $1.
