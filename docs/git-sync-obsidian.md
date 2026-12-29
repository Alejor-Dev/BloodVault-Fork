# Sharing a vault with Obsidian Git

Use a separate working copy on each device. Keep independent backups
outside the vault. Stop scheduled Git tasks in one client before using
the other. An Obsidian workspace, Git index or working folder shared
between simultaneous writers can still race with a sync.

## Existing repositories

1. Finish saving in Obsidian. Check the upstream and remote visibility.
   Use a private repository for personal notes. Keep recovery storage private.
2. In BloodVault open the repository root. Select **Git Sync → Set up
   GitHub → Use this checkout**. Check the URL, local branch and upstream.
   The upstream can use a remote other than `origin` and a custom branch.
   Subfolders, nested repositories, linked worktrees, unsafe configuration
   and pending Git operations need attention outside BloodVault.
3. In **Settings → Obsidian**, check the number of tracked settings and
   step through local or cached upstream differences in `.obsidian`.
   **Fetch** refreshes that comparison after repository confirmation.
   Diverged branches show a tip-to-tip diff, not a proposed merge.
4. Review **Pictures**, **Media** and **Deletions** separately. Each
   review shows the proposed scope, affected paths and protected settings.
   Confirm only after checking the final page. Returning to settings
   cancels the proposal. Confirmation turns off automatic sync. Review
   **Sync now** before enrolling again.
5. Apply reviewed changes, check links, then sync on the other device.
   A move appears as an addition and a deletion. If either side has
   independent commits, compare both versions before resolving.

The provider uses the existing Git history, ignores and attributes.
Commit subjects from other clients carry no special meaning. It leaves
`.gitignore`, `.gitattributes` and tracked settings in place. Unknown
local files remain excluded. A protected incoming path blocks the entire
update. Resolve it in the owning client, verify the result and fetch again.

## What can travel

| Paths | Treatment |
| --- | --- |
| Markdown | Eligible by default after enabling sync. The editor preserves a uniform CRLF convention and a UTF-8 BOM. Git applies text and EOL attributes. |
| Pictures | Opt in for PNG, JPEG, GIF, WebP and BMP. |
| Media | Independent opt-in for PDF, MP3, M4A, OGG, WAV, FLAC, WebM, MP4, MOV and MKV. Files are transferred as binary data. This does not add viewers or codecs. |
| Local `.obsidian/` changes | Excluded. Unstaged settings alone can coexist with a fast-forward that leaves the directory untouched. Staged or conflicted files still block sync. |
| Tracked plugins | Existing unchanged entries can stay in history. Fresh wizard clones reject plugin paths even with tracked settings allowed. Never enable an untrusted plugin. |
| Incoming changes under `.obsidian/` | Stop and review them outside BloodVault. No automatic checkout of plugin changes. |
| Ignored and private paths | Untracked ignored files stay outside the sync set. Avoid tracking private data in the first place. |

The 32 MiB per-file and 128-change limits apply. Recovery snapshots
also have a 512 MiB budget. Use a different workflow for Git LFS, custom
filters and working-tree encodings. Active binary text conversions can
block sync. A full clone still downloads Git objects, including history.
For a new checkout, `.obsidian on` permits initial tracked settings only.
The optional local import copies Markdown and keeps relative references
as written. Review asset paths after import.

## Cross-device checks

Use identical case and precomposed Unicode names. The Git provider rejects
nonportable path components, common Windows device names, case collisions
within a tree and case-only transitions within a reviewed batch. It limits
relative paths to 240 UTF-8 bytes and rejects combining characters from
U+0300 to U+036F instead of renaming files. These checks do not cover
every filesystem normalization rule or the length of the absolute path.
Keep the parent path short. A blocked path requires manual review in Git.

## Reproducing the desktop check

Run `python3 tools/sync_lab.py --full` for the isolated synthetic test.
It includes a tracked inert plugin manifest, binary changes, a dirty local
settings file and an unsupported filter. It never installs plugin code.

For a separate desktop check, use a disposable bare remote and two local
clones tracking `cloud/notes/índice`. Install the official Git plugin only
in the test Obsidian profile. Keep the plugin directory ignored. Track
`.obsidian/app.json`, `*.md text eol=crlf` in `.gitattributes`, a PNG, a PDF
and a note with frontmatter, a tag, links and an embed.

1. Append a line in Obsidian. Commit and push using the plugin.
2. In the second clone use the BloodVault lab provider to fetch and
   fast-forward, load the note, edit and save with the editor, then
   approve the local commit and publication to the disposable remote.
   File transport is available only to the test harness.
3. Pull with Obsidian Git. Open the note, append another line and use the
   plugin to commit and push again. Apply this final update in BloodVault.
4. Compare all three tips, inspect the four commits, run `git fsck --full`,
   compare normalized blobs and verify that unchanged attachments, settings
   and ignore rules match the first commit.

See the [Linux results and limitations](git-sync-benchmarks.md#v08-verification).
Windows, macOS and Android interoperability still require native tests.
