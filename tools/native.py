"""Read SolidCraft documents, verify links and produce derivatives. Never write SRC."""
import argparse
from collections import Counter
import json
from math import isclose
import os
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'SRC'
MAIN = SRC / 'Shinobi.sc'
OUT = ROOT / 'exports'
CLI = os.environ.get('SC', 'solidcraft-cli')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def commands(document, *steps):
    script = {'commands': [{'command': cmd, 'params': params} for cmd, params in steps]}
    result = subprocess.run([CLI, 'run', '-', '--in', str(document), '--results',
                             '--param-check', 'strict'], input=json.dumps(script),
                            stdout=subprocess.PIPE, text=True, cwd=ROOT)
    if result.returncode:
        raise RuntimeError(f'{document}: {result.stdout[-1200:]}')
    return json.loads(result.stdout)


def measure(document):
    return json.loads(subprocess.check_output([CLI, 'eval', str(document)], cwd=ROOT))


def audit(document, seen, root=SRC):
    if document in seen:
        return
    seen.add(document)
    links, info, joints = commands(document, ('component.links', {}),
        ('document.inspect', {'measure': False, 'timeline': 'summary', 'bodies': False}),
        ('joint.list', {'summary': True, 'dof_free_only': True}))
    require(not info.get('timeline_truncated'), f'Truncated history: {document}')
    for item in info['timeline'] + info['params']:
        require(not item.get('error'), f'{document}: {item}')
    for sketch in info['sketches']:
        require(sketch.get('dof') == 0, f'{document}: {sketch}')
    require(not joints['errors'] and not joints['conflicts'], f'Joint error in {document}')
    free = [row for row in joints['dof'] if row['dof']]
    require(not free, f'{document}: unconstrained occurrences: {free[:5]}')
    for link in links['links']:
        target = Path(link['file']).resolve()
        require(target.is_relative_to(root) and not Path(link['path']).is_absolute()
                and link['found'] and link['changed'] is False,
                f'{document}: check source and Update Links: {link}')
        audit(target, seen, root)


def interfaces():
    def parameters(name):
        info, = commands(SRC/(name+'.sc'), ('document.inspect', {
            'measure':False, 'timeline':False, 'bodies':False}))
        return {p['name']:p['value'] for p in info['params']}

    def same(label, *values):
        require(max(values)-min(values) < 1e-6, f'{label}: incompatible values {values}')

    a, c, t, b, f, m = map(parameters, ('Shinobi','Case/Chassis','Case/Top',
                                        'Case/Bottom','Donor/Frame','BLE/Shell'))
    same('Top inspection lift',a['topLift'],0)
    same('BLE inspection pull',a['modulePull'],0)
    same('Width',t['Width'],b['Width'],c['CaseWidth'])
    same('Depth',t['DeckDepth'],b['DeckDepth'],c['PlanDepth'])
    same('Tilt',a['seatAngle'],b['DeckTilt'],c['Tilt'])
    same('Bottom datum',b['ZMin'],0)
    same('Base height',b['Thickness'],c['BedLift'],a['baseZ'])
    same('Steel datum',a['frameZ'],c['PlateZ']+a['baseZ'])
    same('Steel seat',f['ZTop']-f['Thickness'],c['FrameSeat'])
    same('Top seat',t['ZMin'],c['PanelSeat'])
    for key in ('BoltInset','BoltT1','BoltT2','BoltT3','BoltT4','BoltInnerX'):
        same(key, t[key], b[key])
    for i, row in enumerate(('Rear','Mid','Front')):
        x = f['Mount'+row+'X']
        for side, expected in enumerate((x, 2*f['CenterX']-x)):
            tag = f'Mount{2*i+side+1}'
            same(tag+'X',c[tag+'X'],expected)
            same(tag+'T',c[tag+'T'],f['Mount'+row+'T'])
    for key in ('Width','Depth'):
        same('BLE '+key,b['BLE'+key],c['Ble'+key],m[key.lower()])
    same('BLE gap',c['BleGap'],b['BLEGap'])
    same('BLE fork spacing', m['width']-2*m['fork_inset'],180)


def check():
    seen = set()
    audit(MAIN, seen)
    extra = set(SRC.rglob('*.sc')) - seen
    require(not extra, f'Unreferenced parts: {extra}')
    interfaces()
    print(f'{len(seen)} native documents; links, histories, constraints and interfaces checked')
    report, = commands(MAIN, ('inspect.interference', {'budget_s': 900}))
    path = OUT / 'checks' / 'interference.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    summary = {k: v for k, v in report.items() if k not in
               ('slowest', 'ms', 'boolean_ms', 'tessellate_ms', 'threads')}
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n')
    print(f"{report['checked']} bodies / {report['count']} interferences / {len(report['unchecked'])} unchecked")
    require(not any(report[k] for k in ('count','unchecked','budget_exceeded','truncated',
                                        'pairs_not_checked','skipped_pairs')), f'See {path}')


