import json
import subprocess
from build import ROOT, sha

views = []
for name, scene, angle in [('assembly', 'assembly', [43, 0, 25]),
                           ('ramp_dividers', 'ramps', [55, 0, 25]),
                           ('ramp_dividers_reverse', 'ramps', [60, 0, 205]),
                           ('overflow_outside', 'overflow', [48, 0, 240]),
                           ('overflow_inside', 'overflow', [60, 0, 55]),
                           ('removed', 'removed', [43, 0, 25])]:
    out = ROOT / 'renders' / (name + '.png')
    run = subprocess.run(['arch', '-x86_64', '/opt/homebrew/bin/openscad',
        '--render', '--backend', 'Manifold', '--colorscheme', 'Tomorrow',
        '--imgsize', '1600,1100', '--autocenter', '--viewall', '--projection', 'o',
        '--camera', '0,0,0,' + ','.join(map(str, angle)) + ',300', '-D', f'scene="{scene}"',
        '-o', str(out), str(ROOT / 'inspection.scad')], capture_output=True, text=True)
    out.with_suffix('.log').write_text(run.stdout + run.stderr)
    assert run.returncode == 0 and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr, run.stderr
    views.append({'file': out.name, 'sha256': sha(out)})
    print(name, flush=True)
(ROOT / 'renders/manifest.json').write_text(json.dumps(views, indent=2) + '\n')
