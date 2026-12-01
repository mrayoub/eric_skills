#!/usr/bin/env python3
"""Apuração local de créditos D4/C5; não reconstitui votos ou decisões ausentes."""
from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path
import sys
from typing import Any


def number(value: Any, fractional: bool = True) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('exige número finito não negativo')
    try:
        decimal = Decimal(str(value))
        if not decimal.is_finite() or decimal < 0:
            raise ValueError('exige número finito não negativo')
        result = Fraction(decimal)
    except (InvalidOperation, OverflowError) as exc:
        raise ValueError('exige número finito não negativo') from exc
    if not fractional and result.denominator != 1:
        raise ValueError('crédito fracionário não permitido')
    return result


def output_number(value: Fraction) -> int | float:
    return value.numerator if value.denominator == 1 else float(value)


def apurar(receipt: Any) -> dict[str, Any]:
    findings: list[dict[str, str]] = []

    def error(path: str, message: str, code: str = 'invalid') -> None:
        findings.append(dict(code=code, path=path, message=message))

    empty = dict(status='invalid', available_credits=0, allocated_credits=0,
                 unused_credits=0, unexplained_credits=0, options=[], findings=findings)
    if not isinstance(receipt, dict):
        error('$', 'recibo deve ser objeto')
        return empty
    if type(receipt.get('schema_version')) is not int or receipt['schema_version'] != 1:
        error('schema_version', 'versão suportada: 1')
    for key in ['voting_id']:
        if not isinstance(receipt.get(key), str) or not receipt[key].strip():
            error(key, 'ID textual não vazio obrigatório')
    if receipt.get('official_stage_id') not in ('d4', 'c5'):
        error('official_stage_id', 'estágio deve ser d4 ou c5')
    if receipt.get('unit') not in ('person', 'organization'):
        error('unit', 'unidade deve ser person ou organization')
    fractional = receipt.get('allow_fractional', False)
    if type(fractional) is not bool:
        error('allow_fractional', 'deve ser booleano')
        fractional = False
    for key in ['eligible', 'options', 'allocations', 'unused', 'citation_ids']:
        if not isinstance(receipt.get(key), list):
            error(key, 'lista obrigatória')
    if findings:
        return empty
    if not receipt['eligible'] or not receipt['options']:
        error('eligible/options', 'exige ao menos um elegível e uma alternativa')
    if not receipt['citation_ids'] or any(not isinstance(c, str) or not c.strip() for c in receipt['citation_ids']):
        error('citation_ids', 'fonte/localizador obrigatório por ID de citação')

    def numeric(value: Any, path: str) -> Fraction:
        try:
            return number(value, fractional)
        except ValueError as exc:
            error(path, str(exc))
            return Fraction(0)

    eligible: dict[str, Fraction] = {}
    labels: dict[str, str] = {}
    for key, dest in [('eligible', eligible), ('options', labels)]:
        for i, item in enumerate(receipt[key]):
            path = f'{key}[{i}]'
            if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id'].strip():
                error(path, 'ID textual não vazio obrigatório')
                continue
            identity = item['id']
            if identity in dest:
                error(path + '.id', 'ID duplicado')
                continue
            if key == 'eligible':
                dest[identity] = numeric(item.get('quota'), path + '.quota')
            elif not isinstance(item.get('label'), str) or not item['label'].strip():
                error(path + '.label', 'rótulo não vazio obrigatório')
            else:
                dest[identity] = item['label']
    allocated = {i: Fraction(0) for i in eligible}
    unused = {i: Fraction(0) for i in eligible}
    totals = {i: Fraction(0) for i in labels}
    for key in ['allocations', 'unused']:
        for i, item in enumerate(receipt[key]):
            path = f'{key}[{i}]'
            if not isinstance(item, dict):
                error(path, 'registro deve ser objeto')
                continue
            unit = item.get('unit_id')
            if not isinstance(unit, str) or unit not in eligible:
                error(path + '.unit_id', 'elegível desconhecido')
                continue
            credits = numeric(item.get('credits'), path + '.credits')
            if key == 'unused':
                if not isinstance(item.get('reason'), str) or not item['reason'].strip():
                    error(path + '.reason', 'saldo exige motivo documentado')
                unused[unit] += credits
            else:
                option = item.get('option_id')
                if not isinstance(option, str) or option not in labels:
                    error(path + '.option_id', 'alternativa desconhecida')
                    continue
                allocated[unit] += credits
                totals[option] += credits
    unexplained = Fraction(0)
    for unit, quota in eligible.items():
        balance = quota - allocated[unit] - unused[unit]
        if balance < 0:
            error(f'eligible.{unit}', 'alocado mais saldo excede a cota individual')
        elif balance > 0:
            unexplained += balance
            error(f'eligible.{unit}', f'saldo sem explicação: {output_number(balance)}', 'incomplete')
    status = 'invalid' if any(f['code'] == 'invalid' for f in findings) else 'incomplete' if findings else 'consistent'
    options = []
    for identity in sorted(totals, key=lambda i: (-totals[i], i)):
        rank = 1 + sum(v > totals[identity] for v in totals.values())
        options.append(dict(id=identity, credits=output_number(totals[identity]), rank=rank))
    return dict(status=status, available_credits=output_number(sum(eligible.values(), Fraction(0))),
                allocated_credits=output_number(sum(allocated.values(), Fraction(0))),
                unused_credits=output_number(sum(unused.values(), Fraction(0))),
                unexplained_credits=output_number(unexplained), options=options, findings=findings)


