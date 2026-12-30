"""A shell waits for something that ends after one second. before: it looks for it by name, and finds itself. after: by the id it was given at the start."""
import subprocess, sys
wait = dict(before='while pgrep -f "sleep 1.03125" > /dev/null; do sleep .1; done', after='while kill -0 $id 2> /dev/null; do sleep .1; done')[sys.argv[1]]
try: subprocess.run(['bash', '-c', f'sleep 1.03125 & id=$!; {wait}; echo over'], timeout=5, check=True); print('done waiting')
except subprocess.TimeoutExpired: print('still waiting, four seconds after it was over'); sys.exit(1)
