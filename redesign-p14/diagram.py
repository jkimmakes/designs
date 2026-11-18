"""Draw actual mesh sections to explain the axial contact change."""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Patch
from build import ROOT, P12, base, read, solid, components, sha


def section(ax, part, half_width, color, zorder):
    paths = []
    for poly in part.slice(3.).to_polygons():
        points = np.asarray(poly, dtype=float).copy()
        points[:, 1] += half_width
        points = np.vstack([points, points[0]])
        codes = [Path.MOVETO] + [Path.LINETO] * (len(points) - 2) + [Path.CLOSEPOLY]
        paths.append(Path(points, codes))
    ax.add_patch(PathPatch(Path.make_compound_path(*paths), facecolor=color,
                           edgecolor='white', lw=.5, zorder=zorder))


def main():
    report = json.loads((ROOT / 'validation/geometry.json').read_text())
    assert report['status'] == 'pass'
    fig, axes = plt.subplots(2, 2, figsize=(12, 6.7), facecolor='#fafafa')
    fig.suptitle('Taking up front-to-back play', x=.06, y=.97, ha='left',
                 fontsize=20, fontweight='bold', color='#222222')
    for row, family in enumerate(['daily', 'overflow']):
        rigid, new_leaf = components(family)
        old_leaf = solid(read(P12 / 'exports' / f'{family}_spring_INSPECTION.stl'))
        case = solid(read(P12 / 'exports' / f'{family}_receiver_PLA.stl'))
        d0 = report['checks'][family]['centered_closed_contact_deflection_mm']
        half = base.C[family]['width'] / 2
        for col, leaf in enumerate([old_leaf, base.flex(new_leaf, d0 + .005, family)]):
            ax = axes[row, col]
            ax.set_facecolor('#fafafa')
            section(ax, case, half, '#b8bdc3', 1)
            section(ax, rigid, half, '#292b2e', 2)
            section(ax, leaf, half, '#d67522', 3)
            ax.set_xlim(18, 38)
            ax.set_ylim(-4.2, 4.5)
            ax.set_aspect('equal')
            ax.set_axis_off()
            ax.set_title(f'{family.capitalize()} — ' + ('current P12' if col == 0 else 'revised P14'),
                         loc='left', fontsize=13, pad=10, color='#222222')
            front = base.P['pocket_u0'] + base.C[family]['retention_offset_u']
            if col == 0:
                gap = report['checks'][family]['old_free_axial_translation_mm']
                ax.annotate('', xy=(front, -.32), xytext=(front + gap, -.32),
                            arrowprops=dict(arrowstyle='<->', color='#8b4010', lw=1.4), zorder=4)
                ax.text(front - 1., -2.9, f'{gap:.2f} mm free travel', color='#8b4010', fontsize=11)
            else:
                ax.annotate('Seated contact', xy=(front, -base.C[family]['clearance']),
                            xytext=(front - 4.5, -2.9), color='#8b4010', fontsize=11,
                            arrowprops=dict(arrowstyle='->', color='#8b4010', lw=1.2), zorder=4)
    # Keep both families at the same displayed scale; local U differs only
    # by the existing overflow retention offset, not by the new design.
    axes[1, 0].set_xlim(14, 34)
    axes[1, 1].set_xlim(14, 34)
    fig.text(.06, .10, '← Pull out                         Slide in →', fontsize=11, color='#4b5058')
    fig.legend(handles=[Patch(facecolor='#b8bdc3', label='Existing PLA receiver'),
                        Patch(facecolor='#292b2e', label='Unchanged rigid part'),
                        Patch(facecolor='#d67522', label='PETG spring')],
               loc='lower right', bbox_to_anchor=(.96, .07), ncol=3, frameon=False, fontsize=10)
    fig.text(.06, .035, 'Actual mesh sections at 3 mm. Revised spring shown bent into its nominal seated pose; physical fit and force remain untested.',
             fontsize=8.5, color='#626871')
    fig.subplots_adjust(left=.06, right=.97, top=.86, bottom=.17, wspace=.12, hspace=.40)
    (ROOT / 'renders').mkdir(exist_ok=True)
    out = ROOT / 'renders/axial_contact_comparison.png'
    fig.savefig(out, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    (ROOT / 'renders/manifest.json').write_text(json.dumps({
        'file': out.name, 'sha256': sha(out), 'geometry_report_sha256': sha(ROOT / 'validation/geometry.json'),
        'source_sha256': sha(ROOT / 'diagram.py')}, indent=2) + '\n')
    print(out.name, flush=True)


if __name__ == '__main__':
    main()
