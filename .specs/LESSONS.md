# LESSONS - auto-maintained by scripts/lessons.py

> Machine-owned. Do NOT hand-edit. Changes are overwritten on the next `lessons.py` write.
> Canonical state lives in `.specs/lessons.json`. Edit lessons only via the script.
> promote_threshold=2 distinct features · window_days=45 · quarantine_threshold=2

## Confirmed (load these at Plan/Checks)

Corroborated across multiple features. Safe to apply as guidance.

_none_

## Candidates (under observation - do NOT load as guidance yet)

Seen once or not yet corroborated. Tracked, not trusted.

### L-001 - Assert the page-size rejection boundary directly so a relaxed tolerance fails the proof.
- signal: `surviving_mutant` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: docx_pdf_visual_parity
- evidence: C9 (document-rendering)
- last seen: 2026-10-28T21:47:18Z

### L-002 - Compare layout metrics and section placement on every page of multi-page deliverables.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: docx_pdf_visual_parity
- evidence: C3 (document-rendering)
- last seen: 2026-10-28T21:47:18Z

### L-003 - Assert rendered document state and content occurrence counts when parity requires no duplication.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: docx_pdf_visual_parity
- evidence: C6 (document-rendering)
- last seen: 2026-10-28T21:47:18Z

### L-004 - Validate the visible recipe in partial documents; require an explicit gap instead of bypassing structure.
- signal: `ac_gap` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: entregaveis_oficiais
- evidence: F1 / AC17 / AC33 (document-rendering)
- last seen: 2026-11-17T19:25:02Z

### L-005 - Test method labels and meanings independently from block ordering, and keep adapted applications valid.
- signal: `surviving_mutant` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: entregaveis_oficiais
- evidence: M2 / C5 (document-rendering)
- last seen: 2026-11-17T19:25:02Z

### L-006 - Exercise both sides of each slide limit separately so a different limit cannot mask the regression.
- signal: `surviving_mutant` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: entregaveis_oficiais
- evidence: M1 / C8 (document-rendering)
- last seen: 2026-11-17T19:25:02Z

### L-007 - Review example headings against their actual findings; generic closure titles do not prove analytical tone.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `document-rendering` · harmful: 0
- features: entregaveis_oficiais
- evidence: F4 / AC38 (document-rendering)
- last seen: 2026-11-17T19:25:02Z

### L-008 - Teste sequências de tabela seguida de texto para conservar contexto e identificação de continuação.
- signal: `ac_gap` · recurrence: 1 feature(s) · scope: `design-system/relatorios` · harmful: 0
- features: referencias_fases_estilo_5c
- evidence: verification.md finding 1 / C4 (design-system/relatorios)
- last seen: 2026-11-27T14:17:06Z

### L-009 - Confira cabeçalhos repetíveis e texto íntegro também no DOCX extenso, além do PDF.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `design-system/relatorios` · harmful: 0
- features: referencias_fases_estilo_5c
- evidence: verification.md finding 2 / C5 (design-system/relatorios)
- last seen: 2026-11-27T14:17:06Z

### L-010 - Exercite cada formato prometido de um relatório depreciado com conteúdo que atravesse páginas.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `design-system/relatorios` · harmful: 0
- features: referencias_fases_estilo_5c
- evidence: verification.md finding 3 / C6 (design-system/relatorios)
- last seen: 2026-11-27T14:17:06Z

### L-011 - Verifique agrupamento, ordem e conteúdo com aplicações adaptadas, pocket e múltiplas sessões reais.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `design-system/relatorios` · harmful: 0
- features: referencias_fases_estilo_5c
- evidence: verification.md finding 4 / C5 (design-system/relatorios)
- last seen: 2026-11-27T14:17:06Z

### L-012 - Preserve o desenho das faixas dos cards ao transpor os few-shots de PDF para HTML.
- signal: `spec_deviation` · recurrence: 1 feature(s) · scope: `design-system/relatorios` · harmful: 0
- features: referencias_fases_estilo_5c
- evidence: screens.md round 1 / C13 C15 (design-system/relatorios)
- last seen: 2026-11-27T14:17:06Z

### L-013 - Valide o tipo dos campos de um registro JSON antes de aplicar regras de pertencimento a conjuntos, preservando o tratamento de cache inválido.
- signal: `ac_gap` · recurrence: 1 feature(s) · scope: `skill-updates` · harmful: 0
- features: documentacao_atualizacoes
- evidence: verification.md F1 / C19 (skill-updates)
- last seen: 2026-11-30T21:24:02Z

### L-014 - Teste a mesma identidade explícita com mudanças na identidade inferida do host para provar precedência e impedir consultas duplicadas.
- signal: `spec_precision_gap` · recurrence: 1 feature(s) · scope: `skill-updates` · harmful: 0
- features: documentacao_atualizacoes
- evidence: verification.md F2 / C20 (skill-updates)
- last seen: 2026-11-30T21:24:02Z

### L-015 - Teste a retomada do Codex em um novo processo com TMPDIR diferente e preserve a identidade e o caminho real da skill.
- signal: `ac_gap` · recurrence: 1 feature(s) · scope: `atualizacoes` · harmful: 0
- features: primeiro_uso_codex
- evidence: C4 (atualizacoes)
- last seen: 2026-12-01T20:55:22Z

### L-016 - Valide o formato antes de reconhecer um marcador do cache legado. Reserve a exceção de arquivo vazio à disputa pelo marcador corrente.
- signal: `ac_gap` · recurrence: 1 feature(s) · scope: `atualizacoes` · harmful: 0
- features: primeiro_uso_codex
- evidence: C5 (atualizacoes)
- last seen: 2026-12-01T20:55:22Z

### L-017 - Teste a recusa de um diretório temporário de sessão que pertence ao próprio usuário e tem permissão de leitura para outras contas.
- signal: `surviving_mutant` · recurrence: 1 feature(s) · scope: `atualizacoes` · harmful: 0
- features: primeiro_uso_codex
- evidence: C6 (atualizacoes)
- last seen: 2026-12-01T20:55:22Z

## Quarantined (failed when applied - ignore)

A confirmed lesson that recurred alongside failure. Kept for the maintainer to review.

_none_
