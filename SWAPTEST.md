# Do the players Auto swaps in do better than the ones it drops? (written before looking, Dec 30, 2026)
Research only. Saved data only, no odds requests, cannot reach the app. Follows the one night study in branch `optimizer-refresh`.

**Data.** Branch `clockpast`: every price change by Underdog and 11 sportsbooks, to the second, for finished games of about the last 30 days. Box scores give the results.
**Boards.** For each day, a board 300, 270, ... 30 and 10 minutes before the first game, then every 30 minutes until the last game starts. A board holds only what had been posted by then. Games already started are off it. The slips come from the live page itself (93003bd), its Auto rules, 3, 4 and 5 legs, Overs + unders and Overs only.
**What the boards know.** Matchup rank and last 10 from earlier games only. Injury status as listed at that minute. Slip payouts are our estimate from Underdog's posted prices.
**Players who did not play** stay on the board like any other. If one is in a slip his leg is void and the slip pays as one leg shorter.

**Main question.** For each change where every old leg was still allowed (a pure choice): on the board that made the change, the average leg value (chance x payout / .5373) of the legs swapped in, minus the legs swapped out. Then the same with the RESULT in place of the chance. The same swap on the same board counts once, however many slip sizes made it.
**Pass.** Swaps with a 3%+ gain are "real" only if the result difference is above 0 with a 95% range, redrawing whole days, that stays above 0. Range includes 0 = not settled. Whole range under 0 = swapping hurts.
**Also reported, not pass or fail:** the same for near-ties (under 1%), small (1 to 3%), worse; why legs left; whether Underdog, the sportsbooks or both moved; how much of the gain is left on the next board and on the last board before the first game.
**Holding rules.** Start with Auto's slip 5 hours before the first game, keep it until a leg is not allowed or the gain passes 0, 1, 2, 3 or 5%. All are locked on the last board before the first game. Also: lock the 5 hour slip at once. Compare estimated return, slips won and money back.
**Checks.** All allowed legs on the last board: said against hit. Page value of every slip must equal chance x payout worked out apart from the page.
**Limits known now.** One month of one season. The feed does not say when Underdog took a line down, so a line stays up here until its game starts. Weather is not in it. NFL has about 12 days, too few to settle anything. The month was already used in other studies, but not for this question.
