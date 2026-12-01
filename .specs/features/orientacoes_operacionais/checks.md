# Orientações operacionais checks

Mutations: 3
Build: `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/build_dist.py --check`; `python3 _TOOLS/check_channels.py --sem-npx`
Plan: `.specs/features/orientacoes_operacionais/plan.md`

## Checks

### S1 - Orientação e pacotes coerentes

**C1** - Quatro destinos atuais nos blueprints, sem promessa incondicional de automação (AC 1, 2, 3).
Proof: walk - ler os dois blueprints Mural, os destinos workshop-3e/4d e relatorio-3e/4d e a condição de ferramenta disponível e autorizada.

**C2** - Três pares título→section_key exatos, acessíveis antes do render, sem impor seções auxiliares (AC 4, 5, 6).
Proof: walk - seguir o link do SKILL.md e confrontar os três pares com response-sections.json e innovation-scorecard.schema.json.

**C3** - Contratos, escala e originais históricos permanecem iguais (AC 7, 8).
Proof: walk - conferir diff contra f50ed02 restrito às instruções operacionais e ao mapa; nenhum original RC6 ou rubric alterado.

**C4** - Pacotes reproduzíveis e catálogo correspondem às fontes (AC 9).
Proof: `python3 -m pytest _TESTS/test_distribution.py::PackageTests::test_checked_in_packages_are_current`
Proof: `python3 -m pytest _TESTS/test_distribution.py::PackageTests::test_package_matches_distributable_files_and_is_reproducible`

**C5** - Mapa título→section_key, âncora do SKILL.md e destinos/condição dos blueprints ficam presos por teste, não só pela atualidade do pacote (finding do Verifier sobre AC 1, 3, 4).
Proof: `python3 -m pytest _TESTS/test_operational_guidance.py`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Destinos (4) | workshop-3e C1 · relatorio-3e C1 · workshop-4d C1 · relatorio-4d C1 | - |
| Chaves (3) | alignment_opportunity C2 · risk_reduction C2 · next_gate C2 | - |
| Contratos preservados (3) | IDs C3 · escala C3 · originais C3 | - |
| Skills editoriais (3) | workshop-3e C4 · workshop-4d C4 · scorecard-inovacao C4 | - |

## Swept

- validation: C2, C4
- failure modes: existing - CIs obrigatórios bloqueiam pacote desatualizado.
- idempotency: n/a - edição de documentos sem operação transacional.
- authorization: C1; não cria integração nem publica boards.
- concurrency: n/a - sem estado compartilhado em execução.
- data lifecycle: C3
- dependency failure: C1
- state transitions: n/a - sem novos estados.
- observability: C2, C4

## Handoff

- **Settled mid-build:** user: "pode usando o /tlc-spec-lean os 5 planos".
- **Dispatched:** Verifier sub-agent independente (Claude Code) em f2e1236, 01/12/2026; relatório em verification.md.
- **Boundary:** implementado; achados do Verifier fechados em 5b91c49.
- **Abandoned:** none.
- **Walked:** C1: quatro nomes ativos corrigidos nos dois blueprints, automação depende de ferramenta disponível/autorizada. C2: link seguido do SKILL.md ao mapa; três pares confrontados com schema e response-sections existentes. C3: diff dos arquivos editoriais conferido; originais RC6, rubrica e IDs não mudaram. As demais versões mudam pelos validadores compartilhados dos itens 2/4, não pela edição editorial.
