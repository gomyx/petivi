# petivi: find gitignore patterns that match no files

Finds the patterns in .gitignore files that match no files. Old entries pile up as tools come and go, and a pattern with a typo looks exactly like one that works.

petivi is one Python file with no dependencies. Copy `petivi.py` anywhere and run it with Python 3.9 or newer.

## Check a repository

The sample script creates a small repository to try it on.

```sh
$ sh tests/make.sh; cat tests/repo/.gitignore
# output
build/
*.log
!keep.log
*.pyc
node_modules/
$ python3 petivi.py tests/repo; rm -rf tests/repo
.gitignore:5: *.pyc
.gitignore:6: node_modules/
sub/.gitignore:2: /old
```

`.gitignore` files in subfolders are checked as well, except inside ignored folders such as node_modules, where git does not read them.

## Read the result with care

A pattern for build output matches nothing in a fresh clone. Run your build and your tests first, and keep the entries that protect secrets, such as .env, even when no such file exists today.

## How it works

It lists every file and folder of the repository and asks `git check-ignore` which pattern applies to each. A pattern that git never names is printed with its file and line. So nothing here imitates the matching rules, which are easy to get wrong: a slash at the front, a slash at the end and two stars all change what a pattern means. Nothing in your repository is changed.

## Exit codes

For use in scripts: 0 when every pattern matches something, 1 when some match nothing, 2 when the folder is not the top of a git repository.

## Get it

```sh
git clone https://github.com/gomyx/petivi
cd petivi
python3 petivi.py -h
```

## Options

```text
usage: petivi.py [-h] [folder]

Find patterns in .gitignore files that match nothing in a git working folder.

positional arguments:
  folder      top folder of a git repository (default: here)

options:
  -h, --help  show this help message and exit
```

## Limits

- Git decides what matches, so the rules are exactly those of your git version. It must be installed.
- When two patterns match a file, git names only the last one, and inside an ignored folder it names the pattern of the folder. The other is listed as unused, and can be needed again if the last one is removed.
- .git/info/exclude and your global ignore file are not listed.
- Files that are tracked already are included, although git keeps tracking them whatever the pattern says.
- Start it in the top folder of the repository, or name that folder. In any other place it stops with exit code 2 instead of giving a list that means nothing.

## Tests

`tests/run.sh` runs the commands in `tests/cases.txt`, good input and bad, and compares what petivi prints and its exit code with `tests/expected.txt`.

```sh
sh tests/run.sh
```
