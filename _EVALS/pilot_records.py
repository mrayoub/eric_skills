"""Integridade local das evidências; não julga a verdade de uma resposta do modelo."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

SCENARIOS = ['first', 'repeat', 'other_skill', 'new_conversation', 'compact', 'resume', 'offline']
CASES = [(skill, i) for skill in ['briefing-inovacao', 'avaliacao-briefing-iqb', 'relatorio-4d'] for i in [1, 2]]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_case(root: Path, skill: str, identity: int) -> dict[str, Any]:
    suite = json.loads((root / '_EVALS' / skill / 'evals.json').read_text(encoding='utf-8'))
    return next(c for c in suite['evals'] if c['id'] == identity)


def expectations(root: Path, skill: str, identity: int) -> list[str]:
    return read_case(root, skill, identity)['expectations']


def producer_payload(root: Path, skill: str, identity: int) -> dict[str, Any]:
    case = read_case(root, skill, identity)
    return dict(prompt=case['prompt'], files=case['files'])


SNAPSHOT = '937f3243c6fb5f31de378b14c7a8b054dd332980'


def snapshot_bytes(root: Path, path: str) -> bytes:
    """Conteúdo do snapshot congelado; falha se o clone não tiver o commit."""
    import subprocess
    result = subprocess.run(['git', '-C', str(root), 'show', f'{SNAPSHOT}:{path}'], capture_output=True)
    if result.returncode:
        raise LookupError(f'snapshot {SNAPSHOT[:7]} indisponível para {path}')
    return result.stdout


def selection(root: Path) -> dict[str, Any]:
    """Hashes do snapshot, não da árvore atual: o piloto mede a distribuição congelada."""
    sha = lambda data: hashlib.sha256(data).hexdigest()
    catalog = json.loads(snapshot_bytes(root, 'catalog.json'))
    cases = []
    for skill, identity in CASES:
        suite_raw = snapshot_bytes(root, f'_EVALS/{skill}/evals.json')
        case = next(c for c in json.loads(suite_raw)['evals'] if c['id'] == identity)
        cases.append(dict(skill=skill, id=identity, eval_sha256=sha(suite_raw),
            file_sha256={name: sha(snapshot_bytes(root, f'_EVALS/{skill}/{name}')) for name in case['files']},
            package_sha256=catalog['skills'][skill]['sha256']))
    return dict(snapshot_sha=SNAPSHOT, cases=cases)


def evidence(value: Any, base: Path) -> bool:
    if not isinstance(value, list) or not value:
        return False
    for ref in value:
        if not isinstance(ref, str) or not ref.strip():
            return False
        path = (base / ref).resolve()
        if path.name == 'registro.json':
            return False  # o registro não pode ser evidência de si mesmo
        if not path.is_relative_to(base.resolve()) or not path.is_file() or path.stat().st_size == 0:
            return False
    return True


def provenance(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ['registro deve ser objeto']
    sha = data.get('snapshot_sha')
    if not isinstance(sha, str) or len(sha) != 40 or any(c not in '0123456789abcdef' for c in sha):
        return ['snapshot_sha inválido']
    return []


def validate_first_use(data: Any, base: Path) -> list[str]:
    errors = provenance(data)
    if errors:
        return errors
    hosts = data.get('hosts')
    if not isinstance(hosts, list) or len(hosts) != 2 or not all(isinstance(h, dict) for h in hosts):
        return ['hosts: exige codex e claude']
    if sorted(h.get('host', '') for h in hosts) != ['claude', 'codex']:
        errors.append('hosts: exige codex e claude uma vez cada')
    for host in hosts:
        if not isinstance(host.get('version'), str) or not host['version'].strip():
            errors.append('versão do aplicativo ausente')
        hashes = host.get('package_hashes')
        if not isinstance(hashes, dict) or set(hashes) != {'esteira-eric', 'briefing-inovacao'} or any(
                not isinstance(v, str) or len(v) != 64 or any(c not in '0123456789abcdef' for c in v) for v in hashes.values()):
            errors.append('hashes dos pacotes inválidos')
        tasks = host.get('task_requests')
        if type(tasks) is not int or not 0 <= tasks <= 8:
            errors.append('limite de oito solicitações por host')
        scenarios = host.get('scenarios')
        if not isinstance(scenarios, list) or not all(isinstance(s, dict) for s in scenarios) or sorted(s.get('id', '') for s in scenarios) != sorted(SCENARIOS):
            errors.append('cenários: exige os sete cenários uma vez cada')
            continue
        for scenario in scenarios:
            status = scenario.get('observed_status')
            if status not in ('pass', 'fail', 'blocked'):
                errors.append('observed_status inválido')
            if not evidence(scenario.get('evidence'), base):
                errors.append('cenário sem evidência local válida')
            if status == 'blocked':
                if not isinstance(scenario.get('reason'), str) or not scenario['reason'].strip():
                    errors.append('blocked exige motivo técnico')
            else:
                if not host.get('model') or not scenario.get('session') or not evidence(scenario.get('native_evidence'), base):
                    errors.append('observação exige modelo, sessão e evidência nativa')
            if status == 'pass':
                # offline: a tentativa existe, mas a leitura real do catálogo é zero (AC 10)
                expected = 0 if scenario['id'] in ('repeat', 'compact', 'resume', 'offline') else 1
                if (scenario.get('native_activation') is not True or type(scenario.get('helper_invocations')) is not int
                        or scenario['helper_invocations'] < 0 or type(scenario.get('catalog_reads')) is not int
                        or scenario['catalog_reads'] != expected or not evidence(scenario.get('catalog_evidence'), base)):
                    errors.append('pass exige evidência nativa e observação das consultas; silêncio não basta')
                if scenario['id'] == 'offline' and scenario.get('helper_invocations') != 1:
                    errors.append('offline pass exige exatamente uma tentativa do helper, sem retry')
        sessions = {s['id']: s.get('session') for s in scenarios if s.get('observed_status') != 'blocked'}
        first = sessions.get('first')
        if first and sessions.get('new_conversation') == first:
            errors.append('new_conversation exige sessão diferente de first')
        if first and any(k in sessions and sessions[k] != first for k in ('repeat', 'other_skill')):
            errors.append('repeat e other_skill exigem a mesma sessão de first')
    return errors


def validate_behavior(data: Any, base: Path, root: Path) -> list[str]:
    errors = provenance(data)
    if errors:
        return errors
    if data.get('host') != 'codex' or not data.get('version') or not data.get('model'):
        errors.append('host, versão ou modelo ausentes')
    cases = data.get('cases')
    if not isinstance(cases, list) or not all(isinstance(c, dict) for c in cases) or [(c.get('skill'), c.get('id')) for c in cases] != CASES:
        return errors + ['exige os seis casos exatos, na ordem declarada']
    stopped = False
    first_stop = next((c.get('execution_status') for c in cases if c.get('execution_status') != 'completed'), None)
    if first_stop == 'not_run':
        errors.append('not_run exige um technical_error anterior que justifique a parada')
    for case in cases:
        status = case.get('execution_status')
        if status not in ('completed', 'technical_error', 'not_run'):
            errors.append('execution_status inválido')
        if stopped and status != 'not_run':
            errors.append('execução após erro técnico ou interrupção')
        if status != 'completed':
            stopped = True
            if not case.get('reason') or not evidence(case.get('evidence'), base):
                errors.append('erro/não executado exige motivo e evidência')
            if case.get('judgments'):
                errors.append('erro técnico não recebe julgamento comportamental')
            continue
        if not case.get('session') or not evidence(case.get('native_evidence'), base):
            errors.append('caso concluído exige sessão e evidência de skill nativa')
        expected = expectations(root, case['skill'], case['id'])
        judgments = case.get('judgments')
        if (not isinstance(judgments, list) or not all(isinstance(j, dict) for j in judgments)
                or [j.get('index') for j in judgments] != list(range(len(expected)))):
            errors.append('julgamentos devem cobrir todas as expectativas uma vez')
            continue
        for judgment in judgments:
            if judgment.get('status') not in ('pass', 'fail', 'unassessable') or not evidence(judgment.get('evidence'), base):
                errors.append('julgamento sem estado ou evidência')
            if judgment.get('status') == 'unassessable' and not judgment.get('reason'):
                errors.append('unassessable exige motivo')
    return errors


def summarize_behavior(data: dict[str, Any]) -> dict[str, int]:
    result = dict(completed=0, technical_error=0, not_run=0, pass_count=0, fail_count=0, unassessable=0)
    for case in data['cases']:
        result[case['execution_status']] += 1
        if case['execution_status'] == 'completed':
            for judgment in case['judgments']:
                key = judgment['status'] + '_count' if judgment['status'] in ('pass', 'fail') else 'unassessable'
                result[key] += 1
    return result
