import json
import subprocess
from build import ROOT, PROJECT, sha

command = ['arch', '-x86_64', '/opt/homebrew/bin/openscad']
views = []
for name, scene, angle in [('assembly', 'assembly', [43, 0, 25]),
                           ('entry', 'entry', [56, 0, 30]),
                           ('scoop_original_shape', 'scoop', [55, 0, 30]),
                           ('overflow', 'overflow', [57, 0, 235]),
                           ('removable', 'removed', [43, 0, 25])]:
    out = ROOT / 'renders' / (name + '.png')
    run = subprocess.run(command + ['--render', '--backend', 'Manifold', '--colorscheme', 'Tomorrow',
        '--imgsize', '1600,1100', '--autocenter', '--viewall', '--projection', 'o',
        '--camera', '0,0,0,' + ','.join(map(str, angle)) + ',300', '-D', f'scene="{scene}"',
        '-o', str(out), str(ROOT / 'inspection.scad')], capture_output=True, text=True)
    out.with_suffix('.log').write_text(run.stdout + run.stderr)
    assert run.returncode == 0 and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr, run.stderr
    views.append({'file': out.name, 'sha256': sha(out)})
    print(name, flush=True)
(ROOT / 'renders/manifest.json').write_text(json.dumps(views, indent=2) + '\n')
