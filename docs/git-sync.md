# Git Sync v0.1 developer lab

The native probe reads the current branch, its remote-tracking ref and the
number of commits unique to each side. It only runs in tests. The app has no
sync controls, network activity or Git requirement from this experiment.

## Reproduce the checks

Use the [BloodVault build instructions](../README.md#build) and Blood 0.0.25.
The [Linux workflow](../.github/workflows/ports.yml) lists the native headers,
Clang and wgpu configuration. The optional lab also uses Git and Python 3
(standard library only). Use a recent Git with `--no-lazy-fetch` support.

From the project root, run these commands in a development environment with
the required libraries available to both the build and test executables.

```sh
blood pkg fetch
blood check
blood build -o dist/bloodvault
blood test src
python3 tools/sync_lab.py
python3 tools/sync_lab.py --full
```

The ordinary suite skips four lab tests. The Python harness runs those tests
in native mode, or runs the whole suite with the fixtures available when
given `--full`. It disables the Blood verdict cache. It accepts no vault URL
or path. Do not set the internal `BV_SYNC_*` variables yourself.

## What runs

[The harness](../tools/sync_lab.py) creates a temporary seed, a bare repository
and three independent clones. Setup uses local file transport only, a
synthetic identity and isolated Git configuration. All clones track
`cloud/notes/índice`. Setup finishes before the first integrity snapshot.

| Clone | Ahead | Behind | Fixture |
| --- | ---: | ---: | --- |
| A | 1 | 0 | Fast-forwarded during setup, then edited locally |
| B | 0 | 1 | Staged and unstaged versions of one note, plus an ignored file |
| C | 1 | 1 | Concurrent edits to the same note |

[Blood tests](../src/sync_git_tests.blood) run [the probe](../src/sync_git.blood)
on a scoped worker and return its result via a bounded channel. The test
joins this worker. No UI event loop participates. The tests also read B with
BloodVault's disk and index code. The harness compares relative paths and
SHA-256 digests of all regular files, including Git metadata, before and
after testing. It removes the temporary directory on exit.

## Boundaries

* The caller supplies an absolute trusted Git executable and an ordinary
  disposable checkout. Git receives fixed arguments and a replacement
  environment. The subprocess has no terminal input. Its stderr is discarded.
* The probe accepts up to 16 KiB of UTF-8 stdout per command. It requests
  termination on overflow, cancellation or a five-second command deadline.
  Tests use controlled children for timeouts, invalid bytes, noisy stderr,
  nonzero exit and cancellation after a startup signal.
* The two read operations use local refs and may observe different instants.
  The upstream can be stale. Counts say nothing about uncommitted files,
  remote availability or merge safety. A divergent history is not proof
  of a content conflict.
* This is limited to trusted test repositories. The probe does not audit the
  full Git configuration, nested repositories, external filters, worktree
  changes or concurrent writers. Never use this result to authorize writes.
* The next stage needs configuration and path validation, repository operation
  detection, staged and unstaged status, and authentication diagnostics.
  Backups, unsaved-buffer protection and recovery must precede remote updates
  to a live vault.

See the [Linux measurements](git-sync-benchmarks.md) for the build and test results.
