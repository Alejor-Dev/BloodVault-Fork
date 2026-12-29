# Git Sync v0.8 diagnostics

Open **Git Sync → Settings → Diagnostics** for a local check.
If the status is Unchecked, run **Check status**. If preferences cannot
be saved, verify the configuration directory is writable and outside
repositories. Sync can be disabled while you continue editing locally.

The [lab](git-sync.md) returns typed failures. Keep local work intact and
inspect the cause before retrying. Never paste secrets or raw Git traces
into reports. Network classifications are best-effort matches against
English Git diagnostics. A hidden private repository can look missing.

| Problem | What to check |
| --- | --- |
| BrowserLogin | Check GCM browser support and the OS keychain. Use an already configured method if unavailable. |
| MissingCli | Install GitHub CLI for account browsing or enter the repository directly. GCM login does not sign in the CLI. |
| CheckCreation | Check your personal repositories on GitHub. A timeout can occur after creation. Verify private visibility before continuing. |
| ObsidianChange | Inspect Settings → Obsidian after fetching. Reconcile tracked settings in the owning client before syncing again. |
| NonPortable, UnsafePath | Check case-only moves, decomposed accents, long paths and device names. Review both histories before renaming anything. |
| Attributes | Inspect attributes on the affected path. Use the original Git client for LFS and custom filters. Check binary text conversions. |
| Unavailable | Check the absolute Git executable and trusted PATH entries. |
| InvalidRoot, Subdirectory, Nested | Select the canonical repository root. Check links, nested repositories and file names. |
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

## Automatic sync

- If **Automatic** shows no destination, run diagnostics and confirm
  the repository in Settings. Anonymous access only supports downloads.
- When Offline, continue saving locally. A retry checks the actual remote.
  Pausing blocks scheduled work. An open review or unsaved tab delays it.
- When Review required appears, inspect status and recovery points.
  Resolve the cause, then pause and resume. An existing local commit
  cannot be implicitly approved by a later timer.
- If settings cannot be saved, automation stops in this window. Previously
  persisted options may still apply after restart. Verify the stored
  preferences before reopening the vault.
- If the task was cancelled during application, inspect the working copy,
  recovery point and upstream before another attempt.

## Manual sync

| Problem | Safe response |
| --- | --- |
| Disabled | Leave sync off or explicitly enable it before making a new preview. |
| Unsaved, Busy | Let the editor finish saving. Resolve held tabs and wait for competing operations. |
| MissingIdentity | Review the repository-local author name and email. Sync never writes Git identity settings. |
| Protected | Inspect the selected file policy and incoming tree. Settings and plugins stay outside manual sync. |
| Diverged, Unrelated | Preserve both tips and working copies. Review the histories independently before attempting another sync. |
| Conflict | Review uncommitted changes, ignored files at incoming paths and open tabs affected by deletions. |
| NotApproved | Review the exact commit and branch. An existing stack of local commits is outside the publication policy. |
| BackupFailed | Check the external folder, permissions and free space. Keep any partial backup. |
| CorruptBackup | Leave the damaged folder intact. Inspect the unavailable list and select another verified point. |
| AmbiguousBase | Several merge bases exist. Review the history in an independent Git client. |
| RecoveryRequired | Stop all writers. Inspect the branch, index, working tree and [recovery point](git-sync-security.md#manual-recovery-points) before retrying. |

Use the [restart procedure](git-sync-recovery.md#restart-procedure) before
retrying. Never remove an unknown index lock. There is no automatic rollback. After an interrupted publication, confirm the
remote tip independently before another attempt. A network error cannot prove
that the remote rejected the update.
