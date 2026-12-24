# builds a small repository in tests/repo
rm -rf tests/repo; mkdir -p tests/repo/build tests/repo/sub; cd tests/repo || exit 2
git init -q .; touch build/x.o app.log keep.log sub/a.tmp
printf '# output\nbuild/\n*.log\n!keep.log\n*.pyc\nnode_modules/\n' > .gitignore; printf '*.tmp\n/old\n' > sub/.gitignore
