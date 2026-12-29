# Git Sync v0.8

The [native view](../src/sync_view.blood), command palette and shortcut
feed the same [panel state](../src/sync_panel.blood). Each vault starts
disabled unless it has enabled preferences. A modal review defers idle
and blur saves, blocks editor actions and allows one request at a time.
Git operations have no plugin entry point.

The window loop captures only the panel, root, tab paths, draft text,
encoding flags and an allowlist of environment values. A scoped
[worker](../src/sync_worker.blood) uses a fixed environment and returns a
result through a bounded channel. The window continues servicing events.
Escape requests cooperative cancellation. A close request waits for the
worker before processing normal save and quit jobs. Only a successful
draft checkpoint can continue to the editor save queue. Dirty or held
tabs prevent application.

The editor reloads up to 16 changed, existing Markdown files individually.
It updates the index and replaces clean open buffers. Structural changes,
images, uncertain writes and larger updates use the normal vault rescan.
This work and settings writes still run on the window thread. A large
rescan may delay rendering. Check status after external edits.

## GitHub setup

The [wizard](../src/sync_setup.blood) keeps account and branch listings,
selection and destination in transient panel state. Closing drops them.
Explicit setup actions can run before enrollment, including from the welcome
screen. The [adapter](../src/sync_github.blood) uses Git for branch reads
and optional GCM or GitHub CLI for account operations. The selected SHA is
checked at review, before directory creation and against the cloned HEAD.
Opening verifies the local checkout again. The normal vault loader handles
the switch. Existing sync settings at a destination block reuse.

[Import](../src/sync_import.blood) only copies reviewed Markdown into a
new directory. [Device preferences](../src/sync_device.blood) live in BV8
settings outside the vault. BV5 and BV6 load with the default subject.
BV5 through BV7 leave media off. The worker rechecks the saved profile during scheduled runs. Commit subjects
are passed as one argument and never parsed for synchronization decisions.

## Scheduled operations

The [scheduler](../src/sync_scheduler.blood) keeps one monotonic clock
state per open vault. The existing event loop supplies timestamps. No
polling thread or persistent Git process runs between operations. A
deadline is eligible at the next event or idle wake. Scheduled checks
coalesce startup, interval, focus and saved-edit events. The quiet
period starts after the last local save. Reloads from Git do not schedule
another save. Missed periods collapse into one run.

A single slot serves scheduled work, manual requests and shutdown.
A background task can be interrupted by input, pending editor jobs,
Escape or a manual request. The window continues handling events and
defers the first requested manual action until the task releases its
resources. A nonblocking file lock in the recovery directory serializes
operations across windows using that directory. Repository locks and
the original compare-before-write checks remain in force.

The [automatic engine](../src/sync_automatic.blood) fetches before
creating a local commit to avoid starting a divergent history. It checks
the saved enrollment again before applying or publishing. Fast-forwards
and local commits go through the existing backup and locked application
path. Only a new single-parent commit created by that run may be
published. A failed upload leaves its local commit for manual review.
Conflict detection attempts to preserve the three versions for inspection.
The engine never automatically resolves a divergence.

A timeout, unavailable connection or busy lock causes retries at 10, 20,
40, 80, 160 and then 300 seconds. Success clears the backoff. Unsafe
states suspend the scheduler for review. Pause and resume after fixing
the cause. On close, normal editor save checks run first. An in-flight
run receives cancellation instead of starting a second job. A new exit
attempt requests cancellation after four seconds. Cleanup and local
filesystem calls can add time to that budget.

## Manual state transitions

The [manual engine](../src/sync_manual.blood) separates a preview from
a confirmed operation. The caller owns the editor state and presents the
plan. A receipt identifies the result of a successful application. Failures
stop the current operation and require inspection before retrying.

| State or result | Allowed next step |
| --- | --- |
| Disabled | Explicitly enable the policy |
| Saving | Call `protect_before_save`, drain the normal job queue and check the result |
| Checking | Call `preview` to fetch and compare the current branch and upstream |
| Current | Leave HEAD and the working copy unchanged |
| Excluded | Show all excluded names and retain their edits |
| Ahead | Report the existing local history without publishing it |
| Commit | Confirm the selected changes, back them up and record one local commit |
| FastForward | Confirm the target, back up affected paths, advance the branch and queue a refresh |
| Diverged, Unrelated, Conflict | Preserve the working copy and both histories for review |
| Receipt | Inspect the resulting HEAD, counts, completion time and recovery folder |

