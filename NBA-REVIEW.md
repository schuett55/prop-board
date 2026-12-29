# NBA review, Dec 29, 2026 (branch nba-review only, nothing live)
Run: nbacheck.py through this branch's nbapast.yml, pull=false. nba_opt.py is a copy of shadow.py.
- Underdog's month (196 games): overs 48.6 hit, needed 52.5, .93 (17,614); unders 51.5, 53.6, .96 (16,479). Unders worth .97 to 1.00: 55.2, needed 54.2, 1.02 [.95 to 1.08] (833).
- Season at stand-in prices: unders .97 to 1.00 56.2, needed 55.2 (2,733); 1.00 to 1.05 57.3, 55.2 (1,203). Overs .97 to 1.00 53.6, 55.1 (1,789).
- Form 0 to 10 of 10 worth +.5 points [-5.5 to 5.7], app adds 2.15. Matchup +.4 [-1.4 to 1.9], app adds 2.0. Rebounds matchup +3.3 [.7 to 5.5], Underdog +2.4 [-.5 to 5.6].
- Best 10 a day both sides: Underdog price only 56.4, both nudges 54.3 (280); season 55.6, 57.7 (1,488). Not settled.
- Board rules replay, 3 + 4 legs: Underdog 23 days unders 1.17 [.39 to 2.13], overs .60, both .97; season 30 days unders 1.16 [.89 to 1.40], overs .91, both 1.50.
- App's saved NBA slips: all overs. One player on up to 12 of 12 main slips Dec 28.
- Shared timer: redo() 25 minutes. An NBA scratch or line buzz 46 to 51 minutes before a 7:15 kickoff makes checks() miss its 40 minute board; shadow Core is then blocked. Fix after week 18: a separate timer for checks().
