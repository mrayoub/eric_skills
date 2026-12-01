# piloto_evals_comportamentais checks

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_catalog.py --check`
Plan: `.specs/features/piloto_evals_comportamentais/plan.md`

## Checks

### S1 - Coleta com limites observáveis

**C1** - Seis casos exatos, hashes do snapshot e pacote de produtor sem expectativas (AC 1, 2).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_behavior_selection`

**C2** - Execução nativa por caso em conversa nova ou technical_error documentado; sem substituto de skill (AC 3, 4).
Proof: walk - examinar os resultados revisados, a trilha nativa e os motivos técnicos; registrar cenários indisponíveis sem apresentá-los como comportamento aprovado.

**C3** - No máximo seis casos sequenciais, parada no primeiro erro e restantes not_run (AC 5, 6).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_behavior_stop`

**C4** - Toda expectativa tem julgamento/evidência e unassessable não aumenta acertos (AC 7, 8, 9, 10, 11, 12).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_behavior_judgments`

**C5** - Conclusão limitada ao snapshot/host/modelo/casos; histórico de triggers preservado (AC 13, 15).
Proof: walk - examinar os resultados revisados, a trilha nativa e os motivos técnicos; registrar cenários indisponíveis sem apresentá-los como comportamento aprovado.

**C6** - Revisão diferente do produtor sobre saídas e evidências (AC 14).
Proof: walk - examinar os resultados revisados, a trilha nativa e os motivos técnicos; registrar cenários indisponíveis sem apresentá-los como comportamento aprovado.

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Casos (6) | briefing-inovacao:1 C1 C2 · briefing-inovacao:2 C1 C2 · avaliacao-briefing-iqb:1 C1 C2 · avaliacao-briefing-iqb:2 C1 C2 · relatorio-4d:1 C1 C2 · relatorio-4d:2 C1 C2 | - |
| Execução (3) | completed C2 C3 · technical_error C2 C3 · not_run C3 | - |
| Julgamento (3) | pass C4 · fail C4 · unassessable C4 | - |
| Entidades (4) | PILOTO C1 · CASO C1 · EXECUCAO C2 · JULGAMENTO C4 | - |
| Landing (2) | proveniência C1 C5 · estado C3 | - |

## Swept

- validation: C1, C3
- failure modes: C2, C3
- idempotency: n/a - coleta não repete automaticamente chamadas ou cenários.
- authorization: existing - apenas acesso já disponível, zero despesa adicional; não altera contas.
- concurrency: n/a - casos sequenciais, registros locais por rodada.
- data lifecycle: C1; snapshot congelado e material fictício.
- dependency failure: C2, C3
- state transitions: C1, C3
- observability: C1, C2, C3

## Handoff

- **Settled mid-build:** user: "pode usando o /tlc-spec-lean os 5 planos".
- **Dispatched:** Verifier sub-agent independente (Claude Code) em 438eda1, 01/12/2026; relatório em verification.md.
- **Boundary:** coleta concluída em 01/12/2026; achados do Verifier fechados em 7e8e8e9; casos 4D precisam de nova rodada com timeout maior aprovado.
- **Abandoned:** none.
- **Walked:** C2/C5/C6: seis casos sequenciais no Codex com skill nativa; 4 completed, relatorio-4d:1 technical_error (timeout 300 s), relatorio-4d:2 not_run. Avaliador Claude Code, diferente do produtor, julgou 25 expectativas (25 pass) com localizadores e recalculou o IQB com iqb.py do snapshot.
