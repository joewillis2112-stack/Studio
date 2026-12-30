"""What does a Claude say that has never seen this library? A lesson it says by itself costs every reader and teaches nobody; one it gets wrong is worth keeping, once something shows it.

  python3 tools/blank.py situations.txt [--ask 3]     a line for each situation ("The light in a render seems off but you can't say why. How do you judge it?"). Never hint at the answer

That they all agree proves nothing: on 2026-12-29 three of three said that two browser tests at once starve each other, and so did this library. Timed, it was wrong. It starts new sessions and uses the user's plan (about 30 cents for 60 situations, three times), so only when the user has said yes to that."""
import concurrent.futures, json, os, re, subprocess, sys, tempfile


def ask(prompt, model='opus'):
    with tempfile.TemporaryDirectory() as d:  # (nowhere near a repo, and no tools: only what it brings with it)
        env = {k: v for k, v in os.environ.items() if k not in ('CLAUDE_PROJECT_DIR', 'CLAUDE_CODE_SESSION_ID')}
        r = subprocess.run(['claude', '-p', prompt, '--model', model, '--tools', '', '--max-budget-usd', '1.5', '--output-format', 'json'], cwd=d, capture_output=True, text=True, timeout=400, stdin=subprocess.DEVNULL, env=env); o = json.loads(r.stdout); return (o if isinstance(o, dict) else o[-1]).get('result', '')


if __name__ == '__main__':
    if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]): sys.exit(__doc__)
    S = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]; n = int(sys.argv[sys.argv.index('--ask') + 1]) if '--ask' in sys.argv else 3
    p = f'Here are {len(S)} situations. For each, say what you would actually do, in at most 40 words, concretely. Number your answers. No introduction, no closing remarks.\n\n' + '\n'.join(f'{i}. {s}' for i, s in enumerate(S, 1))
    with concurrent.futures.ThreadPoolExecutor(n) as x: A = [{int(m[1]): ' '.join(m[2].split()) for m in re.finditer(r'(?ms)^(\d+)\. (.*?)(?=^\d+\. |\Z)', a)} for a in x.map(ask, [p] * n)]
    for i, s in enumerate(S, 1): print(f'{i}. {s}\n' + '\n'.join(f'   - {a.get(i, "(nothing)")}' for a in A))