def validate_content(content: dict[str, Any]) -> list[str]:
    meta = content.get('metadata', {})
    if 'voting_records' not in meta:
        if any('voting_id' in b.get('data', {}) for b in content.get('blocks', [])):
            return ['voting_records: tabela vinculada sem recibo']
        return []
    records = meta['voting_records']
    if not isinstance(records, list) or not records:
        return ['metadata.voting_records: lista não vazia obrigatória quando presente']
    errors: list[str] = []
    known: dict[str, tuple[dict, dict]] = {}
    citations = {c.get('id') for c in content.get('citations', [])}
    for i, receipt in enumerate(records):
        result = apurar(receipt)
        prefix = f'metadata.voting_records[{i}]'
        identity = receipt.get('voting_id') if isinstance(receipt, dict) else None
        if result['status'] == 'invalid':
            errors.extend(f'{prefix}.{f["path"]}: {f["message"]}' for f in result['findings'])
            continue
        if identity in known:
            errors.append(f'{prefix}.voting_id: ID duplicado')
        known[identity] = (receipt, result)
        if set(receipt['citation_ids']) - citations:
            errors.append(f'{prefix}.citation_ids: citações inexistentes')
        if result['status'] == 'incomplete':
            gaps = meta.get('voting_gaps', [])
            visible_text = [b.get('data', {}).get('text') for b in content.get('blocks', [])
                            if b.get('type') == 'paragraph']
            if meta.get('completeness') != 'partial' or not isinstance(gaps, list) or not any(
                    isinstance(g, str) and g.startswith(identity + ':') and g[len(identity)+1:].strip()
                    and any(isinstance(text, str) and g in text for text in visible_text) for g in gaps):
                errors.append(f'{prefix}: voting incompleta exige partial e voting_gaps com "{identity}: lacuna"')
        if 'session_id' in receipt or 'stage_id' in receipt:
            application = meta.get('method_application')
            sessions = application.get('sessions') if isinstance(application, dict) else None
            if not isinstance(sessions, list) or any(not isinstance(s, dict) or not isinstance(s.get('stages'), list)
                    or any(not isinstance(stage, dict) for stage in s['stages']) for s in sessions):
                errors.append(f'{prefix}.session_id/stage_id: inventário aplicado inválido ou ausente')
                continue
            matches = [stage for session in sessions if session.get('id') == receipt.get('session_id')
                       for stage in session.get('stages', []) if stage.get('id') == receipt.get('stage_id')]
            if not any(receipt['official_stage_id'] in stage.get('official_stage_ids', []) for stage in matches):
                errors.append(f'{prefix}.session_id/stage_id: estágio aplicado não localizado')
    for block in content.get('blocks', []):
        data = block.get('data', {})
        if 'voting_id' not in data:
            continue
        identity = data['voting_id']
        prefix = f'blocks.{block.get("id")}.voting_id'
        if not isinstance(identity, str) or identity not in known:
            errors.append(f'{prefix}: recibo desconhecido')
            continue
        receipt, result = known[identity]
        ids = data.get('voting_option_ids')
        rows = data.get('rows')
        expected = {o['id']: o['credits'] for o in result['options']}
        if (block.get('type') != 'table' or data.get('columns') != ['Alternativa', 'Créditos']
                or 'headers' in data or not isinstance(ids, list) or not all(isinstance(x, str) for x in ids)
                or len(ids) != len(expected) or set(ids) != set(expected) or not isinstance(rows, list) or len(rows) != len(ids)):
            errors.append(f'{prefix}: tabela de apuração deve conter todas as alternativas e duas colunas canônicas')
            continue
        labels = {o['id']: o['label'] for o in receipt['options']}
        for identity, row in zip(ids, rows):
            try:
                valid = isinstance(row, list) and len(row) == 2 and row[0] == labels[identity] and number(row[1]) == number(expected[identity])
            except ValueError:
                valid = False
            if not valid:
                errors.append(f'{prefix}: linha da alternativa {identity} diverge do recibo')
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    try:
        result = apurar(json.loads(args.receipt.read_text(encoding='utf-8')))
    except (OSError, ValueError) as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0 if result['status'] == 'consistent' else 1


if __name__ == '__main__':
    sys.exit(main())
