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

## v0.6 verification

Linux x86-64, Blood 0.0.25 and Git 2.56.1. The v0.5 offline run passed
185 tests before development. The final type check and native build passed.

| Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Default suite | 172 | 0 | 22 |
| Full offline lab | 194 | 0 | 0 |
| Native lab including anonymous GitHub clone and fetch | 22 | 0 | 0 |

These runs overlap. Both lab runs verified all 785 protected files.
New tests exercised monotonic timers, coalescing, debounce, retry limits,
pausing, the final selection of startup options, settings migration,
cancellation and cross-window locking. Two disposable clones and a local
bare repository exercised download-only mode, an authorized commit and
push, clean fast-forward, a repeat with no empty commit, missing author
identity, refusal to publish earlier local commits, and preservation of
divergent edits. The application did not publish notes to GitHub.

### Window checks

Xvfb, software Vulkan and a synthetic single-note checkout were used for
desktop checks. A loopback proxy simulated connection refusal and a stalled
connection. The first retry reached the proxy after 10.185 seconds.
A note edit preempted stalled work and saved in 1.086 seconds. With only
shutdown and timer triggers active, no request reached the proxy before
the close event. The app exited normally after 4.188 seconds including
cancellation and cleanup. These are individual observations.

The table reports median resident memory over twelve samples taken every
half second after startup. The CPU column is total process CPU time during
the same six-second period. Download mode used a five-minute interval and
no startup request. The sample excluded all active Git work.

| Build and mode | RSS MiB | CPU seconds |
| --- | ---: | ---: |
| v0.5 off | 125.422 | 0.00 |
| v0.6 off | 125.410 | 0.01 |
| v0.6 download idle | 125.965 | 0.01 |

Idle download mode used about 0.56 MiB more than disabled v0.6 in this
sample. The executable grew from 5,949,136 to 5,973,712 bytes. Host and
renderer variability limit comparisons. These checks do not establish
a startup latency guarantee or bound peak memory during a transfer.

### Inactive command-line benchmarks

The following medians compare the original application with v0.6 using
the same paired method as v0.5. They exclude desktop startup, network
operations and the cost of creating recovery points.

| Notes | Index base ms | Index v0.6 ms | Search base ms | Search v0.6 ms | Peak base MiB | Peak v0.6 MiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.721 | 1.489 | 0.010 | 0.010 | 11.875 | 11.875 |
| 1000 | 5.255 | 5.205 | 0.202 | 0.207 | 11.875 | 12.080 |
| 5000 | 24.234 | 25.997 | 1.502 | 1.458 | 34.436 | 35.301 |
| 10000 | 59.760 | 54.857 | 3.736 | 3.922 | 63.459 | 64.260 |
| 25000 | 136.368 | 137.971 | 10.778 | 11.168 | 151.188 | 152.256 |
| 50000 | 270.512 | 288.512 | 22.638 | 23.272 | 297.918 | 298.867 |
| 100000 | 591.797 | 582.255 | 47.247 | 45.250 | 589.754 | 590.697 |

## v0.7 verification

Linux x86-64, Blood 0.0.25, Clang 19 and Git 2.56.1. The original
v0.6 checkout passed 194 tests before changes. Type checking and the
native build succeeded. The v0.7 executable was 6,055,632 bytes, compared
with 5,973,712 for v0.6 and 5,465,808 for the original application.

| Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Default suite | 176 | 0 | 24 |
| Full offline lab | 200 | 0 | 0 |
| Native lab with anonymous GitHub clone and fetch | 24 | 0 | 0 |

Both lab runs preserved 786 protected files. New checks cover malformed
listings, stale branch selection, private creation arguments and account
changes with a POSIX CLI double, import collisions and changed source
bytes, BV6 migration, device settings and the resulting Git subject.
These suites overlap. The network run uses the public fork only.

The native Xvfb smoke test displayed a 100-note window without Git on
PATH in 105 ms in one run. From an open synthetic vault, the wizard
listed two live branches, cloned `feature/github-sync` at `2069c27` and
opened the copy in manual mode awaiting confirmation. The imported note
matched the original byte for byte and remained untracked. HEAD stayed
unchanged. A single observation from button release to detection of
`src/main.blood` was 4.731 s under concurrent test load. This excludes
final checkout verification and depends on network conditions. A separate
Xvfb run selected the simulated CLI account, entered a new repository name,
typed the full owner and name, and reached the successful creation screen.
The isolated CLI double verified the request without contacting GitHub.

### Local index and search

Generated vaults, alternating original and v0.7 executables, one warm-up
and eight measured runs per build and size. Values are medians. CPU time
includes the whole benchmark process and peak RSS is reported in MiB.
Index and search run without the GitHub wizard or a background transfer.

| Notes | Index base ms | Index v0.7 ms | Search base ms | Search v0.7 ms | CPU base ms | CPU v0.7 ms | RSS base | RSS v0.7 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.254 | 1.228 | 0.010 | 0.010 | 5.227 | 4.805 | 11.875 | 11.875 |
| 1000 | 5.984 | 4.891 | 0.199 | 0.215 | 19.386 | 16.929 | 11.875 | 12.270 |
| 5000 | 22.645 | 23.592 | 1.494 | 1.489 | 76.091 | 79.861 | 34.395 | 35.697 |
| 10000 | 48.402 | 49.589 | 3.829 | 3.905 | 169.484 | 172.320 | 63.512 | 64.730 |
| 25000 | 137.062 | 139.265 | 11.713 | 11.590 | 434.729 | 451.679 | 151.213 | 152.533 |
| 50000 | 274.020 | 290.920 | 24.155 | 24.356 | 897.617 | 902.011 | 297.867 | 299.139 |
| 100000 | 687.026 | 670.013 | 48.525 | 47.699 | 2123.025 | 1974.150 | 589.816 | 590.889 |

