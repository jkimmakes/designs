"""Arrange the two matched P13 PETG retention sliders; keep the PLA job intact."""
import hashlib
import json
import sys
import zipfile

from build import ROOT, np, base
read = base.read

sys.path.insert(0, str(ROOT / '../redesign-p8'))
import layout_tools as layout
layout.ROOT = ROOT


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    geometry = json.loads((ROOT / 'validation/geometry.json').read_text())
    assert geometry['status'] == 'pass'
    for name, expected in geometry['source_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    parts, labels, source_hashes = [], [], {}
    for name, xy in [('daily_slider_PETG', [25, 25]), ('overflow_slider_PETG', [75, 25])]:
        source = ROOT / 'exports' / (name + '.stl')
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert digest == manifest['exports_sha256'][source.name]
        source_hashes[str(source.relative_to(ROOT))] = digest
        mesh = read(source)
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0
        assert len(mesh.split()) == 1
        mesh.apply_translation(-mesh.bounds[0])
        mesh.apply_translation([*xy, 0])
        assert np.all(mesh.bounds[0] >= 0) and np.all(mesh.bounds[1] <= [250, 210, 210])
        parts.append(mesh)
        labels.append(name)
    assert parts[0].bounds[1][0] + 5 < parts[1].bounds[0][0]
    path = ROOT / 'fit-prints/02_P13_MATCHING_SLIDERS_ONLY_PETG_NO_BRIM.stl'
    job = layout.save_job(path, parts)
    model = path.with_suffix('.3mf')
    with zipfile.ZipFile(model) as z:
        entries = {name: z.read(name) for name in z.namelist()}
    for i, label in enumerate(labels, 1):
        for name in ['3D/3dmodel.model', 'Metadata/Slic3r_PE_model.config']:
            entries[name] = entries[name].replace(f'part_{i:02}'.encode(), label.encode())
    with zipfile.ZipFile(model, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in entries.items():
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, content)
    job.update(material='PETG', labels=labels, source_sha256=source_hashes,
               model_3mf_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
               scope='Two short moving retention samples matched to the P12 PLA receivers. No PLA parts.')
    (ROOT / 'layouts_petg.json').write_text(json.dumps([job], indent=2) + '\n')
    print(json.dumps({'labels': labels, 'part_bounds': job['part_bounds']}), flush=True)


if __name__ == '__main__':
    main()
