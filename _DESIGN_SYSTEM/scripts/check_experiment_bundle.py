#!/usr/bin/env python3
"""Confere vínculos de um conjunto explícito; não substitui a validação individual."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

SAFE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
KINDS = {'experiment_plan', 'test_card', 'learning_card'}


def identity(value: Any) -> bool:
    return isinstance(value, str) and bool(SAFE.fullmatch(value))


def validate_plan_refs(content: dict[str, Any]) -> list[str]:
    if content.get('deliverable_type') != 'experiment_plan':
        return []
    meta = content.get('metadata', {})
    if 'test_card_refs' not in meta:
        return []
    refs = meta['test_card_refs']
    if not isinstance(refs, list):
        return ['metadata.test_card_refs: deve ser lista de pares ID/versão']
    errors = []
    for i, ref in enumerate(refs):
        if not isinstance(ref, dict) or not identity(ref.get('artifact_id')) or not identity(ref.get('content_version')):
            errors.append(f'metadata.test_card_refs[{i}]: exige artifact_id e content_version textuais válidos')
    return errors


def read_document(path: Path) -> dict[str, Any]:
    def bad_constant(value: str) -> None:
        raise ValueError(f'constante JSON inválida: {value}')

    def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'chave JSON duplicada: {key}')
            result[key] = value
        return result

    content = json.loads(path.read_text(encoding='utf-8'), parse_constant=bad_constant, object_pairs_hook=unique_keys)
    if not isinstance(content, dict) or content.get('deliverable_type') not in KINDS:
        raise ValueError('tipo suportado: experiment_plan, test_card ou learning_card')
    meta = content.get('metadata')
    if not isinstance(meta, dict) or not identity(meta.get('artifact_id')) or not identity(meta.get('content_version')):
        raise ValueError('metadata.artifact_id/content_version inválidos')
    return content


def check_bundle(paths: list[Path]) -> dict[str, Any]:
    documents: dict[tuple[str, str], dict[str, Any]] = {}
    findings: list[dict[str, Any]] = []

    def finding(code: str, source: str, path: str, target: str | None, version: str | None, message: str, **extra: Any) -> None:
        findings.append(dict(code=code, source_file=source, path=path, target_id=target,
                             target_version=version, message=message, **extra))

    for path in dict.fromkeys(p.resolve() for p in paths):
        content = read_document(path)
        meta = content['metadata']
        key = (meta['artifact_id'], meta['content_version'])
        canonical = json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
        if key in documents:
            if documents[key]['canonical'] != canonical:
                finding('identity_conflict', str(path), 'metadata', *key, 'mesmo ID/versão com conteúdo diferente')
            else:
                documents[key]['files'].append(str(path))
            continue
        documents[key] = dict(content=content, canonical=canonical, files=[str(path)])
    for (artifact, version), doc in documents.items():
        content, source = doc['content'], doc['files'][0]
        meta = content['metadata']
        refs: list[tuple[str, Any]] = []
        if content['deliverable_type'] == 'experiment_plan':
            errors = validate_plan_refs(content)
            for error in errors:
                finding('invalid_reference', source, error.split(':')[0], None, None, error)
            if 'test_card_refs' not in meta:
                finding('refs_not_declared', source, 'metadata.test_card_refs', None, None,
                        'lista não declarada: vínculo do plano não verificável neste conjunto')
            elif not errors:
                refs = [(f'metadata.test_card_refs[{i}]', r) for i, r in enumerate(meta['test_card_refs'])]
        elif content['deliverable_type'] == 'learning_card':
            ref = dict(artifact_id=meta.get('test_card_id'), content_version=meta.get('test_card_version'))
            if not identity(ref['artifact_id']) or not identity(ref['content_version']):
                finding('invalid_reference', source, 'metadata.test_card_id/test_card_version', None, None,
                        'Learning Card exige ID/versão do Test Card')
            elif ref['artifact_id'] == artifact:
                finding('self_reference', source, 'metadata.test_card_id', ref['artifact_id'], ref['content_version'],
                        'Learning Card não pode apontar para si mesmo')
            else:
                refs = [('metadata.test_card_id/test_card_version', ref)]
        for path, ref in refs:
            key = (ref['artifact_id'], ref['content_version'])
            target = documents.get(key)
            if target is not None:
                if target['content']['deliverable_type'] != 'test_card':
                    finding('target_type', source, path, *key, 'destino existente não é Test Card')
            else:
                versions = sorted(v for (a, v), d in documents.items() if a == key[0] and d['content']['deliverable_type'] == 'test_card')
                finding('unresolved_reference', source, path, *key,
                        'par ID/versão não disponível no conjunto informado', available_versions=versions)
    invalid = any(f['code'] not in {'unresolved_reference', 'refs_not_declared'} for f in findings)
    status = 'invalid' if invalid else 'incomplete' if findings else 'consistent'
    return dict(status=status, documents=[dict(artifact_id=a, content_version=v,
                deliverable_type=d['content']['deliverable_type'], files=d['files']) for (a, v), d in documents.items()], findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    parser.add_argument('--closed', action='store_true', help='declara que o inventário de arquivos está completo')
    args = parser.parse_args()
    try:
        result = check_bundle(args.files)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 1 if result['status'] == 'invalid' or (args.closed and result['status'] == 'incomplete') else 0


if __name__ == '__main__':
    sys.exit(main())
