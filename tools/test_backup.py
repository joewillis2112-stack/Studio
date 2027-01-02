"""Do backups keep what works, refuse what doesn't, and bring back what was lost? On a stand-in for GitHub. python3 tools/test_backup.py"""
import os, re, shutil, subprocess, sys, tempfile
os.environ['STUDIO_BLANK'] = '0'; os.environ['STUDIO_ROOMY'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import lock, test_gate as T
SAID = "60 requests nobody here had seen: about the wrong kind of thing 12% first, 9% of the first five\\n209 questions by strangers: the right lesson first {}%, in the first three 94%, in ten 96%\\n96 of 96 of our own questions answered, about 169 tokens each\\n24 of 24 planted faults caught"
GUEST, NEXT = T.GUEST, T.NEXT


def backup(at, first=84, why='', fail='', who=None): return T.sh(at, 'python3', '-c', f"import sys; sys.path.insert(0, 'tools'); sys.dont_write_bytecode = True; import backup, gate; gate.again = lambda *a: []; backup.tests = lambda: ({[fail] if fail else []!r}, '{SAID.format(first)}'); backup.keep({why!r})", who=who)
def keeper(at, *a, who=None): return T.studio(at, 'keeper', *a, who=who)


def tried(at):
    bad = []; git = lambda *a, who=None: T.sh(at, 'git', *a, who=who).strip(); tree = lambda c, *p: git('ls-tree', '-r', c, '--', *p); push = lambda who=None: T.sh(at, 'git', 'push', '-q', 'origin', 'HEAD:main', who=who); B = 'refs/remotes/origin/backup'
    if "bookkeeper's" not in backup(at, who=GUEST): bad.append('a guest made a backup')
    if 'Not kept' not in backup(at, fail='test_lock.py: got through') or git('rev-parse', '-q', '--verify', B): bad.append('a version that fails its tests was kept')
    o = backup(at)
    if 'kept' not in o or tree(B) != tree('HEAD'): bad.append('the first backup is not what is on main: ' + o[-300:])
    keeper(at, 'record', 'later-1', '--kind', 'trial', '--by', 'tester', '--text', 'Something more was learned.'); o = backup(at)
    if 'origin/main' not in o and 'Commit first' not in o and 'bring this' not in o: T.commit(at, 'more'); o = backup(at)
    T.commit(at, 'more')
    if 'bring this and origin/main together' not in backup(at): bad.append('something nobody else has yet was kept')
    push(); o = backup(at, first=70)
    if 'does worse than the last one' not in o or '84 last time, 70 now' not in o: bad.append('a library that finds less was kept without a word: ' + o[-300:])
    if 'kept' not in backup(at, first=70, why='the strangers\' questions were made harder'): bad.append('it was not kept with a reason either')
    good = git('rev-parse', B); o = keeper(at, 'backups')
    if len(o.strip().split('\n')) != 2: bad.append('the list does not have both: ' + o[-300:])
    # the library is damaged by the one who may: half the lessons gone, the instructions emptied, a tool broken
    T.sh(at, 'bash', '-c', 'git rm -rq library/lessons/film library/lessons/pictures; echo gone > CLAUDE.md; echo "raise SystemExit(9)" > tools/spark.py; echo "# mine" > film/films/newer.py'); T.commit(at, 'a bad day'); T.sh(at, 'git', 'push', '-q', '--no-verify', 'origin', 'HEAD:main')
    if 'Restoring is' not in T.sh(at, 'python3', 'tools/learn.py', 'keeper', 'restore', 'last', 'library', '--because', 'x', who=GUEST) and tree('HEAD', 'library') != tree(git('rev-parse', 'origin/main'), 'library'): bad.append('a guest restored something')
    ledger = open(at + '/proposals/LEDGER.tsv').read(); T.sh(at, 'bash', '-c', 'git fetch -q origin +backup:refs/remotes/origin/backup; git checkout -q refs/remotes/origin/backup -- tools; git add -A'); T.commit(at, 'the programs first, by hand')  # (as the page says to, when the programs are what broke)
    o = keeper(at, 'restore', 'last', 'library', '--because', 'a bad day') + keeper(at, 'restore', 'last', 'workflow', '--because', 'a bad day')
    if tree('HEAD', 'library', 'tools', 'CLAUDE.md', '.claude') != tree(good, 'library', 'tools', 'CLAUDE.md', '.claude'): bad.append('what was lost did not come back as it was: ' + o[-400:])
    if not os.path.exists(at + '/film/films/newer.py') or open(at + '/proposals/LEDGER.tsv').read() != ledger: bad.append('restoring took something else away')
    if 'sound' not in T.studio(at, 'check'): bad.append('the restored library is not sound: ' + T.studio(at, 'check')[-300:])
    p = push(); git('fetch', '-q', 'origin', 'main')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/main'): bad.append('the restored version could not be pushed: ' + p[-300:])
    # the role moves on; an old library must not bring back an old bookkeeper
    keeper(at, 'begin', '--name', 'moss', '--words', 'you keep the library now', who=NEXT); push(NEXT); keeper(at, 'restore', 'last', 'library', '--because', 'to see', who=NEXT)
    if NEXT not in open(at + '/library/KEEPERS.md').read().split('## Before')[0]: bad.append('restoring the library brought the old bookkeeper back')
    push(NEXT); o = backup(at, first=70, who=NEXT)
    if 'kept' not in o: bad.append('the next bookkeeper cannot make a backup: ' + o[-300:])
    if "bookkeeper's" not in backup(at, first=70): bad.append('the one before still makes backups')
    if 'somebody else here, the bookkeeper' not in T.studio(at, 'learn', 'record', 'x-1', '--kind', 'trial', '--by', 'moss', '--text', 'x', who=GUEST): bad.append('a guest signs with the bookkeeper\'s name')
    return bad


if __name__ == '__main__':
    base = tempfile.mkdtemp(); T.stand(base); bad = tried(T.own(base, 'one')); shutil.rmtree(base, ignore_errors=True)
    print('backups keep what works and bring it back' if not bad else 'WRONG:\n  ' + '\n  '.join(bad)); sys.exit(bool(bad))
