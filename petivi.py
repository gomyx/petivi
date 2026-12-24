#!/usr/bin/env python3
"""Find patterns in .gitignore files that match nothing in a git working folder."""
import argparse, os, subprocess, sys


def patterns(path):
    """Yield (line number, pattern) as git reads them: no blanks, no comments."""
    with open(path, encoding="utf-8-sig", errors="surrogateescape") as f:
        for number, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if line.strip() and not line.startswith("#"):
                yield number, line


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="?", default=".", help="top folder of a git repository (default: here)")
    a = p.parse_args(argv)
    if not os.path.exists(os.path.join(a.folder, ".git")):
        print(f"{a.folder}: not the top folder of a git repository", file=sys.stderr)
        return 2
    paths, ignores = [], []
    for folder, dirs, files in os.walk(a.folder):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        rel = os.path.relpath(folder, a.folder)
        paths += [os.path.normpath(os.path.join(rel, n)) for n in dirs + files if n != ".git"]
        if ".gitignore" in files:
            ignores.append(os.path.normpath(os.path.join(rel, ".gitignore")))
    if not ignores:
        print("no .gitignore files", file=sys.stderr)
        return 0
    # git itself decides which pattern applies to each path
    done = subprocess.run(["git", "-C", a.folder, "check-ignore", "-v", "-z", "--no-index", "--stdin"],
                          input="\0".join(paths).encode("utf-8", "surrogateescape"), capture_output=True)
    if done.returncode > 1:
        print(done.stderr.decode(errors="replace").strip(), file=sys.stderr)
        return 2
    out = done.stdout.decode("utf-8", "surrogateescape").split("\0")
    used = {(os.path.normpath(out[i]), int(out[i + 1])) for i in range(0, len(out) - 3, 4) if out[i]}
    # git does not read a .gitignore inside a folder that is ignored itself
    ignored = {os.path.normpath(out[i + 3]) for i in range(0, len(out) - 3, 4) if out[i] and not out[i + 2].startswith("!")}

    def read_by_git(name):
        folder = os.path.dirname(name)
        while folder:
            if folder in ignored:
                return False
            folder = os.path.dirname(folder)
        return True

    unused = 0
    for name in sorted(filter(read_by_git, ignores)):
        for number, pattern in patterns(os.path.join(a.folder, name)):
            if (name, number) not in used:
                unused += 1
                print(f"{name}:{number}: {pattern}")
    return 1 if unused else 0


if __name__ == "__main__":
    sys.exit(main())
