# Git Sync Linux measurements

## v0.1 baseline

Compared BloodVault 0.6.0 at `a2123c6` with the lab at `b9e3c4a` on
Debian 13 x86-64, four CPU equivalents and a 16 GiB memory limit.
The build used Blood 0.0.25, Clang 19.1.7 and wgpu-native v29.0.1.1.
The lab used Git 2.56.1.

The unmodified suite passed 150 tests. With the lab present, the default
suite passed 153 tests and skipped four opt-in tests. The full lab run
passed 157 with zero skips. All 189 fixture files matched after the probe.
Both builds displayed the generated 100-note vault under Xvfb with software
Vulkan. Git was absent from the app's PATH during the second smoke test.

Both executables were 5,465,808 bytes and matched byte for byte. SHA-256
was `5e3ff50f4262c9ed4808fc998474366d38f11f07526f8714e815dd6dc779c331`
in this environment. The app has no call site for the probe. Differences
below reflect run-to-run variation. These results cannot establish the
cost of active synchronization.

## Method

Generate each fresh synthetic vault with `bench/generate_vault.py` using
seed 20261228. For each size, run each executable once to warm the cache,
then eight times each, alternating which executable goes first. Use
`bloodvault --bench FOLDER garden`. Report the median internal index time,
the median of per-process median search times (five queries per process)
and the median child high-water RSS reported by Linux wait4 in MiB.
Small RSS readings may include the Python launcher footprint at fork.
These are CLI runs. They exclude a graphical session, network and Git.

| Notes | Index base ms | Index lab ms | Search base ms | Search lab ms | Peak base MiB | Peak lab MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.137 | 1.150 | 0.010 | 0.010 | 11.9 | 11.9 |
| 1000 | 4.288 | 4.284 | 0.174 | 0.185 | 11.9 | 11.9 |
| 5000 | 20.660 | 21.927 | 1.137 | 1.161 | 35.2 | 35.3 |
| 10000 | 42.908 | 45.014 | 3.514 | 3.419 | 64.1 | 64.1 |
| 25000 | 107.822 | 109.568 | 10.219 | 10.135 | 151.9 | 151.9 |
| 50000 | 252.122 | 236.630 | 22.695 | 22.159 | 298.7 | 298.5 |
| 100000 | 514.623 | 515.423 | 44.454 | 43.119 | 590.6 | 590.4 |

## v0.2 verification

Repeated on the same Linux toolchain with Git 2.56.1 and Blood 0.0.25.
The starting revision was `4be2666`. The tested provider was `75574c7`.
The editor still reports BloodVault 0.6.0.

| Check | Result |
| --- | --- |
| Full lab before changes | 157 passed, 0 failed, 0 skipped |
| Blood check and native build | Both passed |
| Default suite after changes | 157 passed, 0 failed, 8 opt-in skips |
| Full offline lab after changes | 165 passed, 0 failed, 0 skipped |
| Native lab with optional GitHub check | 8 passed, 0 failed, 0 skipped |
| Xvfb, software Vulkan, Git absent from PATH | Opened and rendered the generated 100-note vault |

The [harness](../tools/sync_lab.py) compared the paths and SHA-256 digests
of 436 protected files before and after each final lab run. All matched.
Only the designated download clone's object directory, upstream ref and
its reflog were excluded. Tests checked that the tracking ref advanced to
the expected tip, HEAD stayed fixed, a second fetch was a no-op and a
backward history was rejected. Staged changes, unsafe config, a busy
lock and an interrupted merge were tested separately.

The online case cloned the public fork and checked a matching upstream
over anonymous HTTPS. Actual object transfer to advance a tracking ref
was exercised with the local bare remote. No private credentials, real
SSH exchange, Windows, macOS, live Obsidian session or destructive recovery
were tested. The smoke check did not exercise every editor interaction.

The new binary matched the original byte for byte, including size and
SHA-256 shown above. Using the same paired method, the following medians
measure the editor CLI with the provider inactive. Variation between the
identical executables cannot be attributed to the provider. Active scan,
authentication and network costs remain unmeasured.

