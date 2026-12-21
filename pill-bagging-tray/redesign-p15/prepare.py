"""Prepare distinct, single-material plates: PETG now, matching PLA later."""
import sys
import json
import zipfile
import numpy as np
from build import ROOT, P12, read, sha

sys.path.insert(0, str(P12 / '../redesign-p8'))
import layout_tools as layout
layout.ROOT = ROOT


def main():
    report = json.loads((ROOT / 'validation/geometry.json').read_text())
    assert report['status'] == 'pass'
    for name, digest in report['source_sha256'].items(): assert sha(ROOT / name) == digest
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for material, label, stem, xy in [
        ('PETG', 'overflow_bilateral_slider_PETG', '01_P15_OVERFLOW_TWO_SPRINGS_ONLY_PETG_NO_BRIM', [100, 80]),
        ('PLA', 'overflow_receiver_PLA_FOR_LATER', '02_P15_OVERFLOW_RECEIVER_ONLY_PLA_FOR_LATER_NO_BRIM', [100, 75])]:
        source = ROOT / 'exports' / (label + '.stl')
        assert sha(source) == manifest['exports_sha256'][source.name]
        m = read(source)
        m.apply_translation(-m.bounds[0])
        m.apply_translation([*xy, 0])
        assert np.all(m.bounds[0] >= 0) and np.all(m.bounds[1] <= [250, 210, 210])
        path = ROOT / 'fit-prints' / (stem + '.stl')
        job = layout.save_job(path, [m])
        model = path.with_suffix('.3mf')
        with zipfile.ZipFile(model) as z: entries = {n: z.read(n) for n in z.namelist()}
        for name in ['3D/3dmodel.model', 'Metadata/Slic3r_PE_model.config']:
            entries[name] = entries[name].replace(b'part_01', label.encode())
        with zipfile.ZipFile(model, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            for name, data in entries.items():
                info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        job.update(material=material, labels=[label], model_3mf_sha256=sha(model),
                   source_sha256={str(source.relative_to(ROOT)): sha(source)},
                   scope='One ' + material + ' object. PETG sample now; matching PLA receiver is a separate later print.')
        (ROOT / ('layouts_' + material.lower() + '.json')).write_text(json.dumps([job], indent=2) + '\n')
        print(stem, flush=True)


if __name__ == '__main__': main()
