# consistencia_cards checks

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_sources.py --check`; `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/build_dist.py --check`
Plan: `.specs/features/consistencia_cards/plan.md`

## Checks

### S1 - Garantias determinísticas e integração

**C1** - WHEN plano, TC e LC tiverem referências para o mesmo par exato existente THEN a CLI SHALL retornar `consistent` e exit 0. (AC 1).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_consistent`

**C2** - IF o TC referenciado não estiver no conjunto aberto THEN a CLI SHALL retornar `incomplete`, exit 0 e a referência não resolvida, sem afirmar que o TC inexiste. (AC 2).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_open_missing`

**C3** - IF a mesma referência não resolvida ocorrer com `--closed` THEN a CLI SHALL retornar `incomplete` e exit 1. (AC 3).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_closed_missing`

**C4** - IF o LC pedir TC-01 versão 2 e o conjunto contiver somente TC-01 versão 1 THEN a CLI SHALL retornar `incomplete`, informar a versão solicitada e a disponível, sem substituir 2 por 1; exit 0 aberto e exit 1 fechado. (AC 4).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_wrong_version`

**C5** - WHEN TC-01 versões 1 e 2 coexistirem THEN a CLI SHALL resolver cada referência pela versão exata, sem tratar as duas versões como duplicação inválida. (AC 5).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_two_versions`

**C6** - IF dois JSONs diferentes declararem o mesmo ID e versão THEN a CLI SHALL retornar `invalid`; repetição do mesmo caminho ou cópias com o mesmo conteúdo JSON contam uma vez. (AC 6).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_conflicts`

**C7** - IF um LC referenciar sua própria identidade THEN a CLI SHALL rejeitar a autorreferência, preservando a garantia individual existente. (AC 7).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_self`

**C8** - The conferência SHALL aceitar versões existentes como `1` e `1.0.0`, sem exigir SemVer ou convertê-las uma na outra. (AC 8).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_version_strings`

**C9** - WHEN um plano sem `test_card_refs` for validado individualmente THEN o render SHALL manter sua compatibilidade; na conferência do conjunto, a ausência da lista deve ser indicada como cobertura de vínculo não verificável, status `incomplete`. (AC 9).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_legacy_plan`

**C10** - WHEN houver plano com Test Cards prospectivos sem Learning Cards THEN a CLI SHALL preservar validade do conjunto, sem exigir resultados de testes ainda não realizados. (AC 10).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_prospective`

**C11** - IF `test_card_refs` estiver presente e malformado THEN a conferência SHALL rejeitar o campo com caminho explícito, mesmo em documento marcado parcial. (AC 11).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_bad_refs`

**C12** - The conferência SHALL comparar identidade e versão, sem reprovar variação textual entre hipótese planejada e hipótese descrita no aprendizado. (AC 12).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_hypothesis_variation`

**C13** - The CLI SHALL ler somente os caminhos informados, sem varrer a pasta pessoal, consultar rede ou alterar arquivos de entrada. (AC 13).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_cli_local`

**C14** - WHEN um card for entregue isoladamente THEN as instruções SHALL preservar esse uso e explicar que validar o card não prova a presença do documento referenciado. (AC 14).
Proof: walk - ler as instruções distribuídas e conferir o limite explícito da garantia e o uso isolado, sem depender de skills irmãs.

**C15** - The pacotes com design system SHALL incluir a mesma CLI, funcionando sem instalação de skills irmãs. (AC 15).
Proof: `python3 -m pytest _TESTS/test_experiment_bundle.py::test_packages`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| CLI (3) | 0 C1 C2 · 1 C3 C6 · 2 C13 | - |
| Estados (3) | consistent C1 · incomplete C2 C3 C4 C9 · invalid C6 C7 | - |
| Entidades (3) | EXPERIMENT_PLAN C1 C9 · TEST_CARD C1 C5 · LEARNING_CARD C1 C7 | - |
| Landing (3) | test_card_refs C1 C11 · par exato C4 C5 C8 · conjunto aberto/fechado C2 C3 | - |
| Identidades (4) | mesmo arquivo C6 · cópia idêntica C6 · conflito C6 · versões coexistentes C5 | - |
| Tipos (3) | experiment_plan C9 C10 · test_card C10 · learning_card C7 C12 | - |
| Pacotes DS (13) | avaliacao-briefing-iqb C15 · briefing-inovacao C15 · experimentacao-inovacao C15 · gerador-cdt C15 · potencial-inovacao C15 · relatorio-3e C15 · relatorio-4d C15 · relatorio-5c C15 · relatorio-final-inovacao C15 · scorecard-inovacao C15 · workshop-3e C15 · workshop-4d C15 · workshop-5c C15 | - |

## Swept

- validation: C6, C7, C11, C13
- failure modes: C2, C3, C4, C13
- idempotency: C6
- authorization: n/a - CLI local somente leitura, sem rede ou escrita de dados do projeto.
- concurrency: n/a - funções puras por invocação, sem estado compartilhado.
- data lifecycle: C5, C8, C9
- dependency failure: C13
- state transitions: n/a - resultados calculados por execução, sem estado persistente.
- observability: C2, C4, C6

## Handoff

- **Settled mid-build:** user: "pode usando o /tlc-spec-lean os 5 planos".
- **Dispatched:** Verifier sub-agent independente (Claude Code) em f2e1236, 01/12/2026; relatório em verification.md.
- **Boundary:** implementado; achados do Verifier fechados em 5b91c49.
- **Abandoned:** none.
- **Walked:** C14: guia acessível nas três skills de experimentação/3E; preserva entrega isolada e não converte conjunto aberto incompleto em inexistência do documento. CLI somente leitura e pacotes independentes conferidos.
