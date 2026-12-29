# Git Sync v0.2 diagnostics

The [lab](git-sync.md) returns typed failures. Keep local work intact and
inspect the cause before retrying. Never paste secrets or raw Git traces
into reports. Network classifications are best-effort matches against
English Git diagnostics. A hidden private repository can look missing.

| Problem | What to check |
| --- | --- |
| Unavailable | Check the absolute Git executable and trusted PATH entries. |
| InvalidRoot, Subdirectory, Nested, UnsafePath | Select the canonical repository root. Check links, nested repositories and file names. |
| UnsupportedConfig | Inspect the layout and local Git settings. Use an isolated standard clone for testing. Keep security controls enabled. |
| Detached, NoUpstream, MissingBranch | Confirm the checked-out branch, tracking configuration and exact remote branch name. |
| UnsupportedRemote | Compare the confirmed GitHub URL and selected protocol with the configured remote. Omit credentials. |
| PendingOperation, Staged, Conflict | Review the existing operation and index with the original Git client. Preserve both versions of conflicting notes. |
| Busy, Changed | Wait for other clients to finish. Read status again and verify HEAD, branch and upstream. |
| Unrelated | The advertised history does not fast-forward the tracking ref. Inspect both histories. |
| DestinationExists, Protected | Use a fresh destination. Review tracked Obsidian settings and plugin paths first. Inspect any partial clone separately. |
| AuthenticationRequired, AccessDenied | Check existing helper or SSH access and repository permissions outside BloodVault. |
| Offline, TimedOut | Check connectivity and local resource pressure. Work locally while the remote is unavailable. |
| Cancelled, Interrupted | Inspect the result before retrying. The command might have completed a ref update. |
| TooLarge, InvalidOutput | Check listing size, UTF-8 paths, Git version and repository format. A partial response is unusable. |
| Rejected | Git returned a nonzero exit code without a recognized category. Check the deployment and local Git status independently. |

There is no automatic recovery or conflict resolver in v0.2. The provider
does not publish notes. Preserve the working directory and any independent
backups before investigating a failure.