| Notes | Index base ms | Index v0.2 ms | Search base ms | Search v0.2 ms | Peak base MiB | Peak v0.2 MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.235 | 1.320 | 0.010 | 0.009 | 11.9 | 11.9 |
| 1000 | 5.133 | 5.348 | 0.223 | 0.245 | 11.9 | 11.9 |
| 5000 | 25.522 | 24.103 | 1.395 | 1.524 | 34.7 | 35.1 |
| 10000 | 42.715 | 48.288 | 3.208 | 3.198 | 63.7 | 64.2 |
| 25000 | 113.260 | 115.181 | 9.912 | 10.377 | 151.6 | 151.8 |
| 50000 | 243.464 | 238.973 | 22.203 | 21.341 | 298.2 | 298.4 |
| 100000 | 549.977 | 526.951 | 45.718 | 44.665 | 589.9 | 590.5 |

## v0.3 verification

The full lab at `1e003ee` passed 165 tests before implementation.
At `ace3861` the same Linux toolchain passed the following checks.

| Check | Observed result |
| --- | --- |
| Blood check and native build | Both passed |
| Default suite | 158 passed, 0 failed, 14 opt-in skips |
| Full offline lab | 172 passed, 0 failed, 0 skipped |
| Native lab with optional public HTTPS clone and fetch | 14 passed, 0 failed, 0 skipped |
| Render under Xvfb and software Vulkan without Git in PATH | Opened the 100-note vault |

These suites overlap. The [integration tests](../src/sync_manual_tests.blood)
exercise autosave, editor refresh, a move with CRLF preservation, a local
commit with literal paths and an attachment, a fast-forward, an idempotent
retry, and failures including stale plans, ignored file collisions,
protected remote settings, missing identity, unavailable backup storage,
pre-existing staging, held tabs and divergent commits. Publication guards
and the argument vector were checked without executing a push.

The [harness](../tools/sync_lab.py) verified 713 protected paths and
SHA-256 digests in both final lab runs. The download fixture permits
objects, the tracking ref and its log to change. The incoming fixture
permits one note, branch, index, ORIG_HEAD and related reflogs to change.
The racing fixture permits one late edit. The harness checks the resulting
bytes of both notes separately. Native tests also use disposable temporary
clones outside that count. No personal notes or user credentials were used.

The original and v0.3 binaries matched byte for byte with the size and
SHA-256 above. The following medians repeat the paired method with the
provider inactive. Differences are run-to-run noise. These figures do
not measure active backup, Git operations or network throughput.

| Notes | Index base ms | Index v0.3 ms | Search base ms | Search v0.3 ms | Peak base MiB | Peak v0.3 MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.171 | 1.147 | 0.010 | 0.010 | 11.9 | 11.9 |
| 1000 | 5.277 | 5.181 | 0.208 | 0.222 | 11.9 | 11.9 |
| 5000 | 25.274 | 24.431 | 1.548 | 1.555 | 34.8 | 35.1 |
| 10000 | 46.810 | 49.891 | 3.954 | 3.795 | 63.6 | 64.0 |
| 25000 | 124.497 | 120.320 | 10.719 | 10.659 | 151.5 | 151.7 |
| 50000 | 300.063 | 273.122 | 22.604 | 21.712 | 298.2 | 298.4 |
| 100000 | 558.917 | 518.438 | 43.088 | 44.754 | 590.0 | 590.4 |

## v0.4 verification

The initial full lab at `23ff7b6` passed 172 tests. The following checks
were run after the changes at `cc26f13` using Blood 0.0.25 and Git 2.56.1
on the same Linux toolchain.

| Check | Result |
| --- | --- |
| Blood type check and native build | Both passed |
| Default suite | 158 passed, 0 failed, 20 opt-in skips |
| Full offline lab | 178 passed, 0 failed, 0 skipped |
| Native lab with public HTTPS clone and fetch | 20 passed, 0 failed, 0 skipped |
| Xvfb and software Vulkan with Git absent from PATH | Rendered the 100-note vault |

The runs overlap. In both final lab runs the harness compared 785 protected
paths and SHA-256 digests. All matched. In addition to the v0.3 exceptions
the dedicated resolution clone can change its Git objects, current branch,
index, ORIG_HEAD, related reflogs and five reviewed files. The harness
checks the resulting deletion, manual CRLF text, both renamed paths and
copies of the remote binary and text. Native tests verify the two parents,
the preserved base, both tips, draft bytes and the clean final status.

