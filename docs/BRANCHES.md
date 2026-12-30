# Branches
| Branch | Commit | Purpose |
|---|---|---|
| `main` | d009b9fd8a2727b5e618016df5fd0f348103eb53 | **Live.** Only the owner's yes changes it |
| `audit20-fixes` | b8189732ccdec80d9583256b039d44a5ff7dc36a | The fixes from Audits 20 to 22. Not live |
| `dev-claude` | this branch | Claude's work |
| `dev-chatgpt` | that branch | ChatGPT's work, put there from what it returns |
| `shadow` | a8ef02f407 | Frozen: NFL unders only shadow |
| `nba-shadow` | 02f6f69161 | Frozen: NBA shadow |
| `corrtest` | 89d120a5ce | Frozen: football overs correction |
| `movestudy` | 32c41e6c85 | Frozen: who moved |
| `altlines-trial` | fed9cc58e2 | Frozen: alternate line trial |
| `curves` | 3ca4e9754a | Finished: did not predict better |
| `step4-replay` | 4215dc75b9 | Finished: easier slips |
| `nfl-beta-dev` | e826ea0b55 | NFL Customize checks. Never merge |
| `history`, `alerts`, `live`, `past`, `nbapast`, others | moving | Locked data. Never delete, not in this kit |

Both dev branches start at the fixes commit and hold the same app code. They differ from it only by `kit/`, `docs/` and the missing live workflows.

## What stops a dev branch from touching production
1. **No jobs that could.** The refresh, page, news, live and alert jobs are deleted there. The one left has no secrets, read only access and no timer.
2. **GitHub runs timers only from `main`**, and the phones only load what `main`'s jobs publish.
3. **No keys.** Without them the app cannot ask PropLine, send an alert or open real history.
4. **`kit/offline.py`** blocks every connection that leaves the computer, also through a proxy. `check_safety.py` tries PropLine, GitHub and Apple's push service and fails if one answers.
5. **ChatGPT works on this ZIP**, not on GitHub, so it has no way to reach production.

**What is not enforced:** `main` has no GitHub lock. Claude pushes through the owner's own GitHub connection, so GitHub cannot tell the two apart, and approval of `main` is a rule Claude follows, not a lock. A lock that asks for approval would also stop the app's own monthly check-in commit unless that is exempted.
