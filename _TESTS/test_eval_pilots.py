"""Integridade dos pilotos: registros não transformam falha técnica em sucesso."""
import copy
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def module():
    spec=importlib.util.spec_from_file_location('pilot_records_test',ROOT/'_EVALS/pilot_records.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def blocked(tmp_path):
    f=tmp_path/'preflight.txt';f.write_text('auth indisponível, sem credenciais no registro')
    return dict(snapshot_sha='937f3243c6fb5f31de378b14c7a8b054dd332980',
        hosts=[dict(host=h,version='test',model=None,package_hashes={'esteira-eric':'a'*64,'briefing-inovacao':'b'*64},
            task_requests=0,scenarios=[dict(id=s,observed_status='blocked',reason='autenticação indisponível',
                evidence=['preflight.txt']) for s in module().SCENARIOS]) for h in ['codex','claude']])


def test_first_use_matrix(tmp_path):
    d=blocked(tmp_path)
    assert module().validate_first_use(d,tmp_path)==[]
    d['hosts'][1]['scenarios'].pop()
    assert module().validate_first_use(d,tmp_path)
    d=blocked(tmp_path);d['hosts'][1]=copy.deepcopy(d['hosts'][0])
    assert module().validate_first_use(d,tmp_path)
    d=blocked(tmp_path);d['hosts'][0]['package_hashes']['esteira-eric']='bad'
    assert module().validate_first_use(d,tmp_path)


def test_first_use_evidence(tmp_path):
    d=blocked(tmp_path);s=d['hosts'][0]['scenarios'][0]
    s.update(observed_status='pass',native_activation=True,helper_invocations=1,catalog_reads=1,session='codex:pseudonimo')
    assert module().validate_first_use(d,tmp_path), 'pass exige trilha de consulta, não apenas declaração'
    s['catalog_evidence']=['preflight.txt'];s['native_evidence']=['preflight.txt']
    d['hosts'][0]['model']='modelo-registado'
    assert module().validate_first_use(d,tmp_path)==[]
    s['catalog_reads']=0
    assert module().validate_first_use(d,tmp_path)
    d=blocked(tmp_path);d['hosts'][0]['scenarios'][0]['reason']=''
    assert module().validate_first_use(d,tmp_path)
    d=blocked(tmp_path);d['hosts'][0]['scenarios'][0]['evidence']=['../outside']
    assert module().validate_first_use(d,tmp_path)


def observed(d, sid, session, helper, reads):
    s=next(x for x in d['hosts'][0]['scenarios'] if x['id']==sid)
    s.update(observed_status='pass',native_activation=True,helper_invocations=helper,catalog_reads=reads,
             session=session,native_evidence=['preflight.txt'],catalog_evidence=['preflight.txt'])
    d['hosts'][0]['model']='modelo-registado'
    return s


def test_first_use_resume_and_activation(tmp_path):
    d=blocked(tmp_path);s=observed(d,'resume','conv-a',0,0)
    assert module().validate_first_use(d,tmp_path)==[]
    s['catalog_reads']=1
    assert module().validate_first_use(d,tmp_path), 'resume não pode consultar o catálogo de novo'
    s['catalog_reads']=0;s['native_activation']=False
    assert module().validate_first_use(d,tmp_path), 'pass exige ativação nativa'


def test_first_use_offline_attempt_is_not_read(tmp_path):
    d=blocked(tmp_path);s=observed(d,'offline','conv-o',1,0)
    assert module().validate_first_use(d,tmp_path)==[]
    s['catalog_reads']=1
    assert module().validate_first_use(d,tmp_path), 'conexão recusada não é leitura do catálogo'
    s['catalog_reads']=0;s['helper_invocations']=2
    assert module().validate_first_use(d,tmp_path), 'offline sem retry'


def test_first_use_conversation_identity(tmp_path):
    d=blocked(tmp_path);observed(d,'first','conv-a',1,1);n=observed(d,'new_conversation','conv-a',1,1)
    assert module().validate_first_use(d,tmp_path), 'nova conversa exige outra sessão'
    n['session']='conv-b';r=observed(d,'repeat','conv-b',0,0)
    assert module().validate_first_use(d,tmp_path), 'repeat é na mesma conversa de first'
    r['session']='conv-a'
    assert module().validate_first_use(d,tmp_path)==[]


def test_first_use_budget(tmp_path):
    d=blocked(tmp_path);d['hosts'][0]['task_requests']=9
    assert module().validate_first_use(d,tmp_path)
    d['hosts'][0]['task_requests']=8
    assert module().validate_first_use(d,tmp_path)==[]
    d['hosts'][0]['task_requests']=True
    assert module().validate_first_use(d,tmp_path)


def behavior(tmp_path):
    f=tmp_path/'preflight.txt';f.write_text('erro técnico de preparo')
    return dict(snapshot_sha='937f3243c6fb5f31de378b14c7a8b054dd332980',host='codex',version='test',model='default',
       cases=[dict(skill=s,id=i,execution_status='technical_error' if n==0 else 'not_run',
                   reason='preparo indisponível',evidence=['preflight.txt'],judgments=[])
              for n,(s,i) in enumerate(module().CASES)])


def test_behavior_selection(tmp_path):
    """C1: seleção exata, hashes do snapshot (iguais a pilot.json) e produtor sem expectativas."""
    import pytest
    m=module()
    try:
        manifest=m.selection(ROOT)
    except LookupError:
        pytest.skip('snapshot indisponível neste clone (checkout raso)')
    assert manifest==json.loads((ROOT/'_EVALS/piloto-comportamental/pilot.json').read_text(encoding='utf-8'))
    assert [(c['skill'],c['id']) for c in manifest['cases']]==m.CASES
    for case in manifest['cases']:
        d=m.producer_payload(ROOT,case['skill'],case['id'])
        assert set(d)=={'prompt','files'}
        assert 'expectations' not in json.dumps(d)
        assert len(case['eval_sha256'])==64
        assert all(len(v)==64 for v in case['file_sha256'].values())
        assert len(case['package_sha256'])==64


def test_behavior_stop(tmp_path):
    d=behavior(tmp_path)
    assert module().validate_behavior(d,tmp_path,ROOT)==[]
    c=d['cases'][1]
    expected=module().expectations(ROOT,c['skill'],c['id'])
    c.update(execution_status='completed',session='pseudonimo-2',native_evidence=['preflight.txt'],
             judgments=[dict(index=i,status='pass',evidence=['preflight.txt']) for i in range(len(expected))])
    assert module().validate_behavior(d,tmp_path,ROOT)==['execução após erro técnico ou interrupção']
    d=behavior(tmp_path);d['cases'].pop()
    assert module().validate_behavior(d,tmp_path,ROOT)
    d=behavior(tmp_path);d['cases'][0]['execution_status']='not_run'
    assert module().validate_behavior(d,tmp_path,ROOT), 'seis not_run sem erro técnico não justificam a parada'


def test_behavior_judgments(tmp_path):
    d=behavior(tmp_path);c=d['cases'][0]
    c['execution_status']='completed'
    expected=module().expectations(ROOT,c['skill'],c['id'])
    c['native_evidence']=['preflight.txt'];c['session']='pseudonimo-1'
    c['judgments']=[dict(index=i,status='unassessable',reason='saída insuficiente',evidence=['preflight.txt']) for i in range(len(expected))]
    d['cases'][1]['execution_status']='technical_error'
    assert module().validate_behavior(d,tmp_path,ROOT)==[]
    assert module().summarize_behavior(d)==dict(completed=1,technical_error=1,not_run=4,pass_count=0,fail_count=0,unassessable=len(expected))
    c['judgments'][0]['status']='pass';c['judgments'][0]['evidence']=[]
    assert module().validate_behavior(d,tmp_path,ROOT)
    c['judgments'][0]['evidence']=['preflight.txt'];c['judgments'].pop()
    assert module().validate_behavior(d,tmp_path,ROOT)
    c['judgments'].append(dict(index=len(expected)-1,status='unassessable',reason='',evidence=['preflight.txt']))
    assert module().validate_behavior(d,tmp_path,ROOT)==['unassessable exige motivo']
    c['judgments'][-1]['reason']='saída insuficiente';(tmp_path/'registro.json').write_text('{}')
    c['judgments'][0]['evidence']=['registro.json']
    assert module().validate_behavior(d,tmp_path,ROOT), 'o registro não é evidência de si mesmo'

