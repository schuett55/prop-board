#!/usr/bin/env bash
# Puts a tested commit on main, only after both backups are on GitHub. Run as a file: bash dev/ship.sh COMMIT EXPECTED_MAIN [REMOTE]
# "set -e" typed into Claude's shell does nothing (found Dec 30, 2026), so every step here says what happens when it fails.
stop(){ echo "STOPPED, main not touched: $*"; exit 1; }
NEW=$(git rev-parse --verify "$1^{commit}" 2>/dev/null) || stop "no such commit"; OLD=$2; O=${3:-origin}; at(){ git ls-remote "$O" "refs/heads/$1" | cut -f1; }
[ -n "$OLD" ] && [ "$(at main)" = "$OLD" ] || stop "main is not where you think"
git merge-base --is-ancestor "$OLD" "$NEW" || stop "the new commit does not sit on main"
H=$(at history); [ -n "$H" ] || stop "no history branch"; git fetch -q "$O" "$H" || stop "history not read"
B=keep-history-before-${NEW:0:7}; C=rollback-code-${OLD:0:7}
git push -q "$O" "$H:refs/heads/$B" "$OLD:refs/heads/$C" 2>/dev/null; [ "$(at "$B")" = "$H" ] || stop "history backup is not there"; [ "$(at "$C")" = "$OLD" ] || stop "code backup is not there"
echo "BACKUPS CONFIRMED $B $C"; [ -z "$DRY" ] || { echo "dry run, stopping here"; exit 0; }
git push -q "$O" "$NEW:refs/heads/main" || stop "push refused"; [ "$(at main)" = "$NEW" ] || { echo "main is not the new commit, look at it"; exit 1; }
echo "RELEASED $NEW $(date -u +%FT%TZ). Now start refresh.yml or page.yml, and the watchers if their code changed"
