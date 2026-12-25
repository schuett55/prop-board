# Pops & Props

NFL and NBA pick'em board that refreshes itself every hour from 8 AM to 9 PM Central. It runs on free services and uses no AI.

## Set it up once

1. Make a free account at github.com. Use a computer if you can.
2. Create a new repository. Name it anything, set it to Public, and turn on "Add a README file".
3. Click Add file, then Upload files. Upload index.html, run.py, engine.py, common.py and live.py, then commit.
4. Click Add file, then Create new file. For the name, type exactly: .github/workflows/refresh.yml
   Open refresh.yml from this folder in a text editor, copy all of it, paste it in, then commit. Do the same for .github/workflows/live.yml.
5. Go to Settings, then Secrets and variables, then Actions. Add two repository secrets:
   - PROPLINE_KEY: your free key from prop-line.com
   - BOARD_PASS: the passcode you and your family will use. At least 12 characters. Four random words works well.
6. Go to Settings, then Pages. Under Source, pick GitHub Actions.
7. Go to the Actions tab, pick Refresh board, then Run workflow. It takes a minute or two.
8. Your link is https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/ and is also shown on the finished run.

On each phone, open the link, type the passcode once, then add the page to the Home Screen.

## Using it

- Fresh lines right now: Actions, Refresh board, Run workflow. The GitHub phone app can do this too.
- Timed runs can start late, or now and then be skipped. The top of the board shows when its lines were pulled.
- Live now follows games by itself. Nobody needs to sign in to GitHub for it.
- Results are graded once the free box scores post, usually the next morning.

## Good to know

- The code is public. The odds, picks and history are locked with your passcode before they are saved.
- Never put the key or the passcode in a file. They go only in the two secrets.
- Keep the same BOARD_PASS. If you change it, old history will not open. Delete the "history" branch to start over.
- PropLine allows showing prices in your own page but not sharing its data in bulk, so keep the passcode in the family.
- If a run fails, open it in the Actions tab. The last lines say what went wrong.
- Adults only, small stakes. Most slips lose.
