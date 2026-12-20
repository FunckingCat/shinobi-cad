"""Check exported base independently of the in-memory CadQuery assembly."""
from collections import Counter
import csv
import struct
import cadquery as cq
import numpy as np
from layout import OUT, D


def mesh(path):
    with path.open('rb') as f:
        f.seek(80)
        n, = struct.unpack('<I', f.read(4))
        faces = np.fromfile(f, dtype=[('normal', '<3f'), ('points', '<9f'), ('attr', '<u2')])
    assert len(faces) == n and n > 0
    points = faces['points'].astype(float).reshape(-1, 3, 3)
    verts, ids = np.unique(points.reshape(-1, 3), axis=0, return_inverse=True)
    edges = Counter()
    for a, b, c in ids.reshape(-1, 3):
        edges.update(((a,b), (b,c), (c,a)))
    assert all(a != b and count == edges[b,a] == 1 for (a,b), count in edges.items()), 'open or non-manifold STL'
    a,b,c = points.transpose(1,0,2)
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1) > 0)
    assert abs(verts[:,2].min()) < .0001
    volume = np.einsum('ij,ij->', a, np.cross(b,c))/6
    print(n, 'triangles, envelope', np.ptp(verts,axis=0), 'mm; volume', volume, 'mm³')
    return volume


if __name__ == '__main__':
    folder = OUT / 'parts'
    volume = mesh(folder / 'chassis.stl')
    shape = cq.importers.importStep(str(folder / 'chassis.step')).val()
    assert isinstance(shape, cq.Shape) and len(shape.Solids()) == 1
    shape = shape.Solids()[0]
    assert shape.isValid()
    assert abs(volume/shape.Volume()-1) < .001
    # No thin bridge above the rear bay, not even above the module shell.
    opening = cq.Workplane().box(204,24,24).translate((164,-10,16)).val()
    assert isinstance(opening,cq.Shape) and shape.intersect(opening).Volume() < 1e-5
    # Preserve the full service opening in the center of the left web cell.
    dip = cq.Workplane().box(13,20,20).translate((50.5,-109.58,8)).val()
    assert isinstance(dip,cq.Shape) and shape.intersect(dip).Volume() < 1e-5
    with (OUT / 'mounts.csv').open() as f:
        rows = list(csv.DictReader(f))
    mounts = [row for row in rows if row['part']=='carrier']
    assert len(mounts) == 6
    for row in mounts:
        x, t, tb, h = map(float, (row['X'],row['T'],row['bottom_T'],row['seat_height']))
        # Reconstruct the local normal from the exported contact and bottom projection.
        angle = np.arccos(-shape.BoundingBox().ymin / D)
        s, c = np.sin(angle), np.cos(angle)
        center = cq.Vector(x, -tb-h*s, h*c)
        normal = cq.Vector(0, -s, c)
        for depth in (.2, 4.8):
            at = center-normal*depth
            assert not shape.isInside(at), (x,t,'blocked screw')
            for dx in (-3,3):
                assert shape.isInside(at+cq.Vector(dx,0,0)), (x,t,'missing seat')
        assert not shape.isInside(center+normal*.1+cq.Vector(3,0,0))
    print('Six printed seats and pilot bores verified')
