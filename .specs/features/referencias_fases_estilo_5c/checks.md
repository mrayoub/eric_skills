# Referências de fases e estilo checks

Mutations: 3
Build: `python3 _TOOLS/sync_shared.py --check`; `python3 _TOOLS/build_catalog.py --check`; `python3 _TOOLS/build_dist.py --check`
Plan: `.specs/features/referencias_fases_estilo_5c/plan.md`

16 checks em seis slices; dois contratos persistentes; nenhuma questão aberta.

## Checks

**C1** - Contextos dos três métodos preservam fases, sessões e sínteses transversais (AC 1, 2, 3, 4, 5, 8, 34)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_context_resolution`

**C2** - Vínculos inexistentes, repetidos ou contraditórios falham antes dos derivados (AC 7)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_invalid_references`

**C3** - JSON histórico desconhecido é renderizável com etapa não informada (AC 9)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_legacy_fallback`

**C4** - Slides e continuações conservam contexto nos três formatos (AC 6, 23, 24, 34)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_presentation_exports`

**C5** - Relatórios oficiais agrupam três subpartes por fase e repetem contexto em continuação (AC 11, 12, 13, 14, 25, 34)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_report_groups`

**C6** - Relatórios depreciados preservam fases e editabilidade (AC 15, 25, 34)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_legacy_report`

**C7** - Exemplos têm contexto resolvível e componentes sustentados sem perder sínteses (AC 10, 20, 21, 35)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_samples_components`

**C8** - Slot de contexto editável é usado na saída e preservado na importação (AC 26)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_layout_context`

**C9** - Tipos alheios e JSONs históricos conservam comportamento e receitas (AC 30)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_compatibility`

**C10** - Cópias, versões e pacotes correspondem às fontes (AC 29)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_distribution`

**C11** - Samples de Downloads preservam a pasta anterior e incluem os doze entregáveis (AC 28, 36)
Proof: `python3 -m pytest -q _DESIGN_SYSTEM/tests/test_workshop_context.py -k test_downloads`

**C12** - Controles reais do Studio editam, exportam e reimportam contexto; galeria abre os doze entregáveis (AC 26, 27).
Proof: `node .specs/features/referencias_fases_estilo_5c/walk.cjs`

**C13** - Composição visual corresponde a `captures/fewshot-dores.png`, com diferenças de AD-005 (AC 16, 22, 32).
Proof: browser - reach the matching document state and save `captures/fewshot-dores.running.png`

**C14** - Composição visual corresponde a `captures/fewshot-triangulacao.png`, com diferenças de AD-005 (AC 17, 22, 32).
Proof: browser - reach the matching document state and save `captures/fewshot-triangulacao.running.png`

**C15** - Composição visual corresponde a `captures/fewshot-propostas.png`, com diferenças de AD-005 (AC 18, 22, 32).
Proof: browser - reach the matching document state and save `captures/fewshot-propostas.running.png`

**C16** - Composição visual corresponde a `captures/fewshot-relatorio.png`, com diferenças de AD-005 (AC 19, 22, 32).
Proof: browser - reach the matching document state and save `captures/fewshot-relatorio.running.png`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Métodos (3) | 4D C1 C4 C5 C7 · 3E C1 C4 C5 C7 · 5C C1 C4 C5 C7 | - |
| Entregáveis (12) | four_d_report C6 · four_d_presentation C4 · four_d_official_report C5 · four_d_official_presentation C4 · three_e_report C6 · three_e_presentation C4 · three_e_official_report C5 · three_e_official_presentation C4 · five_c_report C6 · five_c_presentation C4 · five_c_official_report C5 · five_c_official_presentation C4 | - |
| Contextos (5) | fase única C1 · múltiplas C1 · sessão C1 · editorial C1 · desconhecido C3 | - |
| Vínculos inválidos (4) | inexistente C2 · repetido C2 · contraditório C2 · sem inventário C2 | - |
| Variantes (3) | standard C1 C7 · adapted C1 C5 · pocket C1 C5 | - |
| Formatos (5) | JSON C2 C7 · PDF C4 C5 C6 · HTML C4 C5 C6 · PPTX C4 · DOCX C5 C6 | - |
| Componentes (4) | cards de evidência C7 C13 · tabela comparativa C7 C14 · cards de proposta C7 C15 · fase e subpartes C5 C16 | - |
| Leitores (8) | skill C7 · validador C2 · planejadores C1 C5 · renderers C4 C5 · Studio C8 C12 · galeria C12 · amostras C7 C11 · pacotes C10 | - |
| Doors (2) | stage_refs C1 C2 · contexto_workshop C8 C12 | - |
| Dados (10) | ENTREGAVEL C4 C5 · SESSAO C1 · ETAPA_APLICADA C1 · SECAO C1 · PAGINA_OU_SLIDE C4 C5 · SUBPARTE_OFICIAL C5 · BLOCO C7 · FONTE C4 C5 · ARQUIVO_DERIVADO C4 C5 · PACOTE C10 | - |

