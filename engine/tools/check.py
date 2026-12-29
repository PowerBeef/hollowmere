#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The whole test suite: check.py [OUTDIR] [--quick] [--only step,step]
Runs every check the repository has, one after another, and exits 1 if any
fails. `make check` builds both ROMs and the harness first and then runs this.
Output of each step goes to OUTDIR (default build/check)/<step>.log.

Steps that need no emulator: limits (the asset tools refuse content over the
engine's limits: contentcheck.py, run with assertions off), cache (the asset
cache survives a broken entry), the level audit, text, the LZ77 packer, release (the lists of a release's extra
files), host (the engine's pure functions, compiled for
this machine) and asm (its assembly routines, in a CPU emulator).
Steps in the emulator: selftest (the tools themselves), boot (the release
ROM), playthrough, regress, sweep (undrawn pixels over the levels; --quick
samples every 12th view), fps, budget (the cycles each benchmark view costs),
stack, saves, figures (what the documents say about speed, stack and size),
soak (random play in every level; --quick plays an eighth as long)."""
import argparse
import os
import subprocess
import sys
import time
import paths


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('out', nargs='?', default=os.path.join(paths.ROOT, 'build', 'check'))
    parser.add_argument('--only')
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--allow-skip', action='store_true')
    args = parser.parse_args()
    out = os.path.abspath(args.out)
    quick = args.quick
    only = None if args.only is None else set(args.only.split(','))
    os.makedirs(out, exist_ok=True)
    T, G = paths.TOOLS, paths.TESTS
    py = sys.executable
    def debug_commands():
        # the debug commands the sweep drives (teleport, load level, freeze): a game's test ROM may not have them
        try:
            import harness
            return None if 'g_debugCmd' in harness.symbols() else "this game's test ROM has no debug commands (docs/TOOLS.md)"
        except Exception as e:
            return str(e)

    def has(path):
        return lambda: None if os.path.exists(path) else f"this game has no {os.path.relpath(path, paths.ROOT)}"

    def both():
        return None if os.path.exists(paths.HARNESSES['nba']) else "they are taken in both emulators (make harness-nba)"

    def unicorn():
        import importlib.util
        return None if importlib.util.find_spec('unicorn') else "it needs a CPU emulator (pip install -r requirements-optional.txt)"
    # (name, command, what the step needs of the game: functions returning None or why it cannot run)
    steps = [
        ('limits', [py, '-O', f"{T}/contentcheck.py"], []),
        ('cache', [py, f"{T}/cachecheck.py"], []),
        ('audit', [py, f"{T}/audit.py"], []),
        ('text', [py, f"{T}/textcheck.py"], []),
        ('lz77', [py, f"{T}/lz77.py"], []),
        ('release', [py, f"{T}/releasefiles.py", '--check'], []),
        ('host', [py, f"{T}/hostcheck.py", f"{out}/host"], []),
        ('asm', [py, f"{T}/asmtest.py"], [unicorn]),
        ('selftest', [py, f"{T}/selftest.py", f"{out}/selftest"], []),
        ('boot', [py, f"{T}/bootcheck.py", f"{out}/boot"], []),
        ('playthrough', [py, f"{G}/playtest.py", f"{out}/playthrough"], [has(f"{G}/playtest.py")]),
        ('regress', [py, f"{T}/regress.py", f"{out}/regress"], [has(f"{G}/regress")]),
        ('sweep', [py, f"{T}/sweep.py", f"{out}/sweep"] + (['--every', '12'] if quick else []), [debug_commands]),
        ('fps', [py, f"{T}/fps.py", f"{out}/fps"], [has(f"{G}/views.py")]),
        ('budget', [py, f"{T}/bench.py", f"{out}/budget", '--budget'], [has(f"{G}/budget.json")]),
        ('stack', [py, f"{T}/stackcheck.py", f"{out}/stack"], []),
        ('saves', [py, f"{G}/savecheck.py", f"{out}/saves"], [has(f"{G}/savecheck.py")]),
        ('figures', [py, f"{T}/figures.py", f"{out}/figures"], [has(f"{G}/FIGURES.md"), both]),
        ('soak', [py, f"{T}/soak.py", f"{out}/soak"] + (['--frames', '6000'] if quick else []), [debug_commands]),
    ]
    if only is not None:
        unknown = only - {step[0] for step in steps}
        if unknown:
            parser.error(f"unknown steps {sorted(unknown)}")
    executed = 0
    failed = []
    for name, cmd, needs in steps:
        if only and name not in only:
            continue
        why = next((w for w in (n() for n in needs) if w), None)
        if why:
            if only and not args.allow_skip:
                failed.append(name)
            print(f"  skip  {name}: {why}")
            continue
        executed += 1
        t0 = time.time()
        log = os.path.join(out, name + '.log')
        with open(log, 'w') as f:
            code = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
        tail = open(log).read().strip().split('\n')[-1][:100]
        print(f"  {'pass' if code == 0 else 'FAIL'}  {name:12s} {time.time() - t0:6.1f} s   {tail}")
        sys.stdout.flush()
        if code:
            failed.append(name)
    if not executed:
        print("check: no checks executed", file=sys.stderr)
        return 1
    print(f"check: {executed} checks executed")
    if failed:
        print(f"check: FAILED: {', '.join(failed)} (logs in {os.path.relpath(out)})")
        return 1
    print("check: all passed")
    return 0


if __name__ == '__main__':
    sys.exit(main())
