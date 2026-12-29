# Git Sync v0.8 security boundaries

## Local storage

Under the platform configuration directory, BloodVault uses
`BloodVault/sync-<SHA-256 of the vault root>/settings` and a sibling
`recovery` directory. Settings hold policy flags, pause state, the helper
selection, automatic mode and triggers, a digest of the root, URL and
refs, a UTC timestamp, the optional device name and commit template.
They store no credential or note text. The binding detects a changed
destination. It cannot defend against a writer with access to settings.
Keep this directory private and outside synchronized or shared folders.
Recovery points can contain complete plaintext notes and unsaved drafts.
Disabling the feature retains them.

## Consent and credentials

The caller must confirm the destination and visibility. Prefer a private
repository for personal notes. GitHub repository permissions control access.
They provide no end-to-end encryption. A successful read verifies access
to a branch only. It says nothing about visibility or permission to push.

The public API accepts an owner and repository on github.com via HTTPS,
`git@github.com:owner/repo.git` or `ssh://git@github.com/owner/repo.git`.
It rejects embedded HTTPS credentials, query strings, redirects and custom
transports. Only the synthetic lab uses local file transport.

| Auth selection | What must already be configured |
| --- | --- |
| Anonymous | Public HTTPS access |
| Manager or ManagerCore | Matching Git Credential Manager helper and existing sign-in |
| Keychain or Libsecret | Matching Git credential helper and stored credentials |
| Cli | GitHub CLI signed in separately with secure credential storage |
| Ssh | Trusted OpenSSH configuration, known host key and non-interactive access |

The caller selects one method. Git receives a fixed helper name or fixed
SSH options with batch mode and strict host key checks. Routine transfers are
non-interactive. Explicit browser sign-in runs GCM's GitHub login command.
On Linux the integration requests Secret Service. Only use a trusted
installation with a working secure credential store. GCM and GitHub CLI
can be signed in to different accounts. Verify the active account in each.

The wizard uses a preconfigured GitHub CLI for account lookup, repository
listing and creation. The Git helper is a fixed command with no user text.
BloodVault does not start CLI login, request a token, pass token environment
variables or choose OAuth scopes. Check the helper's existing permissions
and storage before use. The app cannot certify how an external tool stores
its credentials. Enter a repository directly if listing is unnecessary.
The personal creation request rechecks the account and validates the
returned name and private visibility. Avoid switching accounts during setup.

