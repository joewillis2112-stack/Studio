"""What does a Claude say that has never seen this library? A lesson it says by itself costs every reader and teaches nobody; one it gets wrong is worth keeping, once something shows it.

  python3 tools/blank.py situations.txt [--ask 3]     a line for each situation ("The light in a render seems off but you can't say why. How do you judge it?"). Never hint at the answer

The gate asks it of every new lesson (`said`): what two of three say by themselves stays out, unless it speaks up when the mistake is typed. Knowing isn't using: all three knew that `pgrep -f` finds itself (2026-12-29), and the next day a new bookkeeper waited ten minutes on one.
The one asked is the one who reads here: every commit so far is signed by an Opus, so that is who is asked.

That they all agree proves nothing: on 2026-12-29 three of three said that two browser tests at once starve each other, and so did this library. Timed, it was wrong. It starts new sessions and uses the user's plan (about 30 cents for 60 situations, three times), so only when the user has said yes to that."""
import concurrent.futures, hashlib, json, os, re, subprocess, sys, tempfile
READER = 'opus'


class Nobody(Exception): 'No answer: no network, no plan left, or no `claude` here.'


def ask(prompt, model=READER):
    with tempfile.TemporaryDirectory() as d:  # (nowhere near a repo, and no tools: only what it brings with it)
        env = {k: v for k, v in os.environ.items() if k not in ('CLAUDE_PROJECT_DIR', 'CLAUDE_CODE_SESSION_ID')}
        r = subprocess.run(['claude', '-p', prompt, '--model', model, '--tools', '', '--max-budget-usd', '1.5', '--output-format', 'json'], cwd=d, capture_output=True, text=True, timeout=400, stdin=subprocess.DEVNULL, env=env); o = json.loads(r.stdout); return (o if isinstance(o, dict) else o[-1]).get('result', '')



def said(claim, body, asks, note=None, n=3):
    """(how many of n say it unasked, what they said). They get the lesson's own questions and never the lesson; one more, who has both, says which of the answers amount to it. Remembered in `note`, so that nobody is asked twice."""
    key = hashlib.sha1('|'.join([claim, body, *asks, READER, str(n)]).encode()).hexdigest()[:16]
    try: old = json.load(open(note)) if note else {}
    except (OSError, ValueError): old = {}
    if key in old: return tuple(old[key])
    q = '\n'.join(f'- {a}' for a in asks[:4]); it = lambda p: ask(p) or (_ for _ in ()).throw(Nobody('it said nothing'))
    try:
        with concurrent.futures.ThreadPoolExecutor(n) as x: A = list(x.map(it, [f'You make films, photographs, games and screens with code (Blender, three.js, HTML), alone in a Linux container. Somebody asks you:\n{q}\nSay what you would do, concretely, in at most 80 words.'] * n))
        if any(re.search(r"hit your .{0,20}limit", a) for a in A): raise Nobody('the plan has nothing left for now')
        v = it(f'A lesson:\n{claim}. {body}\n\n' + '\n\n'.join(f'Answer {i}:\n{a}' for i, a in enumerate(A, 1)) + '\n\nFor each answer: would somebody who follows it already do what the lesson says, the part that matters in it? One line each, "1 yes" or "1 no", nothing else.')
    except (OSError, ValueError, subprocess.TimeoutExpired) as e: raise Nobody(str(e)[:120])
    V = {int(a): b.lower() == 'yes' for a, b in re.findall(r'(?im)^\W*(\d+)\W+(yes|no)\b', v)}
    if len(V) < n: raise Nobody('the one who compares them gave no answer')
    old[key] = [sum(V.values()), ' | '.join(' '.join(a.split())[:160] for a in A)]
    if note:
        try: json.dump(old, open(note, 'w'))
        except OSError: pass
    return tuple(old[key])


if __name__ == '__main__':
    if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]): sys.exit(__doc__)
    S = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]; n = int(sys.argv[sys.argv.index('--ask') + 1]) if '--ask' in sys.argv else 3
    p = f'Here are {len(S)} situations. For each, say what you would actually do, in at most 40 words, concretely. Number your answers. No introduction, no closing remarks.\n\n' + '\n'.join(f'{i}. {s}' for i, s in enumerate(S, 1))
    with concurrent.futures.ThreadPoolExecutor(n) as x: A = [{int(m[1]): ' '.join(m[2].split()) for m in re.finditer(r'(?ms)^(\d+)\. (.*?)(?=^\d+\. |\Z)', a)} for a in x.map(ask, [p] * n)]
    for i, s in enumerate(S, 1): print(f'{i}. {s}\n' + '\n'.join(f'   - {a.get(i, "(nothing)")}' for a in A))
