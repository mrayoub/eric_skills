"""Componentes fictícios sustentados pelos próprios cenários de demonstração."""
import copy


def enrich(item, method):
    result = []
    sessions = item['metadata']['method_application']['sessions']
    for block in item['blocks']:
        result.append(block)
        if block['type'] != 'paragraph':
            continue
        key = block['data'].get('section_key', '')
        for session in sessions:
            for index, stage in enumerate(session['stages']):
                if session['variant'] == 'adapted' and index == len(session['stages']) - 1:
                    continue
                if key not in ('execution_'+stage['id'], stage['id']+'_execution'):
                    continue
                sid = stage['official_stage_ids'][0] if stage['official_stage_ids'] else ''
                cards, table = None, None
                if method == 'five_c' and sid == 'c2':
                    cards = [('Previsão ausente', 'Quatro dos seis presentes procuraram atendimento sem previsão.'), ('Protocolo útil', 'Dois presentes citaram utilidade no protocolo de abertura.')]
                elif method == 'five_c' and sid == 'c4':
                    cards = [('Consulta de andamento', 'Estado, previsão e responsável disponíveis para consulta.'), ('Avisos de mudança', 'Informar quando estado, previsão ou responsável mudarem.')]
                elif method == 'five_c' and sid == 'c5':
                    table = (['Proposta', 'Créditos'], [['Consulta de andamento', '40'], ['Avisos de mudança', '20']])
                elif method == 'four_d' and sid == 'd2':
                    cards = [('Registros dispersos', 'Protocolo, previsão e responsável em registros diferentes.'), ('Passagem entre áreas', 'Atendimento e operação relacionaram a passagem ao retrabalho.')]
                elif method == 'four_d' and sid == 'd3':
                    cards = [('Visão compartilhada', 'Reunir os registros de acompanhamento.'), ('Aviso de mudança', 'Comunicar mudanças no pedido.'), ('Revisão do repasse', 'Reexaminar a passagem entre áreas.')]
                elif method == 'four_d' and sid == 'd4':
                    table = (['Alternativa', 'Créditos'], [['Visão compartilhada', '8'], ['Aviso de mudança', '3'], ['Revisão do repasse', '1']])
                elif method == 'three_e' and sid == 'e2':
                    cards = [('Atendimento', 'Abrirá o registro do pedido.'), ('Operação', 'Atualizará a passagem entre áreas.'), ('Apoio técnico', 'Verificará acesso e esforço de manutenção.')]
                elif method == 'three_e' and sid == 'e3':
                    table = (['Observação planejada', 'Situação'], [['Atualizações e tempo de registro', 'Simulação ainda não executada'], ['Critério do teste', 'A fechar antes da coleta']])
                if cards:
                    result.append({'id': 'visual_'+key, 'type': 'card_grid', 'data': {'section_key': key, 'columns': min(3, len(cards)), 'cards': [{'title': title, 'text': text} for title, text in cards]}, 'citation_ids': ['F02']})
                if table:
                    result.append({'id': 'visual_'+key, 'type': 'table', 'data': {'section_key': key, 'headers': table[0], 'rows': table[1]}, 'citation_ids': ['F02']})
    item['blocks'] = result
    return item


LEGACY_REFS = {
    'four_d': {'findings': ['d1','d2'], 'solution_hypothesis': ['d3','d4'], 'convergence': ['d4'], 'd1_d2_diagnosis': ['d1','d2'], 'd2_process_journey': ['d2'], 'd3_strategic_consolidation': ['d3'], 'd4_prioritization': ['d4'], 'cross_themes': ['d1','d2','d3','d4']},
    'three_e': {'solution': ['e1'], 'traceability': ['e1','e2'], 'build_and_test': ['e2','e3'], 'e1': ['e1'], 'e2': ['e2'], 'e3': ['e3']},
    'five_c': {'pains': ['c2'], 'pain_map': ['c2','c3'], 'mentions': ['c3'], 'diagnosis_check': ['c1','c2','c3'], 'proposals': ['c4'], 'prioritization': ['c5'], **{'c'+str(i): ['c'+str(i)] for i in range(1,6)}},
}


def annotate_legacy(item, method, definition):
    item['metadata']['method_application'] = {'sessions': [{'id': 'sessao', 'variant': 'standard', 'stages': [{**copy.deepcopy(s), 'official_stage_ids': [s['id']]} for s in definition['stages']], 'out_of_scope_stages': [], 'adaptation_reason': ''}]}
    for block in item['blocks']:
        if block['type'] != 'heading':
            continue
        key = block['data'].get('section_key', '').removesuffix('_heading')
        if key in LEGACY_REFS[method]:
            block['data']['stage_refs'] = LEGACY_REFS[method][key]
    return item
