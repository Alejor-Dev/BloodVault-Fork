"""Exercise the Git provider on synthetic repositories. Offline by default."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PROJECT = Path(__file__).resolve().parents[1]
BRANCH = "notes/índice"
NOTE = "Home & ideas.md"


def create_lab(root, executable):
    # No inherited Git directory, user configuration, identity or network.
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
    env.update(
        HOME=str(root),
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0",
        GIT_ALLOW_PROTOCOL="file",
        GIT_AUTHOR_NAME="Lab",
        GIT_COMMITTER_NAME="Lab",
        GIT_AUTHOR_EMAIL="lab@example.invalid",
        GIT_COMMITTER_EMAIL="lab@example.invalid",
    )

    def git(folder, *args):
        subprocess.run(
            [executable, *args], cwd=folder, env=env, stdin=subprocess.DEVNULL,
            check=True, timeout=15, stdout=subprocess.DEVNULL,
        )

    def edit(folder, text):
        (folder / NOTE).write_bytes(
            ("---\r\ntags: [lab]\r\n---\r\n[[Índice]] #lab\r\n" + text + "\r\n").encode()
        )
        git(folder, "add", "--", NOTE)
        git(folder, "commit", "-qm", text)

    # An isolated GitHub CLI stand-in. Only the explicit account test can
    # select it. Neither the credential store nor the GitHub API is involved.
    if os.name == "posix":
        fake = root / "cli" / "gh"
        fake.parent.mkdir()
        fake.write_text(f"#!{sys.executable}\n" + r"""
import os, sys
assert 'GH_TOKEN' not in os.environ and 'GITHUB_TOKEN' not in os.environ
assert sys.argv[1:4] == ['api', '--hostname', 'github.com']
args = sys.argv[4:]
if args == ['user', '--jq', '.login']:
    print('test-user')
elif args[0] == 'user/repos?sort=updated&per_page=30&page=1':
    print('test-user/notes\tprivate')
elif args[0] == 'user/repos':
    assert args[1:9] == ['--method', 'POST', '--raw-field', 'name=lab', '--field', 'private=true', '--field', 'auto_init=true']
    print('test-user/lab\tprivate')
else:
    sys.exit(2)
