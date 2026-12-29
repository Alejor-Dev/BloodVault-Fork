# Sharing Markdown with Obsidian

Use a different working copy on each device. Keep recovery files outside
the vault and other sync services. Check remote visibility, local Git
identity, branch, tracking ref and ignored files separately on every
device. Prefer a private repository. Use test notes first.

Disable automatic sync in one client before enabling it in another.

1. Finish saving in the active editor. Pause other synchronization
   clients, including scheduled Obsidian Git tasks, before switching.
2. Check status and fetch on the receiving device. Review incoming
   changes. Stop if the checkout is dirty or both histories advanced.
3. Inspect excluded paths and any open tabs before confirming. A move
   may appear as separate add and delete operations. Review both.
4. Check the resulting notes and links before continuing on a different
   device. Keep independent backups and verify the remote tip separately.
   Local commits and conflict resolutions can remain local.

The default policy selects Markdown. Supported pictures and deletions
require opt-in. Hidden files, including Obsidian settings and plugin
directories, are outside the panel's synchronization policy. A tracked
incoming change to a protected file can block the whole update. The
panel leaves Git configuration and ignore rules to the repository owner.

The GitHub wizard can clone tracked Obsidian settings after explicit
permission. This does not enroll those files in sync. Repositories tracking
`.obsidian/plugins` cannot be cloned through the wizard. Import copies
Markdown only and preserves the original text, including relative links.
Check paths and missing assets before moving to the new vault.

The [lab](git-sync.md) checks synthetic CRLF text, frontmatter, wikilinks,
tags, binary files and protected settings across independent clones. It
does not run Obsidian, Obsidian Git, mobile clients or a simultaneous
writer. These checks provide no guarantee of live client interoperability.
