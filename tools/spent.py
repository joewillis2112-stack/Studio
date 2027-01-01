"""What a session costs, and where it goes: node studio.mjs spent

Nearly all of it is the conversation itself, read again at every step. So what makes a job cheaper is fewer steps and less held, hardly ever fewer words written. (Counted over 5,500 steps of one session: 42 parts in 43 of all it ever read, it had read before.)

"Plain tokens" puts everything on one scale, what it costs beside a token read for the first time: read again a tenth, kept for the next hour twice, written five times.
Reads the session's own record under ~/.claude/projects and prints counts, never words. The last line fits a record or a piece: cost: ..."""
import collections, glob, json, os, re, sys
LOOK = re.compile(r'\s*(?:cd [^;&|]+(?:;|&&)\s*)?(?:grep|rg|sed -n|cat(?! *>)|head|tail|ls|wc|find|git (?:grep|log|show|diff|status)|node studio\.mjs (?:know|map|guide))\b')
WAIT = re.compile(r'\bsleep \d|\buntil\b')


def steps(path):
    """One dict for each step, in order: what it held, what was new, what it wrote, its tools; `said` where the user spoke before it; and how often each thing that is always held was sent."""
    S, by, said, held = [], {}, False, collections.Counter()
    for l in open(path, encoding='utf8', errors='replace'):
        try: d = json.loads(l)
        except ValueError: continue
        m = d.get('message') or {}; c = m.get('content')
        if d.get('type') == 'user' and not d.get('isMeta') and not d.get('isCompactSummary') and (isinstance(c, str) and not c.startswith('<') or isinstance(c, list) and any(x.get('type') == 'text' for x in c if isinstance(x, dict)) and not any(x.get('type') == 'tool_result' for x in c if isinstance(x, dict))): said = True
        if d.get('type') == 'attachment':
            a = d['attachment']
            if a.get('type') == 'deferred_tools_delta' and a.get('addedLines'): held = collections.Counter(); [held.update({(re.match(r'mcp__(.+?)__', n) or [0, ''])[1]: len(n)}) for n in a['addedLines']]
            if a.get('type') == 'mcp_instructions_delta': [held.update({k: len(t)}) for k, t in zip(a.get('addedNames', []), a.get('addedBlocks', []))]
        u = m.get('usage')
        if d.get('type') != 'assistant' or not u or not m.get('id'): continue
        new = u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0); s = by.get(m['id'])
        if not s: s = by[m['id']] = dict(tools={}, said=said); S.append(s); said = False
        s.update(new=new, again=u.get('cache_read_input_tokens', 0), out=u.get('output_tokens', 0)); s['tools'].update({x.get('id') or x['name']: (x['name'], x.get('input') or {}) for x in c or [] if isinstance(x, dict) and x.get('type') == 'tool_use'})
    return [{**s, 'tools': list(s['tools'].values())} for s in S if s['new'] + s['again']], held


plain = lambda S: sum(.1 * s['again'] + 2 * s['new'] + 5 * s['out'] for s in S)
short = lambda n: f'{n / 1e6:.1f}M' if n >= 1e6 else f'{n / 1e3:.0f}k'


def alone(s, rx):
    """Did this step do that one thing only?"""
    if len(s['tools']) != 1: return False
    name, i = s['tools'][0]; c = i.get('command', ''); return name == 'Read' and rx is LOOK or name == 'Bash' and bool(rx.match(c) if rx is LOOK else rx.search(c))


def tell(S, held):
    last = max((i for i, s in enumerate(S) if s['said']), default=0); job = S[last:]; hold = [s['new'] + s['again'] for s in S]; out = []
    look = sum(alone(s, LOOK) for s in job); wait = sum(alone(s, WAIT) for s in job); used = {m[1] for s in S for n, _ in s['tools'] if (m := re.match(r'mcp__(.+?)__', n))}
    out.append(f'The session: {len(S)} steps, {short(plain(S))} plain tokens; {100 * .1 * sum(s["again"] for s in S) / plain(S):.0f}% of that is the conversation read again. Held: {short(hold[0])} at the start, {short(sum(hold) / len(hold))} on average, {short(hold[-1])} now.')
    out.append(f'Since the user last spoke: {len(job)} steps, {short(plain(job))}. One more step costs {short(.1 * hold[-1])} before it does anything.')
    if look > 3: out.append(f'{look} of them only looked something up, one thing at a time: ask for all you need in one go.')
    if wait > 2: out.append(f'{wait} only waited: run it in the background, you are woken when it ends.')
    idle = {k: v for k, v in held.items() if k and re.sub(r'\W', '_', k) not in {re.sub(r'\W', '_', u) for u in used} and not k.startswith(('Claude_', 'claude-', 'claude_'))}
    if sum(idle.values()) > 20000: out.append(f'About {short(sum(idle.values()) / 3.3)} of what is always held are {len(idle)} connectors nobody used here: {", ".join(k for k, _ in sorted(idle.items(), key=lambda x: -x[1])[:6])} ... Only the user can turn them off (claude.ai/customize/connectors).')
    if hold[-1] > 350e3: out.append('It has grown long. Another subject is cheaper in a new session.')
    return out + [f'cost: {len(job)} steps, {short(plain(job))} plain tokens, {short(sum(s["out"] for s in job))} written']


if __name__ == '__main__':
    P = sys.argv[1:] or sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')), key=os.path.getmtime)[-1:]
    if not P: sys.exit('No record of a session here (~/.claude/projects).')
    S, held = steps(P[0]); print('\n'.join(tell(S, held)) if S else 'Nothing in it yet.')
