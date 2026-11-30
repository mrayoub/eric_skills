# Verificação de versão no primeiro uso

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_sources.py --check`; `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/check_channels.py --sem-npx`; `python3 _TOOLS/build_dist.py --check`
Plan: `.specs/features/documentacao_atualizacoes/plan.md`

20 checks em uma slice; duas doors aditivas; nenhuma questão aberta.

## Checks

### S1 - Primeiro uso e pacotes independentes

**C1** - O título usa eric_skills na fonte e nas 13 cópias; treze e a exceção esteira-eric permanecem (AC 1).
Proof: walk - conferir fonte, as 13 cópias sincronizadas e a ausência de assets/design-system na esteira-eric.

**C2** - As 14 skills exigem consulta antes da primeira tarefa e orientam reutilizar o resultado, com guia que explica identidades, falha, cache e consulta manual (AC 2, 11).
Proof: walk - ler a abertura das 14 skills e o guia em um pacote isolado, incluindo comandos Codex e Claude Code e limitação dos hosts sem identidade ou execução.

**C3** - O primeiro uso consulta só a skill que contém o script, registra checked com schema_version 1 e não altera sua instalação (AC 3).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_first_use_only_current_skill`

**C4** - Repetir a combinação retorna 0 e saída vazia sem voltar ao catálogo (AC 4).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_repeat_does_not_read_catalog`

**C5** - Outra skill na mesma conversa recebe sua própria tentativa (AC 5).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_other_skill_same_session`

**C6** - Outra conversa na mesma instalação recebe uma nova tentativa (AC 5, 6).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_other_session_same_skill`

**C7** - CODEX_THREAD_ID fornece identidade quando não houver argumento; identidade explícita prevalece e não depende de ID de ferramenta (Surface).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_codex_identity_and_explicit_override`

**C8** - Identidade ausente, vazia ou placeholder não cria marcador nem consulta o catálogo; há aviso de limitação (AC 9).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_missing_or_placeholder_session`

**C9** - Catálogo indisponível registra unavailable, retorna 0 e não se converte em checked nem repete o aviso (AC 7).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_unavailable_is_recorded_once`

**C10** - Um registro started não é convertido em confirmação e impede repetição automática (AC 8).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_started_is_not_confirmed`

**C11** - Chamadas concorrentes em processos distintos iniciam exatamente uma consulta para a combinação (AC 6).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_concurrent_processes_one_attempt`

**C12** - Uma versão nova com strict retorna 1 e registra checked; a repetição retorna 0 silenciosamente (Surface, AC 4).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_strict_outdated_is_checked`

**C13** - A consulta manual ignora o marcador e conserva refresh; session-id sem modo de sessão é rejeitado com 2 (AC 10, Surface).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_manual_bypasses_marker_and_refresh_is_forwarded`
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_session_argument_requires_once_mode`

**C14** - Falha de gravação do registro ou registro inválido produz limitação explícita sem confirmação ou nova consulta automática (AC 7, 8, 9).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_marker_io_failure`
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_corrupt_marker_is_not_confirmed`

**C15** - Catálogo malformado e entrada de versão inválida registram unavailable; nenhuma saída declara atualizada (AC 7).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_malformed_catalog_is_unavailable`

**C16** - Todos os 14 ZIPs contêm guia idêntico à fonte e script executável isoladamente, com primeira consulta e repetição verificadas usando catálogo local (AC 12).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::PackageIntegrationTests::test_all_fourteen_packages_first_use`

**C17** - O comando manual conserva comparação de versão, alteração local e proteção do token; hashes seguem iguais aos do catálogo (AC 13).
Proof: `python3 -m pytest _TESTS/test_distribution.py::CheckUpdatesTests::test_reports_updated_outdated_and_local_changes`
Proof: `python3 -m pytest _TESTS/test_distribution.py::CheckUpdatesTests::test_token_stays_on_trusted_https_hosts`
Proof: `python3 -m pytest _TESTS/test_distribution.py::CheckUpdatesTests::test_hash_matches_catalog_tool`

**C18** - Frontmatter continua compatível; pacotes reproduzíveis correspondem às fontes; descriptions, schemas, entregáveis e originais não mudam (AC 12, 13).
Proof: `python3 -m pytest _TESTS/test_distribution.py::PackageTests::test_every_skill_passes_frontmatter_check`
Proof: `python3 -m pytest _TESTS/test_distribution.py::PackageTests::test_checked_in_packages_are_current`
Proof: `python3 -m pytest _TESTS/test_distribution.py::PackageTests::test_package_matches_distributable_files_and_is_reproducible`
Proof: walk - conferir o diff contra b47627e para descriptions, schemas, fontes metodológicas e renderizadores, e conferir os dois modos nos pacotes isolados.

**C19** - Registro com raiz ou estado de tipo inválido, incluindo lista e objeto, informa limitação sem exceção, nova consulta ou regravação do registro (AC 8, 9; achado do Verifier em C14).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_invalid_record_shapes_do_not_crash`