""")
        fake.chmod(0o700)

    # A pre-existing vault with a tracked plugin manifest. Only inert
    # synthetic data is stored here. The lab never installs plugin code.
    vault = root / "obsidian"
    git(root, "init", "-q", "-b", BRANCH, "obsidian")
    files = {
        ".obsidian/app.json": b'{"attachmentFolderPath":"assets"}\n',
        ".obsidian/plugins/obsidian-git/manifest.json": b'{"id":"obsidian-git"}\n',
        ".gitignore": b".trash/\nprivate/\n",
        ".gitattributes": b"*.md text eol=crlf\n*.pdf -text\n*.png -text\n*.mp3 -text\n*.wav filter=lfs\n",
        "Índice.md": b"---\ntags: [lab]\n---\n[[Home]] #lab [PDF](assets/a.pdf) ![[pixel.png]]\n",
        "assets/a.pdf": b"%PDF-1.4\n\x00\xff\r\n%%EOF\n",
        "assets/pixel.png": b"\x89PNG\r\n\x1a\n\x00",
        "unknown.bin": bytes(range(256)),
    }
    for name, content in files.items():
        path = vault / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.replace(b"\n", b"\r\n") if name.endswith(".md") else content)
    git(vault, "add", "--", *files)
    git(vault, "commit", "-qm", "vault backup: desktop")

    seed = root / "seed"
    remote = root / "remote.git"
    git(root, "init", "-q", "-b", BRANCH, "seed")
    (seed / ".obsidian").mkdir()
    (seed / ".obsidian" / "app.json").write_bytes(b"{}\n")
    (seed / ".gitignore").write_bytes(b".trash/\n")
    (seed / "image.bin").write_bytes(bytes(range(256)))
    git(seed, "add", "--", ".obsidian/app.json", ".gitignore", "image.bin")
    edit(seed, "base")
    git(root, "clone", "-q", "--bare", "--no-local", "seed", "remote.git")
    for device in ("A", "B", "C"):
        git(root, "clone", "-q", "--no-local", "-o", "cloud", "remote.git", device)
    git(root, "clone", "-q", "--no-local", "-o", "cloud", str(remote), "download")
    for name in ("incoming", "racing"):
        git(root, "clone", "-q", "--no-local", "-o", "cloud", str(remote), name)
    edit(seed, "remote edit")
    git(remote, "fetch", "-q", str(seed), f"refs/heads/{BRANCH}:refs/heads/{BRANCH}")
    for device in ("A", "B", "C"):
        git(root / device, "fetch", "-q", "cloud")
    for name in ("incoming", "racing"):
        git(root / name, "fetch", "-q", "cloud")
    # Separate upstreams exercise a settings update and a new tracked file
    # that would collide with an ignored, private file on another device.
    for case, filename in (("settings", ".obsidian/app.json"), ("collision", "Local.md")):
        origin = root / (case + ".git")
        writer = root / (case + "-writer")
        target = root / case
        git(root, "clone", "-q", "--bare", "--no-local", str(remote), str(origin))
        git(root, "clone", "-q", "--no-local", "-o", "cloud", str(origin), str(target))
        git(root, "clone", "-q", "--no-local", str(origin), str(writer))
        if case == "collision":
            (target / ".git/info/exclude").write_bytes(b"Local.md\n")
            (target / filename).write_bytes(b"ignored private content\n")
        (writer / filename).write_bytes(b"new remote content\n")
        git(writer, "add", "--", filename)
        git(writer, "commit", "-qm", "incoming " + case)
        git(origin, "fetch", "-q", str(writer), f"refs/heads/{BRANCH}:refs/heads/{BRANCH}")
        git(target, "fetch", "-q", "cloud")
    # Simulate a remote tip behind the last observed commit without a force update.
    git(root, "clone", "-q", "--no-local", "-o", "cloud", str(remote), "rewritten")
    edit(root / "rewritten", "previously observed tip")
    git(root / "rewritten", "update-ref", f"refs/remotes/cloud/{BRANCH}", "HEAD")
    git(root / "A", "merge", "-q", "--ff-only", "@{upstream}")
    edit(root / "A", "local edit")
    edit(root / "C", "concurrent edit")
    for case in ("pending", "nested", "unsafe", "detached", "moves"):
        git(root, "clone", "-q", "--no-local", "-o", "cloud", "remote.git", case)
    (root / "pending" / ".git" / "MERGE_HEAD").write_bytes(b"incomplete\n")
    git(root / "nested", "init", "-q", "inner")
    git(root / "unsafe", "config", "core.fsmonitor", "unexpected-program")
    git(root / "detached", "switch", "-q", "--detach")
    git(root / "moves", "mv", NOTE, "renamed note.md")
    (root / "moves" / "image.bin").unlink()
    (root / "moves" / "new.md").write_bytes(b"new\n")
    (root / "moves" / ".obsidian" / "app.json").write_bytes(b'{"lab":true}\n')
    (root / "download" / "untouched.md").write_bytes(b"work in progress\n")
    # Independent edits at two tips. The tracking ref advances by fetch only.
    upstream = root / "peer"
    mine = root / "resolve"
    git(root, "init", "-q", "-b", BRANCH, "peer")
    original = {"note.md": b"base", "delete.md": b"old", "picture.png": b"\xff\x00",
                "move.md": b"first name", "split.md": b"second name"}
    for name, content in original.items():
        (upstream / name).write_bytes(content)
    git(upstream, "add", "--", *original)
    git(upstream, "commit", "-qm", "common ancestor")
    git(root, "clone", "-q", "--no-local", "-o", "cloud", "peer", "resolve")
    git(mine, "config", "user.name", "Lab")
    git(mine, "config", "user.email", "lab@example.invalid")
    for folder, label in ((upstream, "theirs"), (mine, "mine")):
        git(folder, "mv", "split.md", label + ".md")
        files = ["note.md", "picture.png", "new.md", "delete.md"]
        if folder == mine:
            git(folder, "mv", "move.md", "moved.md")
            files.append("Path.md")
        else:
            files.extend(["move.md", "path.md"])
        for name in files:
            if name == "delete.md" and folder == upstream:
                (folder / name).unlink()
            else:
                data = (label + "-" + name).encode()
                (folder / name).write_bytes(data + (b"\x00\xff" if name == "picture.png" else b""))
        git(folder, "add", "--", *files)
        git(folder, "commit", "-qm", label)
    git(mine, "fetch", "-q", "cloud")
    # Preserve a foreign staged change, an unstaged edit and an ignored file.
    b = root / "B"
    (b / NOTE).write_bytes(b"staged\n")
    git(b, "add", "--", NOTE)
    (b / NOTE).write_bytes(b"not staged\n")
    (b / ".trash").mkdir()
    (b / ".trash" / "old.md").write_bytes(b"ignored\n")


def snapshot(root):
    # Include refs, index, objects, config, hidden and ignored files.
    def transfer_metadata(path):
        # Allow only explicitly exercised changes in writable fixtures.
        if path == Path("racing") / NOTE:
            return True  # A test edits the same file between preview and confirmation.
        if path == Path("incoming") / NOTE:
            return True
        incoming = Path("incoming/.git")
        branch = Path("refs/heads") / BRANCH
        if path in {incoming / p for p in ("ORIG_HEAD", "index", "logs/HEAD", branch, Path("logs") / branch)}:
            return True
        merge = Path("resolve/.git")
        if merge / "objects" in path.parents or path in {
            merge / p for p in ("ORIG_HEAD", "index", "logs/HEAD", branch, Path("logs") / branch)
        }:
            return True
        if path in {Path("resolve") / name for name in
                    ("note.md", "delete.md", "remote.png", "new.md", "theirs.md")}:
            return True
        base = Path("download/.git")
        ref = Path("refs/remotes/cloud") / BRANCH
        return base / "objects" in path.parents or path in (base / ref, base / "logs" / ref)

    return {
        p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
        for p in root.rglob("*") if p.is_file() and not transfer_metadata(p.relative_to(root))
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also run all app tests")
    parser.add_argument("--github", action="store_true", help="also clone the public fork over HTTPS")
    args = parser.parse_args()
    tests = ["blood", "test", "src"]
    if not args.full:
        tests += ["--engine", "native", "-k", "sync lab"]
    git = shutil.which("git")
    if not git:
        raise SystemExit("The sync lab needs Git on PATH.")
    git = str(Path(git).resolve())
    with tempfile.TemporaryDirectory(prefix="BloodVault lab & í ") as tmp:
        root = Path(tmp).resolve()
        create_lab(root, git)
        before = snapshot(root)
        env = dict(os.environ, BV_SYNC_LAB=str(root), BV_SYNC_GIT=git,
                   BV_SYNC_PYTHON=sys.executable, BLOOD_NO_VERDICT_CACHE="1",
                   BV_SYNC_PUBLIC_TEST="yes" if args.github else "no")
        try:
            result = subprocess.run(
                tests,
                cwd=PROJECT, env=env, timeout=180, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True,
            )
            print(result.stdout, end="")
            result.check_returncode()
            if "skipped=0" not in result.stdout or "executed=0 " in result.stdout:
                raise SystemExit("The native lab tests did not run.")
        finally:
            if snapshot(root) != before:
                raise SystemExit("Probe changed the fixture!")
        if (root / "incoming" / NOTE).read_bytes() != (root / "seed" / NOTE).read_bytes():
            raise SystemExit("Fast-forward did not reproduce the remote note.")
        if (root / "racing" / NOTE).read_bytes() != b"late edit\n":
            raise SystemExit("Concurrent edit lost.")
        resolved = root / "resolve"
        if (resolved / "delete.md").exists() or (resolved / "note.md").read_bytes() != b"reviewed\r\n":
            raise SystemExit("Resolution did not match the approved deletion and edit.")
        for dest, src in (("remote.png", "picture.png"), ("new.md", "new.md"), ("theirs.md", "theirs.md")):
            if (resolved / dest).read_bytes() != (root / "peer" / src).read_bytes():
                raise SystemExit("Resolution lost a remote version.")
        if args.github:
            print("Anonymous GitHub clone and fetch passed on the public fork.")
        print(f"A +1/-0, B +0/-1, C +1/-1. All {len(before)} protected files unchanged.")


if __name__ == "__main__":
    main()
