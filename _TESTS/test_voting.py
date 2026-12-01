"""Créditos fictícios: regras observáveis aprovadas, sem dados de projetos reais."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / '_DESIGN_SYSTEM/scripts/apurar_votos.py'


def module(path=SCRIPT):
    spec = importlib.util.spec_from_file_location('voting_test_target', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def receipt(count=1, quota=10):
    return dict(schema_version=1, voting_id='V1', official_stage_id='d4', unit='person',
                allow_fractional=False, eligible=[dict(id=f'P{i}', quota=quota) for i in range(count)],
                options=[dict(id='A', label='A'), dict(id='B', label='B')],
                allocations=[dict(unit_id=f'P{i}', option_id='A', credits=quota) for i in range(count)],
                unused=[], citation_ids=['F01'])


def doc(r=None):
    d = json.loads((ROOT / '_SAMPLES_ENTREGAVEIS/four_d_report/input.json').read_text())
    d['metadata']['completeness'] = 'partial'
    d['citations'].append(dict(id='F01', source_id='ata-ficticia', locator='Votação'))
    if r is not None:
        d['metadata']['voting_records'] = [r]
    return d


def test_ninety():
    r = receipt(9)
    r['allocations'] = [dict(unit_id=f'P{i}', option_id=k, credits=n) for i in range(9) for k,n in [('A',6),('B',4)]]
    result = module().apurar(r)
    assert result['status'] == 'consistent'
    assert (result['available_credits'], result['allocated_credits'], result['unused_credits']) == (90,90,0)
    assert [(o['id'], o['credits'], o['rank']) for o in result['options']] == [('A',54,1),('B',36,2)]


def test_individual_limit():
    r = receipt(2)
    r['allocations'][0]['credits'] = 11
    r['allocations'][1]['credits'] = 9
    assert module().apurar(r)['status'] == 'invalid'


def test_unexplained():
    r = receipt(10); r['allocations'][-1]['credits'] = 5
    out = module().apurar(r)
    assert (out['status'],out['unexplained_credits'],out['allocated_credits']) == ('incomplete',5,95)
    assert (out['available_credits'],out['unused_credits']) == (100,0), 'saldo sem registro não vira abstenção'
    assert r['unused'] == []


def test_unused():
    r = receipt(10); r['allocations'][-1]['credits'] = 5
    r['unused'] = [dict(unit_id='P9', credits=5, reason='não utilizados conforme ata')]
    out = module().apurar(r)
    assert (out['status'],out['unused_credits'],out['allocated_credits']) == ('consistent',5,95)
    r['unused'][0]['reason'] = ''
    assert module().apurar(r)['status'] == 'invalid'


def test_organizations():
    r = receipt(2,7); r['unit'] = 'organization'
    assert module().apurar(r)['available_credits'] == 14
    assert module().apurar(r)['status'] == 'consistent'


def test_ids():
    for key in ['eligible','options']:
        r = receipt(); r[key].append(copy.deepcopy(r[key][0]))
        out = module().apurar(r)
        assert out['status'] == 'invalid'
        assert any(f['path'] == f'{key}[{len(r[key])-1}].id' for f in out['findings']), out['findings']
    for key in ['unit_id','option_id']:
        r = receipt(); r['allocations'][0][key] = 'unknown'
        out = module().apurar(r)
        assert out['status'] == 'invalid'
        assert any(key in f['path'] for f in out['findings'])


def test_repeated_allocations():
    r = receipt(1,7)
    r['allocations'] = [dict(unit_id='P0',option_id='A',credits=n) for n in [3,4]]
    assert module().apurar(r)['status'] == 'consistent'
    assert module().apurar(r)['options'][0]['credits'] == 7


def test_bad_numbers(tmp_path):
    for field in ['quota','credits']:
        for bad in [-1,True,float('nan'),float('inf'),0.5,'10',None,{}]:
            r = receipt()
            (r['eligible'][0] if field=='quota' else r['allocations'][0])[field] = bad
            assert module().apurar(r)['status'] == 'invalid', (field,bad)
    r = receipt(1,0)
    assert module().apurar(r)['status'] == 'consistent'
    for args in [[],[str(tmp_path/'missing')]]:
        p = subprocess.run([sys.executable,str(SCRIPT),*args],capture_output=True,text=True)
        assert p.returncode == 2
    pth=tmp_path/'bad.json'; pth.write_text('{')
    assert subprocess.run([sys.executable,str(SCRIPT),str(pth)],capture_output=True).returncode == 2
    pth.write_text(json.dumps(receipt()))
    assert subprocess.run([sys.executable,str(SCRIPT),str(pth)],capture_output=True).returncode == 0
    r=receipt();r['allocations'][0]['credits']=11;pth.write_text(json.dumps(r))
    assert subprocess.run([sys.executable,str(SCRIPT),str(pth)],capture_output=True).returncode == 1


def test_decimal():
    r = receipt(1,0.3); r['allow_fractional'] = True
    r['allocations'] = [dict(unit_id='P0',option_id='A',credits=n) for n in [0.1,0.2]]
    out = module().apurar(r)
    assert out['status'] == 'consistent'
    assert out['allocated_credits'] == 0.3


def test_ties():
    r = receipt(2,20);r['allocations'][1]['option_id']='B'
    r['options'].append(dict(id='C',label='C'))
    out = module().apurar(r)
    assert [(o['id'],o['rank']) for o in out['options']] == [('A',1),('B',1),('C',3)]


def test_bound_table():
    r = receipt(1,20);r['official_stage_id']='c5';d=doc(r)
    d['blocks'].append(dict(id='apurar',type='table',data=dict(voting_id='V1',voting_option_ids=['A','B'],
        columns=['Alternativa','Créditos'],rows=[['A',999],['B',0]]),export=dict(variant_key='apuracao')))
    render = module(ROOT/'_DESIGN_SYSTEM/scripts/render.py')
    profiles=json.loads((ROOT/'_DESIGN_SYSTEM/profiles.json').read_text())
    with pytest.raises(ValueError,match='voting'):
        render.validate(d,profiles)
    d['blocks'][-1]['data']['rows'][0][1]=20
    assert module().validate_content(d) == []
    for change in ['rows','ids','label','headers']:
        altered=copy.deepcopy(d);t=altered['blocks'][-1]['data']
        if change=='rows': t['rows'].pop()
        elif change=='ids': t['voting_option_ids']=['A','A']
        elif change=='label': t['rows'][0][0]='B'
        else: t['headers']=['Oculto']
        assert module().validate_content(altered),change


def test_partial():
    r=receipt();r['allocations'][0]['credits']=9
    d=doc(r)
    assert module().validate_content(d), 'lacuna deve ser visível'
    d['metadata']['voting_gaps']=['V1: falta explicar 1 crédito']
    d['blocks'].append(dict(id='voting-gap',type='paragraph',data=dict(text=d['metadata']['voting_gaps'][0])))
    assert module().validate_content(d)==[]
    d['metadata']['completeness']='complete'
    assert module().validate_content(d)


def test_visible_gaps():
    r=receipt();r['allocations'][0]['credits']=9
    d=doc(r);d['metadata']['voting_gaps']=['V1: falta explicar 1 crédito']
    assert module().validate_content(d), 'lacuna apenas em metadata não aparece nos derivados'
    d['blocks'].append(dict(id='voting-gap',type='paragraph',data=dict(text=d['metadata']['voting_gaps'][0])))
    assert module().validate_content(d)==[]


def test_legacy():
    assert module().validate_content(doc()) == []


def test_adapted():
    r=receipt(); r['session_id']='presencial_a';r['stage_id']='decisao'
    d=doc(r)
    d['metadata']['method_application']={'sessions':[{'id':'presencial_a','stages':[{'id':'decisao','official_stage_ids':['d4']}]}]}
    assert module().validate_content(d)==[]
    r['session_id']='inexistente'
    assert module().validate_content(d)


def test_packages(tmp_path):
    packages=list((ROOT/'_SKILLS_PRONTAS').glob('*.skill'))
    assert len(packages)==14
    tested=[]
    for package in packages:
        with zipfile.ZipFile(package) as z:
            matches=[n for n in z.namelist() if n.endswith('assets/design-system/scripts/apurar_votos.py')]
            if not matches: continue
            z.extractall(tmp_path/package.stem)
            path=tmp_path/package.stem/matches[0]
            r=receipt();r['allocations'][0]['credits']=11
            file=tmp_path/'receipt.json';file.write_text(json.dumps(r))
            p=subprocess.run([sys.executable,str(path),str(file)],capture_output=True,text=True)
            assert p.returncode==1, p.stderr
            assert json.loads(p.stdout)['status']=='invalid'
            tested.append(package.name)
    assert len(tested)==13
