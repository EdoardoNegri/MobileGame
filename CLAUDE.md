# Emberpack

Mobile game. The user plays it on their Android phone and sends refinements. Every refinement ends with the new version already on their phone, so they only have to open it.

## Every change

1. Edit `game/src.html` (the whole game: styles, art, data, logic). Never edit `Emberpack.html` or `dist/`, they are built.
2. Run `game/release.sh "<what changed>"`. It bumps the version, builds, smoke-tests, signs the release APK and, if a phone is connected over adb, installs and opens it there. It also commits and pushes `v<N>: <what changed>`, so any version can be brought back: find it with `git log --oneline`, run `git checkout <commit> -- src.html`, then release again. Tags stay local, GitHub refuses them from here. If it fails, fix it and rerun. Don't ship a failed build.
3. Check the script printed `pushed`. The installed app reads `VERSION` and `dist/index.html` from the public GitHub repo EdoardoNegri/MobileGame each time it opens, so pushing is what updates the phone. If the push failed, fix it before notifying.
4. Update the live copy: `mcp__claude-artifacts__publish_files`
   - slug `dba2e05f-5c15-4138-bfc8-748437238f8e`
   - file `/home/claude/game/dist/index.html` as `index.html`, label `v<VERSION>`
   - base_version from the last publish, or `get_artifact` if unknown
   - call `list_files` first only if this conversation hasn't published yet
   - Same slug always. A new artifact would break the user's link and lose their progress.
5. Send a `PushNotification`: `Emberpack v<VERSION> is ready: <what changed>`.
6. Reply with one line: the version and what changed.

## Rules

- Always a release, never a debug build or a mockup.
- Give the user only the update: no files, code, screenshots, plans, options or recap. Send `Emberpack.apk` only if they ask for it.
- Don't ask before shipping. Pick the sensible reading, ship it, and let them react. Ask only if a change would wipe their progress.
- Do speak up if something failed or didn't reach the phone. Never say it is updated when it isn't.
- Several requests in one message are one release.
- Keep the save key `emberpack1` and its fields readable, so progress survives updates. Convert old saves if the format changes.
- Send a new APK only if `loader.html`, `apk.py` or the icon changed. Everything in `src.html` arrives by itself.
- `game/` is the root of the GitHub repo. In a fresh clone the paths have no `game/` prefix, and the signing key is not there (it is kept out on purpose).
- Keep `game/key.pem` and `game/cert.pem`. Android refuses an update signed with another key. Never publish or send them.
- Look at a screenshot only for visual changes. For balance changes, run `python3 t.py sim` (about 1 in 5 wins for a new player, about 3 in 5 with full camp).

## Where things are in src.html

- `IMG`: sprites. `KIN`: companions. `PAS`: in-run upgrades. `PERK`: camp upgrades. `ET`: enemies.
- `step(dt)`: game logic and spawning. `stag()`: boss. `hpMul()`: difficulty curve. `draw()`: rendering.
- `NIGHT`: seconds until the boss. `sfx()` and `music()`: sound.
- Everything must work offline, with no external files. The version shows on the title screen.