Tests reconstructed persisted interruption states before and after a ref
update and halfway through a file restore. They verified rejection of a
foreign lock, a third version, stale decisions and a corrupted draft.
They exercised an unavailable backup destination, cancellation and
retention with protected points. No physical power loss, actual full
device, simultaneous hostile writer, private authentication, mobile
client, Windows, macOS or live Obsidian session was tested. No push ran.

The application binary again matched the original byte for byte. These
paired medians use the same method as the baseline. They measure the
inactive provider only. The variation between identical binaries does
not estimate the cost of snapshots, conflict review or active recovery.

| Notes | Index base ms | Index v0.4 ms | Search base ms | Search v0.4 ms | Peak base MiB | Peak v0.4 MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.231 | 1.171 | 0.010 | 0.009 | 11.9 | 11.9 |
| 1000 | 5.658 | 5.780 | 0.209 | 0.188 | 11.9 | 11.9 |
| 5000 | 24.663 | 24.277 | 1.499 | 1.467 | 34.6 | 35.0 |
| 10000 | 65.668 | 54.274 | 4.025 | 3.774 | 63.4 | 64.1 |
| 25000 | 130.744 | 121.968 | 10.921 | 10.783 | 151.3 | 151.9 |
| 50000 | 275.068 | 279.610 | 22.850 | 22.435 | 297.9 | 298.4 |
| 100000 | 628.058 | 630.970 | 46.527 | 46.918 | 589.9 | 590.4 |

## v0.5 verification

The native integration was checked on Linux x86-64 with Blood 0.0.25,
Clang 19 and Git 2.56.1. The previous full lab passed 178 tests before
these changes. The check and native build both passed.

| Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Default suite | 164 | 0 | 21 |
| Full offline lab | 185 | 0 | 0 |
| Native lab with anonymous public HTTPS clone and fetch | 21 | 0 | 0 |

The suites overlap. Both lab runs rechecked all 785 protected files.
New tests cover the native status button, shortcut and palette, modal
input, pause, vault binding, preference round trips, environment filtering,
missing Git, a draft checkpoint, offline commit review, refusal of a
mismatched publication ID and tab/index refresh. No push ran.

Xvfb and software Vulkan rendered the generated 100-note vault without
Git on PATH. In separate disposable checkouts, simulated keyboard and mouse
events opened settings and the palette, reviewed and created one local
commit, then restored an externally changed file. The restored bytes matched
and the history stayed at two commits. A separate editor test typed into
an open note, started local review before idle save and verified the saved
draft and previous bytes separately. HEAD stayed unchanged at preview.

The application now links the provider. The binary grew from 5,465,808 to
5,949,136 bytes. These are paired median CLI measurements with the provider
inactive, one warm-up and eight measured runs per build, alternating order.
They exclude window rendering, live Git, recovery copies and active sync.

| Notes | Index base ms | Index v0.5 ms | Search base ms | Search v0.5 ms | Peak base MiB | Peak v0.5 MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.145 | 1.127 | 0.009 | 0.010 | 11.875 | 11.875 |
| 1000 | 5.162 | 5.627 | 0.223 | 0.271 | 11.875 | 12.273 |
| 5000 | 25.067 | 25.923 | 1.517 | 1.497 | 34.428 | 35.523 |
| 10000 | 54.497 | 51.597 | 3.783 | 3.897 | 63.385 | 64.641 |
| 25000 | 148.473 | 128.042 | 11.480 | 10.773 | 151.227 | 152.279 |
| 50000 | 283.107 | 319.987 | 23.485 | 23.131 | 297.877 | 299.031 |
| 100000 | 635.754 | 590.554 | 46.503 | 46.988 | 589.777 | 590.861 |

At 50,000 notes a separate repeat with 16 measured runs per build
produced index medians of 297.305 ms and 298.974 ms, respectively.
The larger initial difference did not recur at the same scale. Results
vary with the host. They do not establish a performance guarantee.

Private credentials, remote writes, live Obsidian interaction, Windows
and macOS remain unverified. The native panel and storage are experimental.
