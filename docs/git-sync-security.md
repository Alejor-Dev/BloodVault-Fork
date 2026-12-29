# Git Sync v0.2 security boundaries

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
| Ssh | Trusted OpenSSH configuration, known host key and non-interactive access |

The caller selects one method. Git receives a fixed helper name or fixed
SSH options with batch mode and strict host key checks. No interactive
sign-in, OAuth, account database or token field is implemented. Manage
sign-in and revocation through the selected system helper or SSH agent.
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
the download. No existing checkout receives a checkout, merge or index write.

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

## Limits

Git receives separate arguments, a replacement environment, disabled hooks
and no terminal input. Local commands discard stderr. Quiet transport
commands classify bounded diagnostics in memory. Raw diagnostics are
never returned to the caller. Treat reported paths and URLs as private.
Command deadlines are five seconds locally and sixty seconds per transport
command. Output limits are 256 bytes for version and branch validation,
16 KiB normally, 64 KiB for configuration and 4 MiB for status and trees.
Cancellation or overflow requests process termination.

These bounds do not cap downloaded objects, disk usage or total traversal
time. The directory scan can be costly on large repositories. Use isolated
test data and a trusted filesystem with no competing writers. This is
not a sandbox for hostile repositories.
