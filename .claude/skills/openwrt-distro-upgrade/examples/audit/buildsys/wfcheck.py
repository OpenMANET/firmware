# Independent structural reading of the workflows of one tree. Usage: python3 -I wfcheck.py <tree>
import sys, os, yaml, glob
t = sys.argv[1]
d = os.path.join(t, '.github/workflows')
for f in sorted(glob.glob(d + '/*.yml')):
    wf = yaml.safe_load(open(f))
    on = wf.get(True) or wf.get('on')
    trig = list(on.keys()) if isinstance(on, dict) else on
    print(os.path.basename(f), '| triggers:', trig)
    if isinstance(on, dict):
        for k, v in on.items():
            if isinstance(v, dict):
                for kk in ('branches', 'branches-ignore', 'tags', 'paths'):
                    if kk in v: print('    ', k, kk, v[kk])
    for jn, j in wf['jobs'].items():
        if j.get('uses', '').endswith('build-firmware.yml'):
            w = j['with']
            print('     job', jn, 'board=%s target=%s/%s releasepackages=%s cpu_arch=%r secrets=%s' % (w['board'], w['target'], w['subtarget'], w.get('releasepackages', False), w.get('cpu_arch', ''), j.get('secrets')))
        elif 'strategy' in j:
            print('     job', jn, 'matrix', j['strategy'].get('matrix'))
        if 'needs' in j: print('     job', jn, 'needs', j['needs'])
