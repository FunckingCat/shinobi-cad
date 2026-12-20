"""Independent OCCT service checks on an exported STEP, not a second CAD model."""
import json
from math import cos, sin


import cadquery as cq
import numpy as np


from native import MAIN, OUT, measure, require


def evaluate():
    model = measure(MAIN)
    source = model['bodies']
    keys = [b['name'].split(' (')[0] for b in source]
    raw = cq.importers.importStep(str(OUT/'step/Shinobi.step')).solids().vals()
    solids = [s for s in raw if isinstance(s,cq.Shape)]
    require(len(solids) == len(keys), 'Stale assembly STEP: run make build')
    com = np.array([s.Center().toTuple() for s in solids])
    distances = np.linalg.norm(np.array([b['center_of_mass'] for b in source])[:,None]-com, axis=2)
    index = distances.argmin(axis=1)
    require(len(set(index)) == len(keys) and distances.min(axis=1).max() < .005, 'STEP placement mismatch')
    solids = [solids[i] for i in index]
    require(all(s.isValid() and abs(s.Volume()/b['volume_mm3']-1) < .001 for s,b in zip(solids,source)), 'Invalid or stale STEP')
    bounds = np.array([[b['bbox']['min'],b['bbox']['max']] for b in source])
    moving = [i for i,k in enumerate(keys) if k.startswith(('Cap_', 'MX_stem'))]
    ble = [i for i,b in enumerate(source) if b['name'].split(' (')[0] in {
        'Shell','Battery','BatteryContact','Door','Radio','ControlPanel','PowerSwitch',
        'PairButton','Slider','ConnectorTongue','ConnectorPad'}]
    require(len(moving)==194 and len(ble)==33, f'Check motion groups: {len(moving)}, {len(ble)}')
    screws = [i for i,k in enumerate(keys) if k == 'Dock_screw']
    require(len(screws)==2, 'Expected two BLE screws')
    shell = solids[keys.index('Shell')]
    for i,x in zip(sorted(screws,key=lambda n: source[n]['center_of_mass'][0]),(74,254)):
        require(np.allclose(bounds[i].mean(axis=0)[:2],[x,-25]), 'BLE screw axis mismatch')
        require(not shell.isInside((x,-25,2.8)), 'Blocked fork slot')
        for side in (-1,1):
            require(shell.isInside((x+side*2.7,-25,2.8)), 'Missing fork lip')
            require(not shell.isInside((x+side*2.7,-25,1)), 'Blocked head recess')
    for name,x,z in [('PairButton',79,10),('PowerSwitch',94.5,10)]:
        require(np.allclose(bounds[keys.index(name)].mean(axis=0)[[0,2]],[x,z]), name)
    require(np.allclose(bounds[keys.index('Shell')],[[59,-28.5,0],[269,1,18.8]]), 'BLE envelope')
    angle = next(p['value'] for p in model['params'] if p['name']=='seatAngle')
    def travel(indices, direction, steps, released=()):
        stationary = [i for i,k in enumerate(keys) if i not in indices and not k.startswith(released)]
        candidates = bounds[stationary]
        results = []
        for step in steps:
            delta = np.array(direction)*step
            pairs, clashes = 0, []
            for i in indices:
                lo,hi = bounds[i] + delta
                hits = np.where(np.min(np.minimum(candidates[:,1],hi)-np.maximum(candidates[:,0],lo), axis=1) > .0001)[0]
                if not hits.size:
                    continue
                placed = solids[i].translate(tuple(delta))
                for h in hits:
                    j = stationary[h]
                    pairs += 1
                    volume = placed.intersect(solids[j]).Volume()
                    if volume > 1e-5:
                        clashes.append([source[i]['name'], source[j]['name'], volume])
            results.append(dict(mm=step, pairs=pairs, clashes=clashes))
            print(results[-1], flush=True)
        return results
    result = {'bodies':len(solids), 'press':travel(moving,[0,sin(angle),-cos(angle)],[4]),
              'slide':travel(ble,[0,1,0],range(0,33,2),('Dock_screw',))}
    target=OUT/'checks/motion.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    require(not any(row['clashes'] for row in result['press']+result['slide']), str(target))


if __name__ == '__main__':
    evaluate()
