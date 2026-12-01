# apuracao_votos checks

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_sources.py --check`; `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/build_dist.py --check`
Plan: `.specs/features/apuracao_votos/plan.md`

## Checks

### S1 - Garantias determinísticas e integração

**C1** - WHEN um recibo declarar nove elegíveis com dez créditos e alocações 54/36 THEN a apuração SHALL retornar `consistent`, disponíveis 90 e alocados 90. (AC 1).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_ninety`

**C2** - IF um elegível alocar 11 de uma cota 10 THEN a apuração SHALL retornar `invalid`, mesmo que outro tenha saldo de 1. (AC 2).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_individual_limit`

**C3** - IF dez elegíveis de dez créditos alocarem 95 e não houver registro dos cinco restantes THEN a apuração SHALL retornar `incomplete` com saldo não explicado 5, sem criar abstenção. (AC 3).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_unexplained`

**C4** - WHEN os cinco créditos restantes tiverem saldo e motivo documentados THEN a apuração SHALL reconciliar 95 alocados e 5 não utilizados contra 100 disponíveis. (AC 4).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_unused`

**C5** - The apuração SHALL respeitar cotas e unidade declaradas, sem impor dez créditos ou voto por pessoa a uma adaptação por organização. (AC 5).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_organizations`

**C6** - IF IDs de elegíveis ou alternativas forem duplicados, ou uma alocação apontar ID desconhecido THEN a apuração SHALL retornar `invalid` com o caminho do conflito. (AC 6).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_ids`

**C7** - The apuração SHALL somar alocações repetidas do mesmo par unidade/alternativa, preservando o limite individual; duas alocações 3 e 4 contam 7, não duas pessoas. (AC 7).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_repeated_allocations`

**C8** - IF créditos forem negativos, booleanos, não finitos ou fracionários sem permissão THEN a apuração SHALL rejeitá-los; zero é permitido. (AC 8).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_bad_numbers`

**C9** - WHEN frações forem explicitamente permitidas THEN a apuração SHALL reconciliar 0,1 + 0,2 com 0,3 em aritmética decimal, sem arredondar antes da conferência. (AC 9).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_decimal`

**C10** - WHEN duas alternativas tiverem 20 créditos THEN a apuração SHALL mostrar empate e posição igual, sem escolher vencedora; IDs estabilizam apenas a apresentação. (AC 10).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_ties`

**C11** - IF uma tabela vinculada mostrar 999 contra 20 apurados THEN o render SHALL rejeitá-la, inclusive com `completeness: partial`. (AC 11).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_bound_table`

**C12** - IF um recibo estiver incompleto sem contradição THEN o render SHALL admitir somente entrega marcada parcial, com a lacuna identificada, sem selo de apuração completa. (AC 12).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_partial`

**C13** - WHEN um documento antigo não tiver recibo THEN a validação SHALL preservar sua leitura anterior, sem afirmar que a apuração foi mecanicamente conferida. (AC 13).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_legacy`

**C14** - WHEN a votação vier de sessão adaptada THEN o vínculo SHALL preservar sessão e estágio aplicados, sem exigir um ID de sessão literal `d4` ou `c5`. (AC 14).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_adapted`

**C15** - The documentação SHALL limitar a garantia aos recibos e tabelas vinculadas; números de narrativa livre continuam sujeitos à revisão humana. (AC 15).
Proof: walk - ler as instruções distribuídas e conferir o limite explícito da garantia e o uso isolado, sem depender de skills irmãs.

**C16** - The distribuição SHALL manter a apuração funcional dentro de cada pacote que contém o design system, sem depender de uma pasta irmã instalada. (AC 16).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_packages`

**C17** - Lacuna de votação incompleta aparece em parágrafo visível, além do metadado, para sobreviver aos derivados (AC 12; obrigação explicitada no walk).
Proof: `python3 -m pytest _TESTS/test_voting.py::test_visible_gaps`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| CLI (3) | 0 C1 · 1 C2 C3 · 2 C8 | - |
| Recibo (6 entidades) | RECIBO C1 · UNIDADE_ELEGIVEL C2 · ALTERNATIVA C6 · ALOCACAO C7 · SALDO C4 · TABELA C11 | - |
| Landing (5) | recibo C1 C6 C8 · tabela C11 · resultado/ranking C10 · lacuna/sessão C12 C14 · lacuna visível C17 | - |
| Números (6) | negativo C8 · bool C8 · não-finito C8 · fração proibida C8 · zero C8 · decimal permitido C9 | - |
| Completude (3) | complete C12 · partial C11 C12 C17 · legado C13 | - |
| Regra (2) | person C1 · organization C5 | - |
| Estágio (2) | d4 C1 C14 · c5 C11 | - |
| Pacotes DS (13) | avaliacao-briefing-iqb C16 · briefing-inovacao C16 · experimentacao-inovacao C16 · gerador-cdt C16 · potencial-inovacao C16 · relatorio-3e C16 · relatorio-4d C16 · relatorio-5c C16 · relatorio-final-inovacao C16 · scorecard-inovacao C16 · workshop-3e C16 · workshop-4d C16 · workshop-5c C16 | - |

## Swept

- validation: C6, C8, C11
- failure modes: C8, C12
- idempotency: C7
- authorization: n/a - CLI local somente leitura, sem rede ou escrita de dados do projeto.
- concurrency: n/a - funções puras por invocação, sem estado compartilhado.
- data lifecycle: C13
- dependency failure: existing - erros de IO/JSON são saída 2 na CLI; cobertos por C8.
- state transitions: n/a - resultados calculados por execução, sem estado persistente.
- observability: C3, C6, C11

## Handoff

- **Settled mid-build:** user: "pode usando o /tlc-spec-lean os 5 planos".
- **Dispatched:** Verifier sub-agent independente (Claude Code) em f2e1236, 01/12/2026; relatório em verification.md.
- **Boundary:** implementado; achados do Verifier fechados em 5b91c49.
- **Abandoned:** none.
- **Walked:** C15: guia de apuração acessível nas quatro skills 4D/5C, cobertura limitada ao recibo e tabela vinculada, instrução para não reconstruir votos; C17: lacuna também deve aparecer em parágrafo. Pacotes DS testados isoladamente, sem instalação irmã.
