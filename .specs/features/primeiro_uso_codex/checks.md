# Verificação de versão no primeiro uso no Codex

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_sources.py --check`; `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/check_channels.py`; `python3 _TOOLS/build_dist.py --check`
Plan: `.specs/features/primeiro_uso_codex/plan.md`

## Checks

### S1 - Consulta com o sandbox padrão

**C1** - A primeira consulta do Codex grava o marcador em área temporária quando a escrita no cache está bloqueada (AC 1).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_reserves_outside_read_only_cache`

**C2** - Cache válido de 23 horas confirma a versão sem rede, e cache com 24 horas leva à fonte remota (AC 2).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_catalog_cache_age_boundary`

**C3** - Rede bloqueada com cache ausente ou vencido grava `unavailable` e retorna 0 com um aviso (AC 3).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_offline_without_fresh_catalog`

**C4** - O Codex reserva uma consulta por conversa e instalação em processos concorrentes, inclusive após retomada (AC 4).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_concurrent_processes_and_resume`
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_existing_states_and_isolation`

**C5** - Marcador legado válido é reconhecido apenas por leitura e impede nova consulta (AC 5).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_recognizes_legacy_marker_read_only`

**C6** - Área temporária inacessível, redirecionada ou de outro proprietário retorna 0 com aviso e sem escrita na instalação ou no destino indevido (AC 6).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_rejects_unusable_session_directory`

### S2 - Compatibilidade e distribuição

**C7** - Identidade explícita alheia ao Codex preserva o marcador no cache mesmo com `CODEX_THREAD_ID` (AC 7).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_explicit_session_independent_of_codex_fallback`

**C8** - A consulta manual ignora marcadores e `--refresh` ignora o cache do catálogo (AC 8).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_manual_bypasses_marker_and_refresh_is_forwarded`
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_manual_refresh_bypasses_fresh_cache`

**C9** - Os 14 guias orientam aviso de versão sem confirmação, continuação da tarefa e deduplicação na conversa (AC 9).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::PackageIntegrationTests::test_all_fourteen_packages_codex_first_use`

**C10** - Os 14 pacotes executam a consulta e suprimem repetição com a correção e o guia distribuídos (AC 10).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::PackageIntegrationTests::test_all_fourteen_packages_codex_first_use`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Identidade do host (3) | Codex pelo ambiente C1 · Codex explícito C4 · outro host explícito C7 | - |
| Idade e disponibilidade do catálogo (4) | cache 23 h C2 · cache 24 h C2 · ausente sem rede C3 · vencido sem rede C3 | - |
| Registro (4) | novo C1 · started C4 · checked C4 · unavailable C3 C4 | - |
| Deduplicação (5) | repetição C4 · concorrência C4 · retomada C4 · outra conversa C4 · outra instalação C4 | - |
| Diretório inseguro (3) | inacessível C6 · link simbólico C6 · outro proprietário C6 | - |
| Armazenamento (3) | marcador temporário C1 · marcador legado C5 · catálogo compartilhado C2 C8 | - |
| Superfície (2) | sessão C1 C4 · manual C8 | - |
| Pacotes (14) | avaliacao-briefing-iqb C9 C10 · briefing-inovacao C9 C10 · esteira-eric C9 C10 · experimentacao-inovacao C9 C10 · gerador-cdt C9 C10 · potencial-inovacao C9 C10 · relatorio-3e C9 C10 · relatorio-4d C9 C10 · relatorio-5c C9 C10 · relatorio-final-inovacao C9 C10 · scorecard-inovacao C9 C10 · workshop-3e C9 C10 · workshop-4d C9 C10 · workshop-5c C9 C10 | - |

## Swept

- validation: C2, C5, C6.
- failure modes: C3, C4, C6.
- idempotency: C4, C5, C8.
- authorization: C1, C6; configuração de acesso é responsabilidade do host.
- concurrency: C4; processos partilham a reserva exclusiva.
- data lifecycle: C2, C5; catálogo de 24 horas e marcadores legados lidos sem migração.
- dependency failure: C2, C3.
- state transitions: C1, C3, C4.
- observability: C3, C6, C9.

## Handoff

- **Settled mid-build:** none.
- **Dispatched:** Verifier independente em `c549c75`, retornou com três achados em `verification.md`.
- **Boundary:** C1–C10 implementados e achados fechados em `663756b`. Suíte de sessão com 28 testes e 55 subtestes aprovados.
- **Abandoned:** none.
- **Walked:** no sandbox ativo, duas skills copiadas para a área temporária usaram o `CODEX_THREAD_ID` nativo. O catálogo local registrou `checked` e o catálogo ausente registrou `unavailable`. Cada chamada repetida em outro processo com `TMPDIR` diferente saiu em silêncio.
