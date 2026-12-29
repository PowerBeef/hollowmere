# Working on Hollowmere

**All work happens on `main`.** No feature branches and no pull requests: commit to `main` and push.

1. Start from the newest version: `git pull --ff-only`.
2. Make one change per commit. Each commit builds and passes the checks on its own, so any of them can be undone alone.
3. Before pushing code, run `make all test-rom harness harness-nba` and `python3 engine/tools/check.py --quick` (about 15 minutes). A change to documentation alone needs neither.
4. After the push, GitHub runs the same checks and the acceptance scripts on `main`. If they fail, repairing `main` comes before any other work. The same goes for the nightly run, which plays every chapter at random.
5. To undo something, `git revert` its commit. Never force-push `main` or rewrite its history.

**Releases.** Pushing a new `GAME_VERSION` (`game/src/game.h`) to `main` publishes a public release. Change it only when the owner asks for one, and follow "Cutting a release" in [docs/TOOLS.md](docs/TOOLS.md).

**Where to read on:** [docs/ENGINE.md](docs/ENGINE.md) explains the engine, [docs/TOOLS.md](docs/TOOLS.md) the tools and checks, [docs/MAKING_A_GAME.md](docs/MAKING_A_GAME.md) the game's content.
