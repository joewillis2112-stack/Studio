"""Ten jobs that say what they want, done by new instances, and put side by side with the same jobs done without any library (library/bench/DUELS.tsv). before: every request came with a push away from the first idea. after: without it. How often was the picture chosen?"""
import collections, os, sys
who = dict(before='now', after='plain')[sys.argv[1]]; jobs = collections.defaultdict(list)
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bench', 'DUELS.tsv'), encoding='utf-8').read().strip().split('\n')[1:]:
    _, a, b, job, won, of, *_ = l.split('\t')
    if (a.split('.')[0], b.split('.')[0]) == ('none', who): jobs[job].append(int(won) / int(of))
share = 100 * sum(sum(v) / len(v) for v in jobs.values()) / len(jobs)
print(f'chosen {share:.0f}% of the time over no library at all, {len(jobs)} jobs' + (', no worse' if share >= 50 else '')); sys.exit(share < 50)
