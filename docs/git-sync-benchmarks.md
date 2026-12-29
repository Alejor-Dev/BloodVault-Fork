# Git Sync v0.1 Linux baseline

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