At 50,000 notes the median index time increased by about 17 ms. At
100,000 it decreased by about 17 ms. These runs do not establish a
consistent speed change. Dedicated idle and incremental sync latency,
attachment cost, recovery storage and frame time under load were not
remeasured. Live private authentication, real GitHub repository creation
and app uploads, Obsidian, Windows and macOS remain unverified.

## v0.8 verification

Linux x86-64 with Blood 0.0.25, Clang 19 and Git 2.56.1. Before the
changes, v0.7 passed all 200 offline tests. Type checking and the Linux
build succeeded. The measured v0.8 executable was 6,076,112 bytes, up
20,480 bytes from v0.7. A 100-note Xvfb smoke run with Git absent from
PATH showed a window after 109 ms.

| Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Default suite | 179 | 0 | 25 |
| Full offline lab | 204 | 0 | 0 |
| Native lab with anonymous public GitHub clone and fetch | 25 | 0 | 0 |

The suites overlap. Both lab runs verified 831 protected files. New
coverage includes separate media consent, BV7 migration, case-only
transitions, device names, active filters, tracked settings and plugin
metadata, binary recovery and custom upstreams. A native panel exercise
verified the settings review, a proposed PDF change, confirmation and
persisted opt-in. HEAD and the protected workspace stayed unchanged.

### Desktop exchange

In a separate Linux test, Obsidian Desktop 1.16.2 and Obsidian Git
2.45.0 shared a disposable local bare remote with the BloodVault editor
and provider test harness. The official release archives were checked
against the published SHA-256 digests. The plugin operated on a
synthetic vault only. The clients used separate clones and alternated
writes to the same note on `cloud/notes/índice`.

Obsidian Git committed and pushed the first edit. BloodVault fetched,
applied, loaded, edited, saved, committed and published the reply. The
plugin pulled it, Obsidian read the updated note and a second Obsidian
edit returned to BloodVault. All tips matched after four linear commits.
Both checkouts passed `git fsck --full`. The PNG, PDF, tracked app
settings, ignore and attributes files matched the initial bytes.
Frontmatter, tag, wikilink, relative link and embed survived the exchange.

The last Obsidian append left seven CRLF sequences and one lone LF on
disk. The BloodVault checkout had eight CRLF sequences under
`*.md text eol=crlf`. Both normalized to the identical Git blob.
This demonstrates content preservation under that rule. Byte equality
between working copies with mixed endings is not guaranteed.

### Local transfer sample

One instrumented run used a tiny synthetic fixture and a local bare
remote. The incremental change included one Markdown file and three
256-byte binary payloads (PNG, PDF and MP3 paths). These elapsed times
include subprocess costs and say little about large files or network delay.

| Operation | ms |
| --- | ---: |
| Two local clones including identity and ignored-file setup | 45.409 |
| Fetch and preview without changes | 22.255 |
| Four-path preview | 23.498 |
| Local commit including verified backup | 92.614 |
| Publication and verification | 84.046 |
| Preview with cached upstream and application including backup | 138.489 |

The incoming recovery point reported 980 bytes including its index copy.
Large attachment throughput and frame latency under load remain unmeasured.

### Index and search

One warm-up followed by eight measurements per build and vault size,
alternating the original application and v0.8. The table shows medians
with Git Sync inactive. CPU is process time and peak RSS is in MiB.

| Notes | Index base ms | Index v0.8 ms | Search base ms | Search v0.8 ms | CPU base ms | CPU v0.8 ms | RSS base | RSS v0.8 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.226 | 1.088 | 0.009 | 0.011 | 4.632 | 5.527 | 11.875 | 11.875 |
| 1000 | 4.858 | 5.290 | 0.215 | 0.187 | 15.540 | 17.751 | 11.875 | 12.293 |
| 5000 | 21.671 | 21.604 | 1.206 | 1.247 | 71.407 | 69.844 | 34.381 | 35.713 |
| 10000 | 42.162 | 40.964 | 3.164 | 3.346 | 138.228 | 137.813 | 63.410 | 64.684 |
| 25000 | 109.187 | 113.121 | 9.991 | 10.219 | 357.245 | 394.331 | 151.182 | 152.600 |
| 50000 | 237.396 | 253.573 | 22.493 | 22.653 | 751.870 | 792.837 | 297.920 | 299.172 |
| 100000 | 547.356 | 594.034 | 47.335 | 46.410 | 1623.198 | 1640.302 | 589.785 | 591.074 |

At 100,000 notes the median index time increased by 46.678 ms (8.5%),
search decreased by 0.925 ms and peak RSS increased by 1.289 MiB.
Repeat under controlled load before attributing the change to Git Sync.

### Platform limits

Blood emitted LLVM IR for `x86_64-pc-windows-msvc` and
`aarch64-apple-darwin`. This checks target code generation only.
Native linking and execution on Windows and macOS, cross-OS pairs,
Android, simultaneous writers, private GitHub authentication and app
uploads to GitHub remain unverified. See the [desktop procedure](git-sync-obsidian.md).
