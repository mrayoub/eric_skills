#!/usr/bin/env python3
"""Gera os doze exemplos de revisão fora do repositório, com base comum por método."""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys

from workshop_sample_visuals import annotate_legacy

ROOT = Path(__file__).resolve().parents[1]


def load(kind):
    return json.loads((ROOT / '_SAMPLES_ENTREGAVEIS' / kind / 'input.json').read_text())


def legacy(method, form):
    item = load(method+'_'+form)
    base = load(method+'_official_report')
    text = {b['data']['section_key']: b['data']['text'] for b in base['blocks'] if b['type'] == 'paragraph'}
    item['blocks'] = []
    item['title'], item['summary'], item['citations'] = base['title'], base['summary'], base['citations']

    def section(key, title, value, source='F02', visual=None):
        item['blocks'].extend([
            {'id':'h_'+key, 'type':'heading', 'data':{'section_key':key, 'text':title, 'level':2}},
            {'id':'p_'+key, 'type':'paragraph', 'data':{'section_key':key, 'text':value}, 'citation_ids':[source]},
        ])
        if visual:
            for b in base['blocks']:
                if b['type'] in ('table','card_grid') and b['data'].get('section_key') == visual:
                    b=copy.deepcopy(b); b['id']='visual_'+key; b['data']['section_key']=key
                    item['blocks'].append(b)

    if form == 'report':
        if method == 'four_d':
            section('cover','O diagnóstico relaciona acompanhamento e registros dispersos',text['introduction'],'F01')
        section('executive_summary','Resumo',text['conclusion'])
        if method == 'four_d':
            section('d1_d2_diagnosis','D1 e D2 aprofundaram percepções e registros do fluxo',text['d1_execution']+' '+text['d2_execution'],visual='d2_execution')
            section('d2_process_journey','D2 Diagnosticar: a passagem entre áreas deixa registros dispersos',text['d2_outcome'])
            section('d3_strategic_consolidation','D3 Desenhar: alternativas respondem à passagem entre áreas',text['d3_execution']+' '+text['d3_outcome'],visual='d3_execution')
            section('d4_prioritization','D4 Decidir: a visão compartilhada recebeu mais créditos',text['d4_execution']+' '+text['d4_outcome'],visual='d4_execution')
            section('cross_themes','Atualização e responsabilidade atravessaram o aprofundamento','Registros dispersos, responsabilidade e atualização conectam jornada, alternativas e objeções. A recorrência qualitativa não mede a frequência no serviço.')
            section('analytical_synthesis','A passagem entre áreas precisa ser examinada antes de construir',text['conclusion'])
            section('solution_hypothesis','Uma visão compartilhada depende de atualização consistente',text['d3_outcome'])
        else:
            prefix,count = ('e',3) if method == 'three_e' else ('c',5)
            definition=json.loads((ROOT/'_DESIGN_SYSTEM/official-methods.json').read_text())[method]
            for i,stage in enumerate(definition['stages'],1):
                key=prefix+str(i)
                section(key,stage['label'],text[key+'_execution']+' '+text[key+'_outcome'],visual=key+'_execution')
            if method == 'three_e':
                section('traceability','O recorte mantém o vínculo entre dor e construção','Responsável, estado e previsão respondem à falta de continuidade dos registros observada no 4D. A dependência de atualização permanece aberta.')
                section('route','A rota depende da avaliação técnica antes de construir','Rota undecided: a avaliação de acesso e esforço ainda não permite escolher construção interna, contratação ou combinação. A rota não valida a solução.')
            else:
                section('scope','Escopo e fontes',text['structuring'],'F01')
                section('divergences','A preferência preserva a objeção sobre atualização','A objeção sobre previsão desatualizada permanece registrada. A distribuição de créditos por pessoa não estabelece posição institucional das organizações.')
                section('hypotheses','A consulta precisa ser testada com informação atualizada','Hipótese a testar, não decisão: a consulta permite acompanhar estado, responsável e previsão. Menos contatos é benefício esperado, sem medição. '+text['recommendations'])
        section('conclusion','As dependências precisam de avaliação antes do próximo avanço',text['conclusion']+' '+text['recommendations'])
    elif method == 'four_d':
        section('challenge','A falta de previsão orientou o aprofundamento do fluxo',text['introduction'],'F01')
        section('findings','O diagnóstico relaciona demora à passagem entre registros dispersos',text['d2_execution']+' '+text['d2_outcome'],visual='d2_execution')
        section('solution_hypothesis','Uma visão compartilhada depende de atualização entre as áreas',text['d3_outcome'],visual='d3_execution')
        section('convergence','A visão compartilhada recebeu oito dos doze créditos',text['d4_execution']+' '+text['d4_outcome'],visual='d4_execution')
        section('next_steps','O próximo avanço é estruturar escopo e atualização no 3E',text['recommendations'])
    elif method == 'three_e':
        section('solution','Responsável, estado e previsão delimitam o primeiro recorte',text['e1_execution']+' '+text['e1_outcome'])
        section('traceability','O recorte responde aos registros dispersos identificados no 4D','Responsável, estado e previsão respondem à dificuldade de continuidade. Integração automática e substituição de sistemas ficaram fora do primeiro recorte.')
        section('build_and_test','Atualização condiciona a construção e a simulação entre áreas',text['e2_execution']+' '+text['e3_execution'],visual='e2_execution')
        section('route','A avaliação técnica precisa anteceder a escolha da rota','Rota undecided: acesso, esforço e alternativas de obtenção seguem abertos. A construção permanece planejada; não houve resultado de eficácia.')
        section('next_steps','O critério precisa ser fechado antes da coleta',text['recommendations'])
    else:
        section('starting_point','A dúvida sobre andamento orientou a escuta com clientes',text['introduction'],'F01')
        section('format','A sessão percorreu as cinco etapas com seis representantes',text['structuring'],'F01')
        section('pains','A falta de previsão aparece quando o pedido muda de área',text['c2_execution']+' '+text['c2_outcome'],visual='c2_execution')
        section('pain_map','Estado e responsabilidade ajudam a explicar a dúvida sobre previsão',text['c3_execution'])
        section('mentions','Quatro dos seis presentes relataram procurar atendimento sem previsão','Quatro dos seis presentes relataram procurar atendimento sem previsão; dois citaram utilidade no protocolo. São relatos dos presentes, não votos nem prevalência no mercado.')
        section('diagnosis_check','A escuta aprofunda o diagnóstico sem medir frequência no serviço','O briefing é descritivo; não há série histórica de chamados. A escuta relacionou dúvidas à passagem entre áreas e à atualização de estado e responsável.')
        item['blocks'].append({'id':'comparison','type':'table','data':{'headers':['Base','Leitura','Limite'],'rows':[['Dúvidas de andamento','Estado e responsável','Sem frequência histórica'],['Protocolo útil','Aspecto que funciona','Dois relatos dos presentes']]},'citation_ids':['F02']})
        section('proposals','Os grupos propuseram consulta de andamento e avisos de mudança',text['c4_execution']+' '+text['c4_outcome'],visual='c4_execution')
        section('prioritization','A consulta recebeu quarenta dos sessenta créditos do C5',text['c5_execution']+' '+text['c5_outcome'],visual='c5_execution')
        section('next_steps','Atualização e acesso precisam de avaliação antes do teste',text['recommendations'])
    definition=json.loads((ROOT/'_DESIGN_SYSTEM/official-methods.json').read_text())[method]
    return annotate_legacy(item,method,definition)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir',required=True,type=Path)
    args=parser.parse_args()
    out=args.out_dir.resolve()
    if ROOT == out or ROOT in out.parents:
        parser.error('os samples de revisão devem ficar fora do projeto')
    out.mkdir(parents=True,exist_ok=False)
    catalog=json.loads((ROOT/'catalog.json').read_text())
    rows=[]
    for method,skill in [('four_d','relatorio-4d'),('three_e','relatorio-3e'),('five_c','relatorio-5c')]:
        method_folder=out/skill
        method_folder.mkdir()
        for form in ('official_report','official_presentation','report','presentation'):
            kind=method+'_'+form
            item=load(kind) if form.startswith('official') else legacy(method,form)
            item['metadata']['artifact_id']='review-'+kind.replace('_','-')
            item['metadata']['content_version']='1.0.0'
            folder=method_folder/form
            folder.mkdir()
            source=folder/'entrada.json'
            source.write_text(json.dumps(item,ensure_ascii=False,indent=2)+'\n')
            editable='docx' if form.endswith('report') else 'pptx'
            result=subprocess.run([sys.executable,str(ROOT/skill/'assets/design-system/scripts/render.py'),str(source),'--out-dir',str(folder),'--formats',f'json,pdf,html,{editable},md,txt'],capture_output=True,text=True)
            if result.returncode:raise RuntimeError(kind+'\n'+result.stdout+result.stderr)
            manifest=json.loads(next(folder.glob('*.manifest.json')).read_text())
            assert not manifest['unavailable'],manifest
            rows.append({'tipo':kind,'skill':skill,'skill_version':catalog['skills'][skill]['version'],'pasta':str(folder.relative_to(out)),'editavel':editable})
            print(kind+' OK',flush=True)
    links=[]
    for row in rows:
        folder=out/row['pasta']
        links.append('<tr><td>'+html.escape(row['skill'])+' '+row['skill_version']+'</td><td>'+html.escape(row['tipo'])+'</td><td>'+' · '.join('<a href="'+str(next(folder.glob('*.'+ext)).relative_to(out))+'">'+ext.upper()+'</a>' for ext in ('pdf','html',row['editavel'],'json'))+'</td></tr>')
    (out/'ABRIR-SAMPLES.html').write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Revisão de fases 4D, 3E e 5C</title><style>body{font:17px/1.6 system-ui;margin:40px;color:#14295e}table{border-collapse:collapse}th,td{padding:12px;border:1px solid #dde3ef}a{color:#1947ad}</style><h1>Samples com fases e composição visual</h1><p>Doze entregáveis. Cada método usa uma base fictícia comum nos seus quatro formatos. Os nomes e vínculos das fases permanecem visíveis; os dados não representam uma execução real.</p><table><tr><th>Skill</th><th>Entregável</th><th>Arquivos</th></tr>'+''.join(links)+'</table></html>')
    (out/'geracao.json').write_text(json.dumps({'ficticio':True,'types':[r['tipo'] for r in rows],'entregaveis':rows},ensure_ascii=False,indent=2)+'\n')
    print(str(out))


if __name__ == '__main__':
    main()
