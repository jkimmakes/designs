import sys
import json
import subprocess
from build import ROOT, P12, sha
sys.path.insert(0, str(P12 / '../redesign-p8'))
from design import command

(ROOT / 'renders').mkdir(exist_ok=True)
views = []
for name, scene, angle in [('spring_side_a', 'part', [58, 0, 30]),
                           ('spring_side_b', 'part', [58, 0, 210]),
                           ('matching_receiver', 'receiver', [55, 0, 30])]:
    out = ROOT / 'renders' / (name + '.png')
    run = subprocess.run(command() + ['--render', '--backend', 'Manifold', '--colorscheme', 'Tomorrow',
        '--imgsize', '1200,900', '--autocenter', '--viewall', '--projection', 'o',
        '--camera', '0,0,0,' + ','.join(map(str, angle)) + ',300', '-D', f'scene="{scene}"',
        '-o', str(out), str(ROOT / 'inspection.scad')], capture_output=True, text=True)
    out.with_suffix('.log').write_text(run.stdout + run.stderr)
    assert run.returncode == 0 and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr, run.stderr
    views.append({'file': out.name, 'sha256': sha(out)})
    print(name, flush=True)
(ROOT / 'renders/manifest.json').write_text(json.dumps(views, indent=2) + '\n')