**C20** - A mesma identidade explícita continua sendo uma única tentativa mesmo quando CODEX_THREAD_ID muda entre duas chamadas (Surface; achado do Verifier em C7).
Proof: `python3 -m pytest _TESTS/test_session_updates.py::FirstUseTests::test_explicit_session_independent_of_codex_fallback`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Skills distribuídas (14) | avaliacao-briefing-iqb C16 · briefing-inovacao C16 · esteira-eric C16 · experimentacao-inovacao C16 · gerador-cdt C16 · potencial-inovacao C16 · relatorio-3e C16 · relatorio-4d C16 · relatorio-5c C16 · relatorio-final-inovacao C16 · scorecard-inovacao C16 · workshop-3e C16 · workshop-4d C16 · workshop-5c C16 | - |
| Identidade por conversa e instalação (4) | primeira C3 · repetida C4 · outra skill C5 · outra sessão C6 | - |
| Origem de identidade (3) | CODEX_THREAD_ID C7 · argumento explícito C7 · ausente ou placeholder C8 | - |
| Estados de tentativa (3) | started C10 · checked C3 · unavailable C9 | - |
| Códigos da CLI (3) | 0 C4 · 1 C12 · 2 C13 | - |
| Modos (3) | consulta por sessão C3 · consulta manual C13 · refresh manual C13 | - |
| Falhas (5) | catálogo ausente C9 · catálogo malformado C15 · registro indisponível C14 · registro corrompido C14 · processo interrompido C10 | - |
| Doors (2) | CLI aditiva C3 C7 C13 · reserva e registro de tentativa C3 C4 C11 C14 | - |
| Documentação e distribuição (3) | título e 13 cópias C1 · regra e guia C2 · 14 ZIPs C16 C18 | - |
| Tipos inválidos do registro (5) | raiz lista C19 · estado lista C19 · estado objeto C19 · versão bool C19 · versão string C19 | - |
| Identidade explícita e fallback (2) | CODEX_THREAD_ID inicial C20 · CODEX_THREAD_ID diferente C20 | - |

## Swept

- validation: C8, C13, C14, C15
- failure modes: C9, C10, C14, C15
- idempotency: C4, C5, C6
- authorization: existing - consulta não instala; token só em HTTPS e hosts permitidos, coberto por C17; nenhum hook global novo.
- concurrency: C11
- data lifecycle: C3, C10, C14; registro em cache separado do catálogo, sem expiração automática que reabra uma conversa antiga.
- dependency failure: C8, C9, C14
- state transitions: C3, C9, C10, C12
- observability: C3, C4, C8, C9, C12, C14

## Handoff

- **Settled mid-build:** user: "plano aprovado pode executar"; aprovação registrada no plan.md em 30/11/2026.
- **Dispatched:** Verifier independente /root/verify_first_use_updates, sem histórico herdado, em 1cff5e4; returned. Três mutações mortas e dois achados registrados em verification.md. Não há capturas ou agente de telas.
- **Boundary:** C1-C20 closed at `eba0201`; 52 testes e 102 subtestes passaram após os ajustes F1/F2. Provas no HEAD: 32 pass, 0 fail e 3 mutações mortas; relatórios encerrados pelo commit de correção.
- **Abandoned:** none.
- **Walked:** C1: fonte e 13 cópias idênticas com eric_skills, treze preservado e esteira-eric sem design system. C2: lidas as 14 aberturas e o guia; instrução obrigatória inicial, identidade Claude explicitamente expandida, limite de execução por host e falha não bloqueante. C18: comparadas descriptions com b47627e e conferido diff sem schemas, renderizadores ou originais modificados; os 14 ZIPs foram extraídos em diretório temporário e cada CLI fez primeira consulta offline e repetição silenciosa.
