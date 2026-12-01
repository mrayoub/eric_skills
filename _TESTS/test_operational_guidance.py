"""Orientações operacionais: mapa do scorecard e destinos dos blueprints Mural."""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / 'scorecard-inovacao/references/estrutura-e-adaptacao.md'


def slug(heading):
    """Âncora no estilo GitHub: minúsculas, sem pontuação, espaços viram hífen."""
    text = unicodedata.normalize('NFC', heading.strip().lower())
    text = re.sub(r'[^\w\- ]', '', text)
    return text.replace(' ', '-')


def test_scorecard_map_matches_contract():
    """C2: os três pares título -> section_key coincidem com o contrato."""
    text = GUIDE.read_text(encoding='utf-8')
    pairs = dict(re.findall(r'^\| ([^|`]+?) \| `([a-z_]+)` \|$', text, re.M))
    assert pairs == {'Alinhamento e oportunidade': 'alignment_opportunity',
                     'Redução de riscos': 'risk_reduction', 'Próximo gate': 'next_gate'}
    sections = json.loads((ROOT / '_DESIGN_SYSTEM/response-sections.json').read_text(encoding='utf-8'))
    assert sorted(pairs.values()) == sorted(sections['innovation_scorecard'])
    schema = (ROOT / 'scorecard-inovacao/assets/design-system/contracts/innovation-scorecard.schema.json').read_text(encoding='utf-8')
    for key in pairs.values():
        assert f'"const": "{key}"' in schema, key


def test_scorecard_skill_link_anchor_resolves():
    """C2: o link do SKILL.md aponta para um título existente do mapa."""
    skill = (ROOT / 'scorecard-inovacao/SKILL.md').read_text(encoding='utf-8')
    anchors = re.findall(r'\(references/estrutura-e-adaptacao\.md#([^)]+)\)', skill)
    assert anchors, 'SKILL.md deve linkar o mapa antes do render'
    headings = {slug(h) for h in re.findall(r'^#+ (.+)$', GUIDE.read_text(encoding='utf-8'), re.M)}
    assert set(anchors) <= headings, (anchors, headings)


def test_mural_blueprints_name_current_skills_and_condition_automation():
    """C1: destinos atuais e automação condicionada à integração autorizada."""
    for workshop, report in [('workshop-3e', 'relatorio-3e'), ('workshop-4d', 'relatorio-4d')]:
        stage = workshop.split('-')[1]
        text = (ROOT / workshop / f'references/mural-board-{stage}-template.md').read_text(encoding='utf-8')
        assert workshop in text and report in text
        assert not re.search(r'\b(facilitate|compile)[_-]', text), workshop
        assert 'disponível e autorizada' in text
        assert not re.search(r'deve ser criado via `mcp\.', text), 'ferramenta Mural imposta sem condição'
