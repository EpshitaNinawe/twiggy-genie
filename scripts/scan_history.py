"""Read-only, heuristic. Keys, private material and URLs are never printed."""
from subprocess import check_output
from pathlib import Path
import re
from scan import pattern

def git(*args):
    return check_output(["git",*args])

def check(data):
    return bool(pattern.search(data) or re.search(
        r"(?:sk-(?:proj-)?[\w-]{30,}|AKIA[A-Z0-9]{16}|github_pat_[\w]{50,}|postgres(?:ql)?(?:\+psycopg)?://[^:/\s]+:(?!CHANGE_ME|temporary-ci)[a-zA-Z0-9_-]{12,}@)",data
    ))

blobs=git("rev-list","--objects","--all","--reflog").splitlines()
objects={line.split(b" ",1)[0] for line in blobs}
tracked=git("ls-files","-z").decode().split("\0")
count=0
alerts=0
for line in git("log","--all","--format=%B").decode(errors="replace").splitlines():
    if check(line):alerts+=1
for filename in filter(None,tracked):
    file=Path(filename)
    if file.exists() and file.is_file() and check(file.read_text(encoding="utf8",errors="ignore")):alerts+=1
import subprocess
with subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
    for oid in objects:
        p.stdin.write(oid+b"\n")
        p.stdin.flush()
        header=p.stdout.readline().split()
        payload=p.stdout.read(int(header[2])+1)
        if header[1]==b"blob":
            count+=1
            if check(payload.decode("utf8","ignore")):alerts+=1
    p.stdin.close()
print(len(tracked)-1,"tracked paths,",count,"historical blobs,",alerts,"alerts")
if alerts:raise SystemExit(1)
