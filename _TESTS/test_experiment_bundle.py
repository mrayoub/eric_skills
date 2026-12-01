"""Conjuntos fictícios e explícitos, preservando entregas isoladas."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'_DESIGN_SYSTEM/scripts/check_experiment_bundle.py'


def module(path=SCRIPT):
    spec=importlib.util.spec_from_file_location('bundle_test_target',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m


def document(kind, identity, version='1'):
    d=json.loads((ROOT/f'_SAMPLES_ENTREGAVEIS/{kind}/input.json').read_text())
    d['metadata'].update(artifact_id=identity,content_version=version)
    if kind=='learning_card':d['metadata'].update(test_card_id='TC-01',test_card_version='1')
    if kind=='experiment_plan':d['metadata']['test_card_refs']=[dict(artifact_id='TC-01',content_version='1')]
    return d


def bundle():
    return [document('experiment_plan','EP-01'),document('test_card','TC-01'),document('learning_card','LC-01')]


def check(tmp_path, docs, closed=False):
    paths=[]
    for i,d in enumerate(docs):
        p=tmp_path/f'{i}.json';p.write_text(json.dumps(d));paths.append(str(p))
    p=subprocess.run([sys.executable,str(SCRIPT),*paths,*(['--closed'] if closed else [])],capture_output=True,text=True)
    return p.returncode,json.loads(p.stdout)


def test_consistent(tmp_path):
    code,out=check(tmp_path,bundle(),True)
    assert (code,out['status'],len(out['documents']),out['findings'])==(0,'consistent',3,[])


def test_open_missing(tmp_path):
    code,out=check(tmp_path,[bundle()[-1]])
    assert (code,out['status'])==(0,'incomplete')
    f=out['findings'][0]
    assert (f['code'],f['target_id'],f['target_version'])==('unresolved_reference','TC-01','1')
    assert (f['source_file'].endswith('0.json'),f['path'])==(True,'metadata.test_card_id/test_card_version')
    assert 'inexist' not in f['message'].lower() and 'não existe' not in f['message'].lower()


def test_closed_missing(tmp_path):
    code,out=check(tmp_path,[bundle()[-1]],True)
    assert (code,out['status'])==(1,'incomplete')


def test_wrong_version(tmp_path):
    docs=bundle();docs[-1]['metadata']['test_card_version']='2'
    for closed,exit_code in [(False,0),(True,1)]:
        code,out=check(tmp_path,docs,closed)
        assert (code,out['status'])==(exit_code,'incomplete')
        finding=next(f for f in out['findings'] if f['target_version']=='2')
        assert finding['available_versions']==['1']


def test_two_versions(tmp_path):
    docs=bundle();docs.append(document('test_card','TC-01','2'))
    docs[-2]['metadata']['test_card_version']='2'
    code,out=check(tmp_path,docs,True)
    assert (code,out['status'])==(0,'consistent')


def test_conflicts(tmp_path):
    docs=bundle();copy_tc=copy.deepcopy(docs[1]);docs.append(copy_tc)
    code,out=check(tmp_path,docs,True)
    assert (code,out['status'],len(out['documents']))==(0,'consistent',3)
    path=tmp_path/'1.json'
    p=subprocess.run([sys.executable,str(SCRIPT),str(path),str(path)],capture_output=True,text=True)
    assert (p.returncode,json.loads(p.stdout)['status'])==(0,'consistent')
    reordered=tmp_path/'reordered.json'
    reordered.write_text(json.dumps(dict(reversed(list(docs[1].items()))),indent=4))
    p=subprocess.run([sys.executable,str(SCRIPT),str(tmp_path/'1.json'),str(reordered)],capture_output=True,text=True)
    out=json.loads(p.stdout)
    assert (p.returncode,out['status'],len(out['documents']))==(0,'consistent',1)
    copy_tc['summary']='Mesmo ID e versão, conteúdo diferente'
    code,out=check(tmp_path,docs)
    assert (code,out['status'])==(1,'invalid')
    assert any((f['code'],f['target_id'],f['target_version'])==('identity_conflict','TC-01','1') for f in out['findings'])


def test_target_type(tmp_path):
    docs=bundle();docs[-1]['metadata'].update(test_card_id='EP-01',test_card_version='1')
    code,out=check(tmp_path,docs)
    assert (code,out['status'])==(1,'invalid')
    assert any((f['code'],f['target_id'])==('target_type','EP-01') for f in out['findings'])


def test_self(tmp_path):
    d=document('learning_card','TC-01')
    code,out=check(tmp_path,[d])
    assert (code,out['status'])==(1,'invalid')
    assert any(f['code']=='self_reference' for f in out['findings'])


def test_version_strings(tmp_path):
    docs=bundle();docs.append(document('test_card','TC-01','1.0.0'))
    docs[-2]['metadata']['test_card_version']='1.0.0'
    assert check(tmp_path,docs,True)[0]==0
    docs[-2]['metadata']['test_card_version']='01'
    code,out=check(tmp_path,docs)
    assert out['status']=='incomplete'
    assert out['findings'][0]['target_version']=='01'


def test_legacy_plan(tmp_path):
    d=document('experiment_plan','EP');del d['metadata']['test_card_refs']
    code,out=check(tmp_path,[d])
    assert (code,out['status'])==(0,'incomplete')
    assert out['findings'][0]['code']=='refs_not_declared'
    render=module(ROOT/'_DESIGN_SYSTEM/scripts/render.py')
    profiles=json.loads((ROOT/'_DESIGN_SYSTEM/profiles.json').read_text())
    render.validate(d,profiles)


def test_prospective(tmp_path):
    code,out=check(tmp_path,bundle()[:-1],True)
    assert (code,out['status'])==(0,'consistent')


def test_bad_refs(tmp_path):
    for refs in [None,{},'TC-01',[{}],[dict(artifact_id='TC-01',content_version=True)]]:
        d=document('experiment_plan','EP');d['metadata'].update(test_card_refs=refs,completeness='partial')
        code,out=check(tmp_path,[d])
        assert (code,out['status'])==(1,'invalid')
        assert any('test_card_refs' in f['path'] for f in out['findings'])
        render=module(ROOT/'_DESIGN_SYSTEM/scripts/render.py')
        with pytest.raises(ValueError,match='test_card_refs'):
            render.validate(d,json.loads((ROOT/'_DESIGN_SYSTEM/profiles.json').read_text()))


def test_hypothesis_variation(tmp_path):
    docs=bundle()
    next(b for b in docs[-1]['blocks'] if b['data'].get('section_key')=='hypothesis')['data']['text']='Testamos uma redação diferente da hipótese.'
    assert check(tmp_path,docs,True)[1]['status']=='consistent'


def test_cli_local(tmp_path):
    for args in [[],[str(tmp_path/'missing')]]:
        p=subprocess.run([sys.executable,str(SCRIPT),*args],capture_output=True)
        assert p.returncode==2
    bad=tmp_path/'bad.json'
    for text in ['{', '[]', json.dumps(dict(deliverable_type='briefing')), '{"x":NaN}']:
        bad.write_text(text)
        assert subprocess.run([sys.executable,str(SCRIPT),str(bad)],capture_output=True).returncode==2
    tc=tmp_path/'test.json';tc.write_text(json.dumps(document('test_card','TC')))
    before=tc.read_bytes()
    assert subprocess.run([sys.executable,str(SCRIPT),str(tc)],capture_output=True).returncode==0
    assert tc.read_bytes()==before


def test_packages(tmp_path):
    tested=[]
    for package in (ROOT/'_SKILLS_PRONTAS').glob('*.skill'):
        with zipfile.ZipFile(package) as z:
            paths=[n for n in z.namelist() if n.endswith('assets/design-system/scripts/check_experiment_bundle.py')]
            if not paths:continue
            z.extractall(tmp_path/package.stem)
            script=tmp_path/package.stem/paths[0]
            fixture=tmp_path/'lc.json';fixture.write_text(json.dumps(document('learning_card','LC')))
            p=subprocess.run([sys.executable,str(script),str(fixture),'--closed'],capture_output=True,text=True)
            assert (p.returncode,json.loads(p.stdout)['status'])==(1,'incomplete'),p.stderr
            tested.append(package.name)
    assert len(tested)==13