1. Select a trusted Git installation and confirm the GitHub URL, branch
   and visibility. Enable `Policy` explicitly. A held save blocks the
   operation. Dirty tabs and queued work must clear before preview and
   application. The normal save path checks for external changes.
2. Display the plan's root, URL, tracking refs, commit IDs, action, included
   paths with change kinds and excluded paths. A change in policy requires
   a fresh preview. Preview may refresh remote-tracking metadata. It never
   applies changes to notes. A failed fetch stops the plan, so the caller
   can keep working locally without creating a new commit.
3. After confirmation call `apply_confirmed` with exclusive access to
   editor state and a trusted, existing backup parent outside repositories.
   Suspend competing writers. The engine takes a cooperative lock, fetches
   again and recomputes the plan. It compares selected file hashes, index,
   config, branch, tip IDs and policy before changing local history.
   The explicit offline commit path skips both fetches, accepts only a
   commit plan and repeats local validation under the same lock.
4. Inspect the receipt. Run the queued refresh after a fast-forward.
   The existing refresh job rescans the vault and follows clean open tabs.
   A remote deletion of an open note stops before application.
5. A caller may separately request publication for a reviewed single
   commit. The panel requires the full commit ID. See the
   [publication limits](git-sync-security.md#publication).

## File policy

Markdown is eligible when enabled. Pictures, PDF and media files,
and deletions have independent review controls. The
[compatibility checks](../src/sync_obsidian.blood) compare local and
cached upstream changes against the proposed scope. No fetch or file
operation is authorized by confirming a preference. A move appears as an addition
and a deletion. With deletions off, the old name stays in Git and appears
as excluded. Review both paths before approval. Hidden components,
Obsidian settings, trash, plugins, caches, common temporary directories,
unknown formats and nonportable names are excluded. The policy is based on
paths and extensions. It cannot identify secrets in an eligible note.

Git handles ignored untracked paths and repository attributes. Previously
tracked files remain subject to Git's normal tracking semantics. Local
exclusions remain untouched. A protected incoming path blocks the entire
fast-forward. No partial checkout, stash, rebase or conflict marker is
used. A dirty working copy normally blocks a fast-forward. When the
only unstaged changes are under `.obsidian` and the incoming diff leaves
that directory untouched, those paths remain excluded. Staged changes,
conflicts and incoming edits to settings still block the update.

## Applying changes

[Local recording](../src/sync_commit.blood) requires repository-local
`user.name` and `user.email` and refuses a required signing workflow.
The engine copies the index into the recovery directory, stages listed
literal paths there and compares the candidate tree against the plan.
It hashes the backed-up content through Git's attribute rules, verifies
the new commit's parent and tree, reserves the real index lock, compares
the old index digest and updates the branch with its expected previous ID.
It installs the candidate index by rename. Pre-existing staged changes,
unmerged entries and hidden index flags block this path.

For a fast-forward the engine checks local exclusions, validates the target
tree and compares affected local files with HEAD. It runs Git with the
exact target, fast-forward only, no autostash and protection for ignored
paths. Both operations re-read HEAD, tracking refs, counts and file status.
See [recovery and limitations](git-sync-security.md#manual-recovery-points)
and [diagnostics](git-sync-troubleshooting.md).


## Conflict and recovery entry points

When `preview` stops with divergent histories, call `compare` and
`preserve` to retain the versions for review. `resolution_preview` computes
the effects of each decision. `resolve_confirmed` creates a local commit
with two parents only after explicit approval. The single-parent publication
rule still applies. No merge commit is automatically published.

See the [recovery guide](git-sync-recovery.md) for the storage format,
restart checks and procedures for drafts, interrupted batches and index
locks. The previous `request_save` helper queues saves without creating a
checkpoint. Use `protect_before_save` for the protected workflow.
