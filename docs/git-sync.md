# Git Sync v0.8

Git Sync is an experimental, opt-in feature for GitHub checkouts.
Use a disposable vault and a trusted local environment. With automatic sync off, opening
a vault does not start Git or contact a server. Editing and search work without Git.

## Set up GitHub

Choose **Set up GitHub** on the welcome screen or from Git Sync. In an
enabled vault open **GitHub** or use **Git Sync: Set up GitHub** in the
command palette. This checks the installed Git version. Choose a workflow.

- **Use this checkout** inspects the current vault locally. Continue with
  the panel instructions below.
- Enter `owner/repository` to avoid listing other repositories. Click the
  method to cycle through anonymous HTTPS, credential helpers, GitHub CLI
  or SSH. **Sign in with browser** delegates to a recent Git Credential
  Manager (GCM) with browser support. It selects GCM for HTTPS.
- **Browse with GitHub CLI** requires a separately signed-in `gh` using
  secure credential storage. Check the login. Step through accessible
  repositories and their reported visibility, 30 per page.
- From that list, **New private repository** requests a personal repository
  with an initial README. Review the owner and type the full name to confirm.
  This writes to GitHub immediately. It does not publish notes. If the result
  is uncertain, inspect GitHub before retrying.

Click **List branches**, choose a branch, then enter a new absolute folder
path or use **Choose parent**. Review the commit ID, method and destination.
Check visibility on GitHub before **Confirm clone**. A private repository
controls access but provides no end-to-end encryption. The clone checks the
tree before checkout. Leave **.obsidian off** unless you have reviewed the
tracked settings. Plugin directories are always blocked.

To bring in an open, non-Git vault, save all tabs first. Select **Review
local import** after cloning. Review every path before confirming. The
wizard copies eligible UTF-8 Markdown into a new `Imported notes` directory,
preserving relative paths and file bytes. It skips hidden files and
attachments. Check links and ignored files afterward. Originals stay
in place. The wizard does not merge histories, stage files or upload them.

Choose **Open & configure** to enable local checks in the new vault.
Review **Settings**, then **Confirm repository** and **Verify access**.
This checks branch read access. Review the first **Sync now** manually.
Automatic sync needs its own consent.

## Device and commit preferences

In an enabled vault select **GitHub → Device & commits**. Enter an optional
nickname (48 bytes maximum), then edit the single-line commit subject
(up to 160 bytes). For example, `BloodVault Sync - {device} - {date} - {time}`
uses UTC. A device placeholder needs a nickname. The default message
stays unchanged until edited. The nickname may become visible to everyone
with access to history. Do not include secrets. These preferences affect
manual and automatic note commits. They do not change Git author identity,
merge subjects or the interpretation of other clients' messages.

## Open the native panel

1. Open the root of a standalone repository with a checked-out branch and
   a configured upstream. Use a private repository for personal notes.
   Verify its visibility on GitHub. A successful read alone cannot establish visibility.
2. Click **Git Sync** in the status bar or find **Git Sync** in the command
   palette (Ctrl+P). **Enable Git Sync** runs local diagnostics. Check the
   Git version, URL, branch, tracking ref and authentication method.
3. In **Settings**, click the authentication method to cycle through
   installed HTTPS helper options. SSH URLs select the SSH agent. Configure
   credentials externally. **Confirm repository** remembers a binding to
   this vault and destination. Review it again after changing remotes.
   Markdown is enabled by default. **Pictures**, **Media** (PDF, audio
   and video) and **Deletions** each open a policy review. Confirming
   changes turns off automation. **Obsidian** lists protected settings
   changes using local data and cached refs. See [the file policy and
   desktop guide](git-sync-obsidian.md).
4. **Check status** reads local files and cached refs. **Fetch** refreshes
   the tracking ref without applying files. **Sync now** (Ctrl+Alt+S or
   Command+Option+S) protects pending drafts, requests a normal save,
   fetches and presents the proposed changes. Step through the files with
   **Previous** and **Next**. Check exclusions before confirming.
