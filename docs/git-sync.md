# Git Sync v0.4 developer lab

The optional Blood provider can inspect a checkout, clone a confirmed
GitHub branch into a new folder and refresh the upstream tracking ref.
Only native tests call it. The editor has no sync UI or background jobs.
Opening, saving and searching notes still work independently of Git.

Use disposable test data. A fetch can advance the tracking ref while
the editor continues to see the old files. The [manual API](git-sync-architecture.md)
adds reviewed local commits and fast-forwards. Publishing requires a
separate confirmation and has no live end-to-end validation. The lab
never runs a push.

## Run the checks

Follow the [build instructions](../README.md#build) with Blood 0.0.25.
The [Linux workflow](../.github/workflows/ports.yml) covers the native
headers, Clang and wgpu. The lab also needs Python 3 (standard library)
and a recent Git supporting `--no-lazy-fetch`. See the
[verified toolchain and results](git-sync-benchmarks.md#v04-verification).

```sh
blood pkg fetch
blood check --all-errors
blood build -o dist/bloodvault
blood test src
python3 tools/sync_lab.py
python3 tools/sync_lab.py --full
```

The ordinary suite skips twenty integration tests. The first Python command
runs just those tests. The second runs the complete suite with temporary
repositories and the verdict cache disabled. Both work offline once the
build dependencies are installed. The harness takes no vault or credential
arguments. Leave the internal `BV_SYNC_*` environment variables unset.

For an optional network check, run `python3 tools/sync_lab.py --github`.
This also clones the public `feature/github-sync` branch of
`Alejor-Dev/BloodVault-Fork` over anonymous HTTPS, checks the upstream
and a source file, then requests a refresh. It contacts GitHub and
downloads the remote branch as it exists at test time. It never publishes
the local implementation.

## Provider workflow

1. Call [detect](../src/sync_git.blood) in a trusted process environment.
   Keep the absolute executable path and Git version. Run Git operations
   away from the UI thread and supply a cancellation token.
2. For an existing checkout call [status](../src/sync_status.blood) with
   the canonical root. The result includes the active branch, remote name,
   upstream ref, cached ahead and behind counts, and the GitHub URL when
   accepted. Each change carries Git's two status columns, path, previous
   path for moves or copies, and a conservative protection flag.
3. Before a network operation, confirm the repository, branch, visibility
   and authentication method with the user. For an existing checkout,
   pass the confirmed URL to [fetch](../src/sync_transfer.blood).
   For a new checkout call `clone_confirmed` with a new absolute destination
   under a trusted parent outside other checkouts.
4. Read the returned report again before making any later decision.
   Counts can become stale. Divergent commits alone cannot tell whether
   two versions of a note have a content conflict.

## Multiple devices and Obsidian

The [lab](../tools/sync_lab.py) seeds a temporary bare repository and
independent clones tracking `cloud/notes/índice`. No global Git identity
or personal vault is used.

| Device | Ahead | Behind | Example |
| --- | ---: | ---: | --- |
| A | 1 | 0 | Local commit after a fast-forward during setup |
| B | 0 | 1 | Staged and unstaged edits of the same note, ignored trash |
| C | 1 | 1 | Concurrent edits of the same note |

The tests compare a CRLF note with frontmatter, a wikilink and a tag,
a binary attachment, `.gitignore` and explicitly allowed Obsidian settings
byte for byte after cloning. The normal disk reader and index see B's
working copy. The lab exercises renames, deletions and untracked files.
It does not run Obsidian or its Git plugin. Do not run another sync
client concurrently on a shared checkout.

See [security and authentication](git-sync-security.md) and
[diagnostics](git-sync-troubleshooting.md). The
[conflict and recovery guide](git-sync-recovery.md) covers draft capture,
three-way review, resumable restores and index repair. The editor has no
sync controls yet. Scheduling and account management remain outside the lab.