**Disconnect** clears the vault binding and disables automation. **Manage
GitHub access** opens [GitHub applications](https://github.com/settings/applications)
in the system browser. Revoke authorizations there and remove local
credentials in the corresponding helper. Manage SSH keys separately.
These external changes may affect other clients. BloodVault owns no tokens.
Helpers, SSH, Git, PATH, proxy and CA settings must be trustworthy.
Global and system Git configuration are disabled for these subprocesses.
Custom helper commands, URL rewrites and custom SSH aliases are unsupported.

## Existing repositories

The provider requires a canonical checkout with a real `.git` directory.
It scans the layout, including ignored paths and Git metadata, and reads
local configuration without following includes. It rejects symlinks,
nested repositories, pending operations, sparse or shallow layouts,
linked worktrees and unrecognized configuration keys. This conservative
allowlist can reject valid installations. It assumes an ordinary SHA-1
repository, a checked-out branch and a conventional upstream mapping.
Status uses NUL-delimited porcelain with optional Git locks disabled.

Fetch checks the exact URL, refuses staged changes and conflicts, and
takes an advisory lock on the config file. It checks the advertised branch,
downloads objects without a destination ref, tags, pruning, submodule
recursion or FETCH_HEAD, then checks the advertised tip again. The previous
tracking tip must be an ancestor. After another local check, Git updates
only the tracking ref with an expected old object ID. A matching tip skips
the download. Fetch leaves the working tree
and index alone. The separately confirmed manual operation can change
the index and branch, and a fast-forward can change working files.

An advisory lock only coordinates cooperating clients. Other processes
can change paths, configuration or refs between checks. A stopped transfer
can leave objects on disk. A failure after the ref update can leave that
update in place. Reinspect the checkout before retrying. No rollback is
attempted on another client's data.

## New repositories

An exclusive directory creation precedes a single-branch clone without
checkout, templates or submodules. The provider checks HEAD against the
advertised commit and inspects tree entries before populating the new
index. It rejects links, gitlinks, Git metadata names, nonportable paths
and case collisions detected by lowercasing path components. Unicode
normalization across filesystems is unverified. Tracked `.obsidian`
settings require explicit opt-in. Tracked `.obsidian/plugins` is blocked
even with that opt-in. Rejection can occur after objects were downloaded.
The checkout uses no force option. Failures can leave a partial new folder
for inspection. The provider never removes it or reuses an existing folder.

## Existing Obsidian checkouts

An existing checkout can retain tracked plugin files. BloodVault excludes
the entire settings directory from local commits. An incoming difference
in that directory blocks application. The fresh-clone restriction still
applies. Fetch can place untrusted objects in Git storage. Never enable
plugins from an untrusted source.

The provider checks changed paths with `git check-attr`. Markdown can
use Git text and EOL rules. Active filters, encodings and ident expansion
are unsupported. Attachments must also avoid text conversion. Commit
validation compares the raw attachment hash with the candidate blob.
Before applying incoming attachments the provider compares Git's filtered
checkout bytes with the stored blob. Extension checks do not validate
file content. Opening untrusted attachments can carry additional risks.

## Import limits

Import requires separate canonical folders and an unused child directory.
It rejects nested repositories encountered while scanning, links in the
selected tree and path collisions. The scan is capped at 100,000 entries,
128 eligible notes, 8 MiB per note and 64 MiB total. It checks the file
list and digests again before creating the directory. Each file uses
exclusive creation and is verified after writing. Keep both directories
under your control and stop other writers during the operation. This is
a local copy of plaintext data. An interrupted copy can leave partial files.

## Limits

Git receives separate arguments, a replacement environment, disabled hooks
and no terminal input. Local commands discard stderr. Quiet transport
commands classify bounded diagnostics in memory. Raw diagnostics are
never returned to the caller. Treat reported paths and URLs as private.
Command deadlines are five seconds locally and sixty seconds per transport
command. Account API calls allow 30 seconds and 32 KiB each. Browser
login allows 180 seconds. Branch discovery caps output at 512 KiB and
2,048 names. Output limits are 256 bytes for version and branch validation,
16 KiB normally, 64 KiB for configuration and 4 MiB for status and trees.
Cancellation or overflow requests process termination.

These bounds do not cap downloaded objects, disk usage or total traversal
time. The directory scan can be costly on large repositories. Use isolated
test data and a trusted filesystem with no competing writers. This is
not a sandbox for hostile repositories.

## Manual recovery points

[Backups](../src/sync_backup.blood) require a trusted, canonical parent
outside the vault and other Git repositories. Keep this parent outside
any cloud sync folder. Each new private directory contains local plaintext
and may include private paths, names and note contents. Do not publish it.

The [recovery guide](git-sync-recovery.md) describes the manifest, journal
and files. A checksum detects accidental corruption. Someone able to edit
the directory could also replace its checksums. Use a trusted private
directory with a single writer. Archives contain the same sensitive data.

The engine limits each plan to 128 selected paths and each individual
file or index copy to 32 MiB. A recovery point allows 512 MiB of payload,
including the index and version copies. Command logs, temporary indexes
and manifests are outside that payload budget. A normal fast-forward
also limits incoming blobs to 128 MiB total and 8 MiB per Markdown note.
The advisory lock cannot prevent a non-cooperating writer from racing the
last filesystem check. Branch and index updates remain separate operations.
Recovery requires review and explicit approval. Use synthetic data until
platform validation is complete.

## Publication

Manual [publication](../src/sync_publish.blood) requires separate approval of
the URL and full commit ID. The receipt must represent one new commit
directly on top of the observed upstream. The provider checks the parent,
selected content, recovery files, repository state and advertised tip.
The normal push names one commit and one branch. It has no force option,
tag following or submodule recursion. The provider rechecks the advertised
tip and refreshes tracking after success. A remote can still change between
observations. An interruption can leave the result unknown.

Scheduled publication requires advance consent in **Automatic**. It
includes eligible new files. A path policy cannot recognize secrets in
a note. Keep sensitive files out of enrolled vaults. Approval does not
extend to unrelated commits, deletions, merges or a stack of local
commits. An interrupted push may have reached the server. Fetch and
inspect both histories before retrying manually.

The lab exercises the push path against a disposable local bare
repository. It never writes to GitHub. Private authentication, GitHub
branch rules and server-side rejection remain unverified in the app.
