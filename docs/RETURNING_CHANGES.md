# How ChatGPT returns a change
1. Work on a copy of this kit. One change at a time, the smallest that does the job.
2. Add a test that fails before and passes after.
3. Run `python kit/run_all.py`. Report its last line, the TESTED FILES line, and anything you could not run.
4. Return a ZIP with only changed and new files in their folders, plus `CHANGE.md`:
   - the starting commit from MANIFEST.json, and the files touched
   - what was wrong, what changed, how it was tested
   - does it change Auto, a chance, a payout, an alert or saved history? If yes, say so at the top: it needs its own test and the owner's yes
5. Claude puts it on `dev-chatgpt`, runs the same tests there plus Safari and the real board, and reports the result with the commit ID. Claude does not rewrite it quietly: any edit is listed.
6. The owner approves or not.

**Leave alone:** frozen experiments, `history`, saved results, the alternate line payout rules. **Do not add:** keys, real odds, real people's details, new paid services.
Files marked `redacted` in MANIFEST.json have the GitHub name replaced by OWNER or a private detail removed. Leave those spots as they are.
