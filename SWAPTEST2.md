# Five follow ups from the outside review (written before looking, Dec 30, 2026)
Saved data only, no odds requests, cannot reach the app. Auto is not changed by any result here.

**1. Missing stats.** `swaptest.py` scored "played, no stat listed" as 0. Now every result comes from the live app's own rule (93003bd): a number, did not play, or not known. A slip with a not known leg is left out whole. Count every line that changes.
**2. Football notes.** The old notes used Underdog's CLOSING line, hours after the board. Known fault. Now they are worked out from the line on the board and games before that day only. Count how many differ. Football picks are compared again: every different leg once, said against hit.
**3. Same game or not.** Every simulated return is shown apart for slips with all different games and slips where two legs share one. Same-game payouts here are the full price, which Underdog often cuts, so those returns are too high by an unknown amount. Judge on different games only.
**4. Four ways to build a slip**, same board, same allowed legs, same rules (`fits` on the page), the live page's code:
   A = Auto now (one leg at a time, matchup and form points). B = Auto without those points. C = best whole slip with them. D = best whole slip without them, which is the highest estimated return the rules allow.
   Points taken out in B and D: matchup, NBA form, tough run defense, cold receiver. Those rules still decide which legs are allowed, so all four choose from the same list. Overs only keeps its price correction.
   Boards: the last one before the first game is the main one. All boards before the first game, averaged within the day, is the second look.
   Measure: average leg value by result (won x payout / .5373), whole days redrawn. Also slips won and money back. Nothing here can pass: this month has been used already. It only says what to expect.
**5. New days.** Rule set now, before any new day: `newdays.py`, NBA, days from Dec 31, 2026 on, the app's own saved lines (no requests), arms A to D, full-game player lines, different games only.
   MAIN QUESTION: does D's average leg value by result beat A's? Read ONCE, at 60 NBA days with games. Pass = 95% range by day above 0. Until then only the count of days is printed, no results.
   Football: same log, never judged before 30 days. No arm, rule or number changes on the way. A change means a new start date.
