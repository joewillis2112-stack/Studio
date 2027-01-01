"""tools/spent.py on a made-up session whose cost is known."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spent


def step(i, held, new, out, *tools): return [json.dumps(dict(type='assistant', message=dict(id=f'm{i}', usage=dict(input_tokens=0, cache_creation_input_tokens=new, cache_read_input_tokens=held, output_tokens=out), content=[dict(type='tool_use', id=f't{i}.{j}', name=n, input=dict(command=c)) for j, (n, c) in enumerate(tools)])))] * 2  # a step is written down more than once


say = lambda t: [json.dumps(dict(type='user', message=dict(content=t)))]
held = [json.dumps(dict(type='attachment', attachment=dict(type='deferred_tools_delta', addedLines=['mcp__Shop__buy_' + 'x' * 40] * 2000 + ['mcp__Used__it'])))]
L = held + say('first') + step(0, 0, 100000, 100) + say('second') + step(1, 100000, 1000, 100, ('mcp__Used__it', '')) + [x for i in range(2, 7) for x in step(i, 101000, 0, 10, ('Bash', 'cd /a && grep -n b c'))] + [x for i in range(7, 10) for x in step(i, 101000, 0, 10, ('Bash', 'sleep 50'))] + step(10, 400000, 0, 10, ('Bash', 'grep a b'), ('Bash', 'ls'))
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 's.jsonl'); open(p, 'w').write('\n'.join(L)); S, h = spent.steps(p); T = '\n'.join(spent.tell(S, h))
bad = [w for w, ok in {
    'a step written down twice counts once': len(S) == 11,
    'the price': round(spent.plain(S[:2])) == 2 * 100000 + 500 + 10000 + 2000 + 500,
    'the job starts where the user last spoke': 'last spoke: 10 steps' in T,
    'looking things up one by one': '5 of them only looked' in T,
    'waiting': '3 only waited' in T,
    'connectors nobody used, and not the one that was': 'Shop' in T and 'Used' not in T,
    'grown long': 'grown long' in T,
    'nothing of what was said': 'second' not in T and 'grep' not in T}.items() if not ok]
print('\n'.join(bad) or 'spent: ok'); sys.exit(bool(bad))
