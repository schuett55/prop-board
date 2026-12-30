# One sided prices and matched curves. Written Dec 29, 2026, 10:35 PM, BEFORE any result was looked at. Research only, nothing live, Version 4 payout rules untouched
Saved games, full game player numbers, no touchdowns. A player who did not play is left out. Football 2025 and 2026 (2024 shown, has few), basketball this season in two halves. Oct 4, 2026 is left out (prices saved after kickoff). NFL and NBA are judged apart.

THREE KINDS OF LINE, one label each, used everywhere from now on
 standard   Underdog's own number for that bet (one per bet)
 1x         a STANDARD line whose multiplier is exactly 1.00 on both sides. Other standard lines are "standard, not 1x"
 alternate  any other number for that bet. An alternate is never 1x or standard, whatever a feed calls it
 The number the app opens on is a fourth, separate note. Old closing lines from sportsbooks have none of these labels.

TEST 1, one sided prices ("10+ points"): chance = middle of 3+ different books, each cut by 8% (BetMGM 12.5%), the way it is done now. Said against hit in bands; 70 to 80 and 80 to 90 decide.
 PASS for a sport: in BOTH bands and BOTH halves (football 2025, 2026): 300+ numbers on 15+ days, miss of 2.0 points or less, and 0 inside the range from redrawing whole days. Fewer numbers: TOO FEW.
 Also tried, one change only: power cut, chance = price^k, one k per sport, fitted on the first half, judged on the second. Better only if its squared error is lower with the whole range under 0.
TEST 2, matched curves. Now: middle of whatever books post that number. New: center number c = the number most books post both ways; the middle chance there; then each book is compared ONLY WITH ITSELF, how far its chance moves from c to n on the log odds scale, and the middle move of 3+ books is added. A book with no price at c but one on each side of it is read between them. Two sided and cut one sided prices of one book may be joined. Last step: numbers put in order (pooled where they run backwards).
 Judged on the very same numbers both ways can price, not c itself. PASS for a sport: no backwards steps left, and lower log loss with the whole day range under 0 in BOTH halves. Also shown: the same against the now-way plus ordering alone, so we know which part helps.
