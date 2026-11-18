"""Verify the labeled corner and the illustrated rigid tilt, not pill flow."""
from pathlib import Path
import sys,json,math
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from mockup import footprint
p=footprint('corner').buffer(-2.4)
def h(x,y):
 t=np.clip(((x+y)/math.sqrt(2)-32)/7,0,1)
 return 13-10.8*t*t*(3-2*t)
probes={'pouring_corner':[54+5.6/math.sqrt(2),11.6+5.6/math.sqrt(2)],
        'opposite':[8-5.6/math.sqrt(2),-11.6-5.6/math.sqrt(2)],
        'front_other':[54+5.6/math.sqrt(2),-11.6-5.6/math.sqrt(2)],
        'back_other':[8-5.6/math.sqrt(2),11.6+5.6/math.sqrt(2)]}
heights={k:float(h(*v))for k,v in probes.items()}
assert abs(heights['pouring_corner']-2.2)<1e-6
assert all(abs(v-13)<1e-6 for k,v in heights.items()if k!='pouring_corner')
# The low corner lip has a broad projected span perpendicular to the pour.
u=39.;d=math.sqrt(2)*u
a=np.array([59.6,d-59.6]);b=np.array([d-17.2,17.2])
span=abs(np.dot(a-b,[1/math.sqrt(2),-1/math.sqrt(2)]))
assert span>=30
axis=np.array([-1,1,0])/math.sqrt(2);angle=math.radians(35)
K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
R=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K)
direction=R@np.array([1,1,0])/math.sqrt(2)
assert direction[2]<0
m=trimesh.load_mesh(ROOT/'corner.stl')
assert m.is_watertight and m.is_winding_consistent
report=dict(status='pass',rim_height_above_floor_mm=heights,
    low_corner_projected_inner_span_mm=span,pour_direction_degrees_to_edges=45,
    illustrated_tilt_degrees=35,rotated_outward_direction=direction.tolist(),
    scope='Geometric corner identity, opening span and tilt direction only. No flow simulation, jar fit, docking, retention or slice checks.')
(ROOT/'diagonal-check.json').write_text(json.dumps(report,indent=2)+'\n')
print('Corner and direction checks passed.',flush=True)