5. Confirm a local commit or a clean fast-forward. **Local commit** also
   works offline against cached tracking information after confirmation
   of the repository. A local commit requires a repository-local author
   name and email. Manual sync leaves publication to a separate action.
6. **Push changes** opens a separate review for a single eligible commit
   from the current session. It requires the complete commit ID. Remote writes to GitHub from the application
   remain untested. Keep it out of evaluation workflows.

**Backups** shows recovery points. Both history and restore commands open
this list. Select **View versions**, choose the file and role, then review
the digest before approving replacement. A restore is a local edit. Commit
it separately if desired. **Conflicts** saves versions and presents short
excerpts. Inspect the full copies before choosing. **Both** requires a
second path and **Manual** uses the input as the entire replacement note.
The input is intended for short text. Review the local merge separately.
See [recovery](git-sync-recovery.md) for interrupted operations.

Escape dismisses a review or requests cancellation during work. Check
status afterward. **Pause** blocks operations until resumed. **Disconnect**
clears the local approval. **Disable** clears the preferences. Both leave
the repository, recovery files and external credentials intact. Verify the
status of any external helper separately. Full Git log browsing remains future work.

## Automatic sync

After confirming the destination, open **Automatic**. Existing v0.5
preferences stay in manual mode. Select an interval and the desired
events. Click a value to cycle through the options.

| Setting | Choices | Initial value |
| --- | --- | --- |
| Mode | Off, Download only, Two-way | Off |
| Periodic timer | Off, 1, 5, 10, 15, 30 or 60 minutes | 5 minutes |
| Quiet time after saved edits | Off, 10, 30, 60, 120 or 300 seconds | 30 seconds |
| On open | On or off | On when enrolled |
| On focus | On or off | Off |
| On close | On or off | Off |

**Download only** fetches and applies safe fast-forwards on a clean
checkout. Local edits and existing commits stay local. **Two-way** also
commits and uploads eligible additions and edits, including untracked
Markdown and opted-in pictures or media, without reviewing each file. Verify the
destination, privacy and exclusions first. Select an existing authentication
method, choose **Two-way…**, type `PUBLISH` and confirm. This approval
applies to the displayed repository and tracking branch. Enabling an
automatic mode with On open selected can trigger a first run when the
panel closes. Changing authentication, the destination or file policy
turns automation off. **Off** keeps the manual commands available.

Automatic operations never apply deletions or publish pre-existing
commits. Review renames, deletions, divergences and unknown publication
outcomes manually. Offline edits use the normal local save path. After
a failed connection the next scheduled retry checks connectivity, with
delays from 10 seconds to five minutes. No external monitoring service
is involved. Escape cancels active work. On close, a saved checkout
can attempt one sync with a four-second cancellation budget. Do not
rely on this final attempt to publish pending work.

## Run the checks

Follow the [build instructions](../README.md#build) with Blood 0.0.25.
The [Linux workflow](../.github/workflows/ports.yml) covers the native
headers, Clang and wgpu. The lab also needs Python 3 (standard library)
and a recent Git supporting `--no-lazy-fetch`. See the
[verified toolchain and results](git-sync-benchmarks.md#v08-verification).

```sh
blood pkg fetch
blood check --all-errors
blood build -o dist/bloodvault
blood test src
python3 tools/sync_lab.py
python3 tools/sync_lab.py --full
```

The ordinary suite skips 25 integration tests. The first Python command
runs just those tests. The second runs the complete suite with temporary
repositories and the verdict cache disabled. The two-device test pushes
only to a disposable bare repository on the local filesystem. Both work offline once the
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
The automated lab uses synthetic data. Obsidian Desktop and its Git
plugin were exercised separately on Linux. Do not run another sync
client concurrently on a shared checkout.

See [security and authentication](git-sync-security.md) and
[diagnostics](git-sync-troubleshooting.md). The
[conflict and recovery guide](git-sync-recovery.md) covers draft capture,
three-way review, resumable restores and index repair. See the
[Obsidian notes](git-sync-obsidian.md) before using multiple clients.