def verify_mesh(path, expected_volume):
    # SolidCraft emits one non-instanced mesh for a single body with a print face.
    with ZipFile(path) as archive:
        model = ET.fromstring(archive.read('3D/3dmodel.model'))
    ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    require(model.get('unit') == 'millimeter', 'Unexpected 3MF units')
    items = model.findall('m:build/m:item', ns)
    require(len(items) == 1, 'Expected one printable object')
    item = items[0]
    obj = model.find(f"m:resources/m:object[@id='{item.get('objectid')}']/m:mesh", ns)
    if obj is None:
        raise ValueError('Expected one mesh, not a component tree')
    matrix = list(map(float, item.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()))
    vertices = []
    for vertex in obj.findall('m:vertices/m:vertex', ns):
        point = [float(vertex.attrib[a]) for a in 'xyz'] + [1]
        vertices.append(tuple(sum(point[i]*matrix[3*i+j] for i in range(4)) for j in range(3)))
    require(abs(min(v[2] for v in vertices)) < 1e-4, 'Model not seated on Z=0')
    edges, volume = Counter(), 0
    for triangle in obj.findall('m:triangles/m:triangle', ns):
        a,b,c = (vertices[int(triangle.attrib[k])] for k in ('v1','v2','v3'))
        edges.update(((a,b),(b,c),(c,a)))
        volume += sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))/6
    require(all(a != b and count == edges[b,a] == 1 for (a,b),count in edges.items()),
            f'Open or nonmanifold edges in {path}')
    require(isclose(volume, expected_volume, rel_tol=.001), f'Mesh {volume} vs solid {expected_volume}')
    print(f'{path.name}: {len(edges)//3} triangles, {volume:.2f} mm³, closed at Z=0')


def manufacture(document, target, settings):
    model = measure(document)
    body, = model['bodies']
    require(body['closed'], f'Open body in {document}')
    command = {'body': body['name'], 'point': settings['bed_point_mm']}
    _, marks, result = commands(document, ('body.print_face', command), ('body.print_faces', {}),
        ('file.export_3mf', {'path': str(target), 'objects':'body',
                             'lay_on_print_faces': True, 'quality':settings['quality']}))
    require(marks['all_set'] and not result.get('skipped') and result.get('print_faces') == [body['name']], str(result))
    for warning in result.get('warnings', []):
        print('3MF:', warning)
        require('smallest angle' in warning, str(result))
    verify_mesh(target, body['volume_mm3'])


def publish(stage):
    for file in stage.rglob('*'):
        if file.is_file():
            target = OUT / file.relative_to(stage)
            target.parent.mkdir(parents=True, exist_ok=True)
            file.replace(target)


def export(stage):
    for group in ('step', 'cut', 'print', 'reports'):
        (stage / group).mkdir()
    commands(MAIN, ('file.export_step', {'path': str(stage/'step/Shinobi.step'), 'structure':'products'}),
             ('assembly.bom', {'levels':'flat', 'path':str(stage/'reports/BOM.csv')}))
    for part in ('Case/Top','Case/Bottom','Case/Chassis','Donor/Frame','BLE/Module'):
        document = SRC / (part+'.sc')
        steps = [('file.export_step', {'path': str(stage/'step'/f'{document.stem}.step')})]
        if part in ('Case/Top','Case/Bottom'):
            body, = measure(document)['bodies']
            steps.append(('file.export_face_dxf', {'path':str(stage/'cut'/f'{document.stem}.dxf'),
                          'body':body['name'], 'point':[4,-38,body['bbox']['max'][2]]}))
        commands(document, *steps)
    profile = json.loads((ROOT/'tools/print.json').read_text())
    for name, options in profile.items():
        manufacture(SRC/'Case'/f'{name}.sc', stage/'print'/f'{name}.3mf', options)


def views(stage):
    target = stage / 'views'
    target.mkdir()
    for part, view, label in [('Shinobi','iso','assembly'), ('Shinobi','back','rear'),
                             ('Shinobi','bottom','underside'), ('Case/Chassis','iso','chassis'),
                             ('Donor/Frame','top','frame'), ('BLE/Module','back','bluetooth'),
                             ('BLE/Module','iso','bluetooth-inside'), ('BLE/Module','bottom','bluetooth-forks')]:
        subprocess.run([CLI,'snapshot','--in',str(SRC/(part+'.sc')), '--view',view,
                        '--no-grid','--no-axes','--width','1600','--height','1000',
                        '--out',str(target/(label+'.png'))], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check','export','views','all'])
    action = parser.parse_args().action
    (ROOT/'build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'build') as temp:
        stage = Path(temp)
        if action in ('check','all'):
            check()
        if action in ('export','all'):
            export(stage)
        if action in ('views','all'):
            views(stage)
        publish(stage)
