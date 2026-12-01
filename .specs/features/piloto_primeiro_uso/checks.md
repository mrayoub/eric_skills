# piloto_primeiro_uso checks

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_catalog.py --check`
Plan: `.specs/features/piloto_primeiro_uso/plan.md`

## Checks

### S1 - Coleta com limites observáveis

**C1** - Matriz de 14 cenários registra pass/fail/blocked e proveniência por host (AC 1, 11).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_first_use_matrix`

**C2** - Primeira, repetida, outra skill, outra conversa, compactação, retomada e offline têm evidência nativa ou bloqueio técnico explícito (AC 2, 3, 4, 5, 6, 7, 8, 9).
Proof: walk - examinar os resultados revisados, a trilha nativa e os motivos técnicos; registrar cenários indisponíveis sem apresentá-los como comportamento aprovado.

**C3** - Integridade rejeita pass baseado só em silêncio ou sem eventos de consulta; separa helper de catálogo (AC 10).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_first_use_evidence`

**C4** - Limite de oito tarefas por host e parada em erro técnico ficam documentados (AC 12, 13).
Proof: `python3 -m pytest _TESTS/test_eval_pilots.py::test_first_use_budget`

**C5** - Snapshot e pacotes permanecem imutáveis; logs publicados sem dados pessoais e sem alterar contas/hooks (AC 14).
Proof: walk - examinar os resultados revisados, a trilha nativa e os motivos técnicos; registrar cenários indisponíveis sem apresentá-los como comportamento aprovado.

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Hosts (2) | codex C1 C2 · claude C1 C2 | - |
| Cenários por host (7) | first C2 · repeat C2 · other_skill C2 · new_conversation C2 · compact C2 · resume C2 · offline C2 | - |
| Estados (3) | pass C1 C3 · fail C1 C3 · blocked C1 C3 | - |
| Entidades (4) | PILOTO C1 · HOST C1 · CENARIO C2 · EVIDENCIA C3 | - |
| Landing (2) | classificação C1 C3 · identidade/proveniência C1 C5 | - |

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
- **Boundary:** coleta concluída em 01/12/2026; achados do Verifier fechados em 7e8e8e9; achado do Codex para plano separado.
- **Abandoned:** none.
- **Walked:** C2/C5: registro.json e evidencias/ revisados em 01/12/2026. Claude 7 pass; Codex 2 pass, 4 fail (PermissionError no sandbox padrão), compact blocked (exec sem compactação manual). Cache do usuário guardado e restaurado com o mesmo hash; contas, hooks, permissões e skills inalterados; evidências sanitizadas.
