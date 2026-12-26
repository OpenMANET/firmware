# Structural check of the 25.12 CI files for the port's CI commit (no actionlint).
# Decisions: D-C1 (b) raven stays out; D-C2 PR path filters; D-C4 branch `25.12`.
# Checks: the YAML parses; every call of build-firmware.yml passes only declared
# inputs, of the right type, and all required ones; every `needs` names a job;
# the APK key step has 4.13's condition, secret and place, and no usign line is
# left; no two artifacts of a release run share a name; each PR workflow watches
# the files openmanet_setup.sh reads for its board; the four upstream workflows
# skip pushes to `25.12`.
# Usage: python3 -I check-workflows.py <proposed dir> <current .github/workflows dir>
# A file in the proposed dir replaces the current one of the same name.
import sys, os, yaml
prop, cur = sys.argv[1], sys.argv[2]
def path(f):
    p = os.path.join(prop, f)
    return p if os.path.exists(p) else os.path.join(cur, f)
def load(f):
    return yaml.safe_load(open(path(f)))
def on_(wf):
    return wf.get(True) or wf.get('on')      # PyYAML reads the key `on` as True
errors = []
bf = load('build-firmware.yml')
call = on_(bf)['workflow_call']
inputs, secrets = call['inputs'], call['secrets']
print('build-firmware.yml from', os.path.dirname(path('build-firmware.yml')))
print('  inputs:', ', '.join(f"{k}({v['type']}{', required' if v.get('required') else ''})" for k, v in inputs.items()))
print('  secrets:', ', '.join(secrets))
if set(secrets) != {'APK_SIGNING_KEY'}: errors.append(f'secrets are {list(secrets)}')
steps = bf['jobs']['build']['steps']
names = [s.get('name') or '' for s in steps]
key = steps[names.index('Install APK signing key')]
if key.get('if') != 'inputs.releasepackages': errors.append(f"key step condition is {key.get('if')}")
if key['env'].get('APK_SIGNING_KEY') != '${{ secrets.APK_SIGNING_KEY }}': errors.append('key step env')
cfg = next(i for i, n in enumerate(names) if n.startswith('Configure build'))
if not cfg < names.index('Install APK signing key') < names.index('Download dependencies'): errors.append('key step order')
text = open(path('build-firmware.yml')).read()
for w in ('USIGN', 'key-build', 'usign'):
    if w in text: errors.append(f'build-firmware.yml still mentions {w}')
typ = {'string': str, 'boolean': bool}
pr_files = ['build-pr-bcm2710.yml', 'build-pr-bcm2711.yml', 'build-pr-halowlink2.yml', 'build-pr-hd01v2.yml', 'build-pr-venice.yml']
for f in ['build-release.yml'] + pr_files:
    wf = load(f)
    jobs = wf['jobs']
    for jn, j in jobs.items():
        for n in ([j['needs']] if isinstance(j.get('needs'), str) else j.get('needs', [])):
            if n not in jobs: errors.append(f'{f}:{jn} needs unknown job {n}')
        if j.get('uses') != './.github/workflows/build-firmware.yml':
            continue
        w = j.get('with', {})
        for k, v in w.items():
            if k not in inputs: errors.append(f'{f}:{jn} passes undeclared input {k}')
            elif not isinstance(v, typ[inputs[k]['type']]): errors.append(f'{f}:{jn} input {k} has type {type(v).__name__}')
        for k, v in inputs.items():
            if v.get('required') and k not in w: errors.append(f'{f}:{jn} misses required input {k}')
        print(f"{f:24s} {jn:18s} board={w['board']:12s} releasepackages={w.get('releasepackages', False)!s:5s} cpu_arch={w.get('cpu_arch', '')!r} secrets={j.get('secrets')}")
        if f in pr_files:
            b = w['board']
            paths = on_(wf)['pull_request']['paths']
            for need in (f'boards/{b}/**', 'boards/common/**', f'patches/{b}/**', 'scripts/openmanet_setup.sh'):
                if need not in paths: errors.append(f'{f} does not watch {need}')
            if 'raven' in b: errors.append(f'{f} builds raven (D-C1 (b))')
rel = load('build-release.yml')['jobs']
builds = sorted(k for k, j in rel.items() if j.get('uses') == './.github/workflows/build-firmware.yml')
if any(rel[k]['with']['board'] == 'raven' for k in builds): errors.append('raven is in the release (D-C1 (b))')
if sorted(rel['release']['needs']) != builds: errors.append('release job does not wait for every build')
arts = {}
for k in builds:
    w = rel[k]['with']
    ns = [f"firmware-{w['board']}"]
    if w.get('releasepackages'):
        ns.append(f"packages-targets-{w['target']}--{w['subtarget']}")
        if w.get('cpu_arch'): ns.append(f"packages-arch-{w['cpu_arch']}")
    for a in ns:
        arts.setdefault(a, []).append(k)
dups = {a: ks for a, ks in arts.items() if len(ks) > 1}
print('artifacts per release run:', len(arts), '; duplicate names:', dups or 'none')
if dups: errors.append(f'duplicate artifact names {dups}')
for f in ('kernel.yml', 'toolchain.yml', 'tools.yml', 'push-containers.yml'):
    bi = on_(load(f))['push'].get('branches-ignore')
    print(f'{f:24s} push branches-ignore: {bi}')
    if bi != ['25.12']: errors.append(f'{f} branches-ignore is {bi}')
print('ERRORS:', errors or 'none')
sys.exit(1 if errors else 0)