## Swept

- validation: C2
- failure modes: C4 C5; existing - erro explícito de overflow
- idempotency: C10; existing - manifesto e JSON canônico identificados por versão
- authorization: existing - AD-001 e geração local; aprovação do plano registrada
- concurrency: n/a - geração síncrona de arquivos locais, sem novo serviço
- data lifecycle: C3 C9 C11; entradas e pastas anteriores preservadas
- dependency failure: existing - dependências ausentes registradas pelo renderer e verificadas nos testes de manutenção
- state transitions: C1 C2 C5 para completo, parcial e inconclusivo; sem transição remota
- observability: C2 C10; existing - manifesto de derivados e erros de validação

## Handoff

- **Settled mid-build:** user: "plano aprovado pode rodar"; ampliação expressa: "lembre que provavelmente esses pontos tbm precisam ser corrigidos nas skill 4d e 3e".
- **Dispatched:** verifier_fases (independent Verifier), HEAD c31f898, dispatched 2026-11-23, returned 2026-11-24 com quatro achados e dois exemplos próprios executados; screens_fases (independent screens), HEAD c31f898, round 1, dispatched 2026-11-23, returned com diferença nas pontas das faixas de cards. screens_fases, Round 2, HEAD d570a93, dispatched 2026-11-27, returned: quatro imagens matches, sem regressões.
- **Boundary:** rodada de correções implementada em 24/11: pontas arredondadas em HTML; contexto após quebra manual; IDs não vazios; continuação em sequências mistas de tabela/texto; grupos e cabeçalhos repetíveis também nos relatórios depreciados extensos. Testes C4/C5/C6 passaram (12 casos), incluindo versões adaptadas/pocket e múltiplas sessões. As três mutações escolhidas pelo Verifier foram executadas pelo principal: 3 killed, 0 survived, 0 blocked; nova execução será feita em HEAD após o commit. Ambiente /private/tmp/eric-context-final-venv. Pacotes preservam as versões ainda locais 5C 1.4.5, 4D/3E 1.2.4. Os samples revisados serão entregues em nova pasta com data 24/11; as pastas anteriores permanecem. README esclarece instalação completa após o relato do teste no Claude. Fechados em d570a93: 377 testes e 2421 subtestes, smoke test isolado dos quatro editáveis do pacote final, 99 arquivos revisados em Downloads/Samples-ERIC-fases-2026-11-24. Os 37 arquivos da pasta original, indisponíveis após reinício, foram recuperados byte a byte com seus hashes originais. Encerrado: quatro imagens matches em Round 2, 19 provas/builds verdes, três mutações mortas e validate_verification com zero erros e avisos. Registros finais são apenas .specs; provas serão repetidas no HEAD documental final.
- **Abandoned:** nenhum.
- **Walked:** Layout Studio via _LAYOUT_STUDIO/index.html: importar cada um dos seis layouts, editar X de contexto_workshop para 23, exportar pelo botão, reimportar e conferir no preview. Galeria via _GALERIA/index.html: selecionar cada um dos doze entregáveis, abrir sua saída e os vínculos dos editáveis; evidência em evidence/walk.json. Capturas dos três slides são HTML; a captura do relatório exibe a primeira página do PDF atual em navegador, rasterizada a 1.35, mesma escala da fonte PDF (o HTML de relatório tem leitura contínua).
