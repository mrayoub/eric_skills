"""Contexto metodológico compartilhado, independente de títulos e paginação."""
from __future__ import annotations

METHODS = ('four_d', 'three_e', 'five_c')
EDITORIAL = {
    'cover': 'Abertura', 'challenge': 'Contextualização do desafio',
    'challenge_context': 'Contextualização do desafio', 'starting_point': 'Contextualização do desafio',
    'purpose': 'Finalidade do relatório', 'introduction': 'Introdução',
    'format': 'Estruturação do workshop', 'structuring': 'Estruturação do workshop',
    'scope': 'Escopo e fontes', 'executive_summary': 'Resumo',
    'conclusion': 'Conclusão', 'recommendations': 'Recomendações', 'next_steps': 'Próximos passos',
    'decision': 'Decisão', 'call_to_action': 'Chamada à ação', 'sources': 'Fontes',
    'divergences': 'Divergências', 'hypotheses': 'Hipóteses e próximos passos',
    'route': 'Estratégia de obtenção', 'analytical_synthesis': 'Síntese analítica',
}


def applies(content):
    return any(content.get('deliverable_type', '') in (m+'_report', m+'_presentation', m+'_official_report', m+'_official_presentation') for m in METHODS)


def stages(content):
    application = content.get('metadata', {}).get('method_application') or {}
    result = {}
    for session in application.get('sessions', []):
        for stage in session.get('stages', []):
            result[stage['id']] = (session, stage)
    return result


def canonical_stage(content, key):
    for stage_id in stages(content):
        if key == 'execution_'+stage_id or key in (stage_id+'_description', stage_id+'_execution', stage_id+'_outcome'):
            return stage_id
    return None


def label(content, key, refs=None):
    if not applies(content):
        return ''
    index = stages(content)
    canonical = canonical_stage(content, key)
    if canonical is None and key.endswith('_heading'):
        key = key.removesuffix('_heading')
        canonical = canonical_stage(content, key)
    ids = refs if refs is not None else ([canonical] if canonical else [])
    if ids:
        multiple_sessions = len(content.get('metadata', {}).get('method_application', {}).get('sessions', [])) > 1
        labels = []
        for sid in ids:
            session, stage = index[sid]
            text = stage['label']
            if multiple_sessions:
                text = str(session.get('label') or session['id']) + ': ' + text
            labels.append(text)
        return ('Síntese de ' if len(labels) > 1 else '') + ' e '.join(labels)
    return EDITORIAL.get(key, 'Etapa não informada')


def validate(content):
    if not applies(content):
        return []
    errors = []
    application = content.get('metadata', {}).get('method_application')
    if application is not None:
        if not isinstance(application, dict) or not isinstance(application.get('sessions'), list) or not application['sessions']:
            return ['method_application: informe sessões e etapas válidas']
        seen, sessions = set(), set()
        for session in application['sessions']:
            if not isinstance(session, dict) or not isinstance(session.get('id'), str) or not session['id'].strip() or not isinstance(session.get('stages'), list) or not session['stages']:
                return ['method_application: sessão sem identificação ou etapas']
            if session['id'] in sessions:
                errors.append('method_application: sessão repetida')
            sessions.add(session['id'])
            for stage in session['stages']:
                if not isinstance(stage, dict) or not isinstance(stage.get('id'), str) or not stage['id'].strip() or not isinstance(stage.get('label'), str) or not stage['label'].strip():
                    return ['method_application: etapa sem ID ou nome']
                if stage['id'] in seen:
                    errors.append('method_application: ID de etapa repetido')
                seen.add(stage['id'])
    index = stages(content)
    for block in content.get('blocks', []):
        data = block.get('data', {})
        if 'stage_refs' not in data:
            continue
        refs = data['stage_refs']
        if block['type'] != 'heading' or not isinstance(refs, list) or not refs or any(not isinstance(ref, str) for ref in refs):
            errors.append(f"{block['id']}.stage_refs: informe uma lista não vazia no heading")
            continue
        if len(set(refs)) != len(refs) or any(ref not in index for ref in refs):
            errors.append(f"{block['id']}.stage_refs: etapa inexistente ou repetida")
        expected = canonical_stage(content, data.get('section_key', ''))
        if expected and refs != [expected]:
            errors.append(f"{block['id']}.stage_refs: vínculo contradiz a seção canônica")
    return errors


class SectionTitle(str):
    """Texto compatível com consumidores antigos, com contexto durante o planejamento."""
    def __new__(cls, text, context='', section_key=''):
        obj = str.__new__(cls, text)
        obj.context, obj.section_key = context, section_key
        return obj

    def __getnewargs__(self):
        return str(self), self.context, self.section_key


def continued(title, suffix=' (continuação)'):
    context = getattr(title, 'context', '')
    if context:
        return SectionTitle(str(title), context if context.endswith(suffix) else context+suffix, getattr(title, 'section_key', ''))
    return SectionTitle(str(title)+suffix, '', getattr(title, 'section_key', ''))
