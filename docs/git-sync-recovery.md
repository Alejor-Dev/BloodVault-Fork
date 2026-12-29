# Conflicts and recovery in Git Sync v0.8

The native **Backups** view lists verified points, offers single-file
restoration and asks for confirmation before a supported index repair.
**Conflicts** uses the last fetched tracking ref. Fetch before comparing
devices. Batch resume and rotation remain provider APIs.
Run the [isolated lab](git-sync.md) on synthetic
data. The tests in [sync_conflict_tests.blood](../src/sync_conflict_tests.blood)
and [sync_recovery_tests.blood](../src/sync_recovery_tests.blood) show the
calling sequence.

## Protect the editor first

1. Use a trusted private backup parent outside repositories and cloud
   synchronization. Quiesce other writers. Require an enabled policy.
2. Invoke `protect_before_save` before draining editor jobs. It captures
   the working copy and dirty or held drafts separately. A held tab leaves
   the save queue untouched. Extra jobs or failure to create the recovery
   point stop this workflow. The editor retains its text.
3. Let the editor finish saving. Recheck held and dirty flags before
   applying anything. For an independent point use `checkpoint`. Both
   operations require a supported local Git checkout and a known upstream.
   They do not contact GitHub.

A point covers all eligible tracked and non-ignored untracked Markdown
notes and supported pictures, including pictures outside the publication
selection. PDF and media snapshots require the media option. A large
attachment can exhaust the snapshot budget. Hidden settings, plugins, ignored untracked files and unsupported
formats stay outside this scope. This is not a disk image or a complete
copy of Git's object database.

## Review a divergence

`compare` uses the last fetched upstream and a unique merge base. Review
the full branch names and commit IDs. If online, explicitly fetch before
starting. Multiple merge bases, unrelated histories, unsafe names, links,
unsupported entries and pre-existing staging block a resolution.

The [comparison](../src/sync_conflict.blood) reports changes on one side,
identical changes, competing edits, independent additions, deletion versus
editing, rename versus editing, different rename targets, case collisions,
binary attachment conflicts and working edits. Rename identification uses Git's
50 percent similarity threshold. A heavily edited move can appear as
separate additions and deletions. Case checks use lowercasing. Filesystem
Unicode normalization remains unverified.

Call `preserve` before deferring a decision. It copies raw base, local
and upstream blobs as well as current files and drafts. An empty digest
means the path was absent. An empty file has a real digest. Review can
continue offline from the point even after the refs change. Recompute the
comparison before applying any new decision.

For a clean divergent checkout, pass one ordered decision per changed
path to [resolution_preview](../src/sync_resolution.blood). The caller
must show the resulting additions, replacements and deletions. Each side
of a rename has its own entry.

| Decision | Consequence |
| --- | --- |
| Mine | Retain the committed local version or its absence |
| Theirs | Use the upstream version or its absence |
| Both | Keep the local file and supply a fresh path for the other version |
| Manual | Use the supplied Markdown text with the chosen line endings |
| Later | Stop before application and keep any preserved point |
| Cancel | Stop without a merge |

An explicit deletion policy is required for removals. Open notes cannot
be deleted by a resolution. New destinations must be available and
unignored. Dirty checkouts can be preserved, but must be reconciled before
creating a merge commit. A stale review must be repeated.

`resolve_confirmed` checks the decision list, makes an independent point,
builds a candidate in a separate index and verifies the changed paths.
It creates a local two-parent commit, rechecks the review, fast-forwards
to that commit, verifies Git status and queues an editor refresh. It never
inserts conflict markers into active notes. The result stays local. The
publication guard in v0.3 accepts only a single-parent commit.

## Restart procedure

Keep the process that owns the original operation stopped and exclude
other Git clients. Call `catalog` with the original canonical root and
backup parent. It returns valid points and unavailable directories.
`reopen` verifies a single directory. Damaged or unsealed folders stay on
disk. Older v0.3 manifests require independent inspection.

For each unfinished point, call `interruption` before taking action.

| Result | Next step |
| --- | --- |
| Complete | Inspect the verified result and current status |
| Deferred | Review the stored versions. No merge is pending in Git |
| InstallIndex | After approval, install the verified lock if the exact new commit is already at HEAD |
| ParkIndex | After approval, move the owned lock aside in Git metadata if the branch has not advanced |
| VerifyResult | Recheck the resulting branch and index before recording completion |
| ReviewFiles | Inspect files, use a fresh restore plan or resume a partial batch |

[recover_confirmed](../src/sync_interrupt.blood) repeats its checks under
the cooperative lock. An unknown lock, a different inode or change time,
unexpected bytes, changed branch or changed config stops repair. The
provider never moves the branch back. If a process died before a complete
lock journal existed, leave the lock in place for independent inspection.
Recovery does not guarantee a platform will persist every write after a
power failure.

## Restore or resume

Select one or more non-absent entries from a verified point. Use
[restore_preview](../src/sync_recovery.blood) to see current digests and
proposed versions. `restore_confirmed` verifies them again, saves a new
point, journals the batch and writes each selected file as a working edit.
It checks the saved bytes, HEAD and index and requests an editor refresh.
Absence never authorizes deletion. Keep the new point to undo a replacement.

An interrupted batch can leave some files already restored. Supply the
unfinished point and original source to `resume_preview`. It skips files
with the approved bytes and proposes only paths that still have their
prior contents. A third version blocks the operation. After a fresh review,
`resume_confirmed` takes another point for remaining writes. Do not assume
a multi-file operation is atomic.

## Storage and retention

* `manifest.tsv` records UTC nanoseconds, root, branch, tips, index and
  config digests and the path, role and SHA-256 of each copy.
* `files/`, `drafts/`, `base/`, `local/` and `remote/` separate versions.
  Drafts use the editor's encoder for BOM and CRLF handling.
* `index.before` and any candidate indexes belong to the operation.
  Never copy an arbitrary index into a live checkout.
* The intent, lock, batch and result records use separate SHA-256 files.
  Missing completion evidence means an operation needs inspection.

[Retention](../src/sync_retention.blood) defaults to 20 completed points,
30 days and 2 GiB of active payload. Change the count, age and size in
`Retention`, inspect `rotation_preview`, then explicitly approve
`archive_confirmed`. The newest valid completed point and all unresolved
or interrupted points stay active even if that exceeds the budget.
Unreadable points are left in place. Archive movement requires separate
trusted directories on the same filesystem. The archive remains readable
and continues to occupy disk space. There is no automatic deletion.
