"""Provas das obrigações aprovadas para fases e composição dos três métodos."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
DS = ROOT / '_DESIGN_SYSTEM'
METHODS = ('four_d', 'three_e', 'five_c')
KINDS = [m + '_' + form for m in METHODS for form in ('report', 'presentation', 'official_report', 'official_presentation')]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sample(kind):
    return json.loads((ROOT / '_SAMPLES_ENTREGAVEIS' / kind / 'input.json').read_text())


def renderer():
    return module(DS / 'scripts/render.py', 'context_render')


def ctx():
    return module(DS / 'scripts/workshop_context.py', 'context_rules')


def validate(item):
    return renderer().validate(item, json.loads((DS / 'profiles.json').read_text()))


@pytest.mark.parametrize('method', METHODS)
def test_context_resolution(method):
    item = sample(method + '_official_presentation')
    context = ctx()
    session = item['metadata']['method_application']['sessions'][0]
    first, second = session['stages'][:2]
    assert context.label(item, 'execution_' + first['id']) == first['label']
    assert context.label(item, 'map', [first['id'], second['id']]) == 'Síntese de ' + first['label'] + ' e ' + second['label']
    for key, expected in [('cover', 'Abertura'), ('structuring', 'Estruturação do workshop'), ('conclusion', 'Conclusão'), ('decision', 'Decisão'), ('sources', 'Fontes')]:
        assert context.label(item, key) == expected
    session['variant'] = 'adapted'
    session['adaptation_reason'] = 'A rodada foi adaptada conforme seu objetivo.'
    first['label'] = 'Confrontar condições'
    assert context.label(item, 'execution_' + first['id']) == 'Confrontar condições'
    other = copy.deepcopy(session)
    other['id'] = 'remoto'
    for stage in other['stages']:
        stage['id'] = 'remoto_' + stage['id']
    item['metadata']['method_application']['sessions'].append(other)
    assert 'remoto' in context.label(item, 'execution_' + other['stages'][0]['id'])
    assert first['label'] in context.label(item, 'execution_' + first['id'])
    first['id'] += '_heading'
    assert first['label'] in context.label(item, 'execution_' + first['id'])


@pytest.mark.parametrize('method', METHODS)
def test_invalid_references(method, tmp_path):
    item = sample(method + '_official_presentation')
    stages = item['metadata']['method_application']['sessions'][0]['stages']
    heading = next(b for b in item['blocks'] if b['type'] == 'heading' and b['data']['section_key'] == 'execution_' + stages[0]['id'])
    for refs in (['absent'], [stages[0]['id'], stages[0]['id']], [stages[1]['id']], 'not-a-list'):
        bad = copy.deepcopy(item)
        next(b for b in bad['blocks'] if b['id'] == heading['id'])['data']['stage_refs'] = refs
        with pytest.raises(ValueError, match='stage_refs'):
            validate(bad)
    old = sample(method + '_presentation')
    old['metadata'].pop('method_application', None)
    next(b for b in old['blocks'] if b['type'] == 'heading')['data']['stage_refs'] = ['unknown']
    with pytest.raises(ValueError, match='stage_refs'):
        validate(old)


@pytest.mark.parametrize('method', METHODS)
def test_legacy_fallback(method):
    item = sample(method + '_presentation')
    item['metadata'].pop('method_application', None)
    for block in item['blocks']:
        block['data'].pop('stage_refs', None)
    validate(item)
    assert ctx().label(item, 'unknown_section') == 'Etapa não informada'


@pytest.mark.parametrize('kind', [k for k in KINDS if k.endswith('presentation')])
def test_presentation_exports(kind, tmp_path):
    from pypdf import PdfReader
    from pptx import Presentation
    r = renderer()
    item = sample(kind)
    profile = validate(item)
    tokens = json.loads((DS / 'tokens.json').read_text())
    pdf = tmp_path / 'sample.pdf'
    pptx = tmp_path / 'sample.pptx'
    r.render_pdf_reportlab(item, tokens, profile, pdf)
    r.render_pptx(item, tokens, pptx)
    html = r.render_presentation_html(item, tokens)
    pages = PdfReader(pdf).pages
    deck = Presentation(pptx)
    assert len(pages) == len(deck.slides)
    for page, slide in zip(pages, deck.slides):
        pdf_text = page.extract_text() or ''
        editable = '\n'.join(s.text for s in slide.shapes if s.has_text_frame)
        assert 'Etapa não informada' not in pdf_text
        contexts = [s.text for s in slide.shapes if s.name == 'contexto_workshop']
        assert len(contexts) == 1
        assert contexts[0] in pdf_text
        assert contexts[0] in html
        assert contexts[0] in editable
    # Uma tabela extensa cria continuações que devem manter a fase.
    first = next(b for b in item['blocks'] if b['type'] == 'heading' and (b['data'].get('stage_refs') or ctx().canonical_stage(item, b['data'].get('section_key', ''))))
    long_item = copy.deepcopy(item)
    long_item['metadata']['completeness'] = 'partial'
    # Exercita o planner diretamente; o exemplo é uma seção isolada, não documento completo.
    long_item['blocks'] = [first, {'id': 'long', 'type': 'table', 'data': {'headers': ['Código', 'Descrição'], 'rows': [[str(i), 'registro de acompanhamento'] for i in range(45)]}, 'citation_ids': [item['citations'][0]['id']]}]
    pdfmod = r.pdf_module()
    slides = pdfmod.plan_slides(long_item, r.block_text, r.table_rows, r.table_views, 800, 260, lambda lines: True)
    titles = [payload[0] for mode, payload in slides if mode == 'section']
    assert len(titles) > 1
    assert all(title.context.removesuffix(' (continuação)') == titles[0].context for title in titles)
    assert any('continuação' in title.context or 'continuação' in title for title in titles)
    # Texto extenso também deve conservar cada palavra nos três formatos.
    long_item['blocks'] = [first, {'id': 'long', 'type': 'rich_text', 'data': {'text': ' '.join('PALAVRA%04d' % i for i in range(360))}, 'citation_ids': [item['citations'][0]['id']]}]
    r.render_pdf_reportlab(long_item, tokens, profile, pdf)
    r.render_pptx(long_item, tokens, pptx)
    long_html = r.render_presentation_html(long_item, tokens)
    pdf_pages = PdfReader(pdf).pages
    long_deck = Presentation(pptx)
    assert len(pdf_pages) == len(long_deck.slides)
    texts = [' '.join(p.extract_text() or '' for p in pdf_pages), ' '.join(s.text for slide in long_deck.slides for s in slide.shapes if s.has_text_frame), long_html]
    for text in texts:
        for i in range(360):
            assert text.count('PALAVRA%04d' % i) == 1
    contexts = [s.text for slide in long_deck.slides for s in slide.shapes if s.name == 'contexto_workshop']
    assert any('continuação' in text for text in contexts)


@pytest.mark.parametrize('method', METHODS)
def test_report_groups(method, tmp_path):
    from pypdf import PdfReader
    from docx import Document
    r = renderer()
    item = sample(method + '_official_report')
    profile = validate(item)
    tokens = json.loads((DS / 'tokens.json').read_text())
    pdf = tmp_path / 'report.pdf'
    docx = tmp_path / 'report.docx'
    r.render_pdf_reportlab(item, tokens, profile, pdf)
    r.render_docx(item, tokens, profile, docx)
    html = r.render_report_html(item, tokens, profile)
    text = ' '.join((p.extract_text() or '') for p in PdfReader(pdf).pages)
    doc = Document(docx)
    editable = ' '.join(n.text or '' for n in doc.element.body.xpath('.//w:t'))
    for stage in item['metadata']['method_application']['sessions'][0]['stages']:
        assert stage['label'].casefold() in text.casefold()
        assert stage['label'] in editable and stage['label'] in html
    for label in ('Descrição da etapa', 'Execução realizada', 'Desfecho'):
        assert label.casefold() in text.casefold()
        assert label in editable and label in html
    # Conjunto grande precisa dividir com cabeçalho repetido; nunca perder palavras.
    stage = item['metadata']['method_application']['sessions'][0]['stages'][0]
    target = next(b for b in item['blocks'] if b['type'] == 'paragraph' and b['data']['section_key'] == stage['id'] + '_execution')
    target['data']['text'] = ' '.join('REGISTRO%04d' % i for i in range(850))
    r.render_pdf_reportlab(item, tokens, profile, pdf)
    pages = PdfReader(pdf).pages
    matching = [p.extract_text() or '' for p in pages if re.search(r'REGISTRO\d{4}', p.extract_text() or '')]
    assert len(matching) > 1
    assert all(stage['label'].casefold() in page.casefold() for page in matching)
    assert 'continuação' in matching[1].casefold()
    combined = ' '.join(matching)
    for i in range(850):
        assert combined.count('REGISTRO%04d' % i) == 1


@pytest.mark.parametrize('kind', [k for k in KINDS if k.endswith('report') and '_official_' not in k])
def test_legacy_report(kind, tmp_path):
    r = renderer()
    item = sample(kind)
    validate(item)
    html = r.render_report_html(item, json.loads((DS / 'tokens.json').read_text()), validate(item))
    assert 'depreciad' in html.lower()
    assert all(b['data']['text'] in html or b['data']['text'].upper() in html for b in item['blocks'] if b['type'] == 'heading' and len(b['data'].get('text', '')) < 70)


@pytest.mark.parametrize('method', METHODS)
def test_samples_components(method):
    for form in ('report', 'presentation', 'official_report', 'official_presentation'):
        item = sample(method + '_' + form)
        validate(item)
        assert any(b['type'] in ('table', 'card_grid') for b in item['blocks'])
        if form.endswith('presentation'):
            for b in item['blocks']:
                if b['type'] == 'heading':
                    assert ctx().label(item, b['data'].get('section_key', ''), b['data'].get('stage_refs')) != 'Etapa não informada'
    text = (ROOT / {'four_d': 'relatorio-4d', 'three_e': 'relatorio-3e', 'five_c': 'relatorio-5c'}[method] / 'references/entregaveis-oficiais.md').read_text()
    assert 'stage_refs' in text and 'continua' in text


def test_layout_context(tmp_path, monkeypatch):
    from pptx import Presentation
    r = renderer()
    for method in METHODS:
        for form in ('presentation', 'official_presentation'):
            slots = r.load_presentation_layout(method + '_' + form)
            assert 'contexto_workshop' in slots
            slot = slots['contexto_workshop']
            assert slot['height'] > 0 and slot['width'] > 0
    page = (ROOT / '_LAYOUT_STUDIO/index.html').read_text()
    assert 'contexto_workshop' in page
    original = r.load_presentation_layout
    def moved(kind):
        slots = original(kind)
        if slots and 'contexto_workshop' in slots:
            slots['contexto_workshop']['x'] = 23
        return slots
    monkeypatch.setattr(r, 'load_presentation_layout', moved)
    item = sample('five_c_official_presentation')
    tokens = json.loads((DS / 'tokens.json').read_text())
    r.render_pptx(item, tokens, tmp_path/'moved.pptx')
    for slide in Presentation(tmp_path/'moved.pptx').slides:
        shape = next(shape for shape in slide.shapes if shape.name == 'contexto_workshop')
        assert abs(shape.left/914400*25.4-23) < .01
        assert all(run.font.size.pt >= 12 for p in shape.text_frame.paragraphs for run in p.runs)
    output = r.render_presentation_html(item, tokens)
    assert 'left: 23mm;' in output


def test_compatibility():
    r = renderer()
    item = sample('executive_presentation')
    assert ctx().label(item, 'unknown') == ''
    validate(item)
    for kind in KINDS:
        validate(sample(kind))


def test_distribution():
    for script in ('sync_shared.py', 'build_catalog.py', 'build_dist.py'):
        p = subprocess.run([sys.executable, str(ROOT / '_TOOLS' / script), '--check'], text=True, capture_output=True)
        assert p.returncode == 0, p.stdout + p.stderr


def test_downloads():
    evidence = json.loads((ROOT / '.specs/features/referencias_fases_estilo_5c/evidence/downloads.json').read_text())
    assert evidence['previous_unchanged'] is True
    assert sorted(evidence['types']) == sorted(KINDS)
    assert evidence['validated'] is True
    if os.environ.get('CI') and not Path(evidence['folder']).is_dir():
        pytest.skip('prova local de Downloads; artefatos pessoais não acompanham o checkout de CI')
    for entry in evidence['files']:
        path = Path(evidence['folder']) / entry['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256']
    for entry in evidence['previous_files']:
        path = Path(evidence['previous_folder']) / entry['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256']
    for kind in KINDS:
        assert any(entry['type'] == kind for entry in evidence['deliverables'])
