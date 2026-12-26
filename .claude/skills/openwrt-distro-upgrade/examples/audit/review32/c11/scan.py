import json, sys, subprocess, os
root = sys.argv[1]
files = subprocess.run(['git', '-C', root, 'ls-files', '*.json'], capture_output=True, text=True).stdout.split('\n')
bad = 0; n = 0
for f in files:
    if not f: continue
    n += 1
    try:
        json.loads(open(os.path.join(root, f), encoding='utf-8').read())
    except Exception as e:
        bad += 1
        print('NOT VALID JSON:', f, '--', e)
print(root, ': json files', n, 'invalid', bad)
