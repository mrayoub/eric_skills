# Referências de fases e estilo verification

**Verdict**: FAIL — avaliação inicial de c31f898; resolução abaixo
**Mutations**: 3 - specified for C2, C4, C5; execution blocked before injection
**Proofs**: `proofs.md` at c31f898
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Texto posterior a tabela recebe o contexto original sem identificação de continuação (AC 6) | Em c31f898, `pdf_reportlab.py:plan_slides` emite cada tabela em um slide próprio, mas o `if pending` final chama `emit_text(section_title, pending)` sem consultar os slides já emitidos na seção. Um heading, uma tabela e um parágrafo geram dois slides da mesma seção, sendo o segundo sem a marca de continuação. Confirmado em execução pelo exemplo próprio 1: o segundo slide contém o parágrafo posterior à tabela, mas seu título e contexto são idênticos aos do primeiro, sem identificação de continuação. | Conservar o estado de continuação da seção também ao emitir texto depois de tabelas; verificar essa sequência mista nos três formatos. | d570a93 — C4: sequências mistas nos três formatos |
| C5 não prova repetição do cabeçalho de fase nas continuações DOCX (AC 12, 25, 34) | `test_report_groups` examina texto global do DOCX somente antes de alongar a execução. O documento longo é renderizado apenas em PDF. A marca `w:tblHeader` recém-adicionada em `render_docx` pode ser removida sem contrariar nenhuma assertiva DOCX desse teste. A terceira mutação especificada sonda exatamente essa lacuna, mas não foi executada e não é declarada sobrevivente. | Verificar o cabeçalho repetível no DOCX longo e preservar texto, fontes e três subpartes; manter a mutação como prova da assertiva. | d570a93 — C5: cabeçalho repetível e integridade do DOCX longo |
| C6 alega fases e editabilidade em PDF/HTML/DOCX, mas testa somente HTML (AC 15, 25, 34) | `test_legacy_report` apenas valida o JSON, renderiza HTML e busca títulos curtos e a palavra depreciado. Não produz nem inspeciona PDF ou DOCX, e não verifica fase ou contexto em continuações. | Exercitar PDF e DOCX dos três relatórios depreciados, verificando conteúdo editável e contexto das continuações com exemplos que ultrapassem uma página. | d570a93 — C6: PDF e DOCX depreciados, 800 registros e cabeçalho repetível |
| A cobertura declarada de relatórios adaptados e pocket não é sustentada por C5 (AC 14, 34) | `test_report_groups` carrega apenas o `input.json` padrão de cada método. Não carrega fixtures adaptadas/pocket nem cria aplicação com múltiplas sessões. Presença global dos rótulos e subpartes tampouco estabelece agrupamento, ordem e integridade de cada fase. | Exercitar relatório adaptado/pocket e sessões distintas, vinculando suas três subpartes ao grupo e à ordem documentados, incluindo continuação. | d570a93 — C5: variantes adaptada/pocket e múltiplas sessões |

## Mutations injected

Nenhuma. `mutations.json` contém as três sondagens escolhidas sobre código tocado pelo diff 055b645..c31f898:

- C2: desativar rejeição de `stage_refs` contraditório com a seção canônica.
- C4: retirar contexto de fase das continuações.
- C5: retirar `w:tblHeader` do cabeçalho de grupo DOCX.

O comando `PATH=/private/tmp/eric-context-final-venv/bin:$PATH python3 /Users/mayoub/.agents/skills/tlc-spec-lean/scripts/mutate.py --spec .specs/features/referencias_fases_estilo_5c/mutations.json` foi solicitado com `sandbox_permissions=require_escalated`, pois grava journal em `.git`. A ferramenta informou `aborted by user after 503.9s`. Não retornou saída do processo nem resultados de baseline/injeção; não há evidência para declarar qualquer mutação morta ou sobrevivente. O autor foi informado para executar a prova mecânica no principal após as correções.

## Own examples

Executados em 24/11/2026 com comando:

```bash
/private/tmp/eric-context-final-venv/bin/python /private/tmp/eric-verifier-own-examples.py
```

O script copiou `_DESIGN_SYSTEM` para `/private/tmp/eric-verifier-c31f898-s12k0y9q/_DESIGN_SYSTEM` e substituiu os três scripts de produção por seus bytes de `git show c31f898:_DESIGN_SYSTEM/scripts/{render.py,pdf_reportlab.py,workshop_context.py}`. As demais dependências, contratos, layouts, tokens e fontes da cópia vêm do HEAD c31f898. Nenhum script de produção da árvore de trabalho foi usado. A preparação registra as fontes do ReportLab antes de chamar o planejador diretamente; a primeira tentativa, sem esse registro, havia falhado na inicialização do ambiente, e foi corrigida apenas no script descartável.

1. **Três fases de duas sessões, com uma fase adaptada, tabela seguida de ressalva.** Novos valores para os exemplos de síntese transversal e aplicação adaptada de AC 3, 4, 8, combinados com o limite de continuação de AC 6: `c2`, `c3` e `retorno_limites`, distribuídos entre `Ateliê presencial` e `Retorno assíncrono`. O vínculo da fase adaptada tem `official_stage_ids: []` e nome `Rever limites`. A validação aceitou a entrada parcial e o contexto foi exatamente `Síntese de Ateliê presencial: C2 Compreender e Ateliê presencial: C3 Confirmar e Retorno assíncrono: Rever limites`: **PASS** para nomes, ordem e sessões. O planejador produziu dois slides de seção, o primeiro com a tabela e o segundo com o parágrafo, ambos com o mesmo título e contexto, sem `(continuação)` no segundo: **FAIL** para AC 6. Confirma o primeiro achado acima; não é um novo achado separado.
2. **Uma única proposta documentada.** Novo valor para o exemplo de quantidade de cards de AC 18, que nomeia duas propostas: uma proposta com título `PROPOSTA_UNICA_742`, dependência e benefício esperado explícitos, dentro de uma grade com `columns: 3`. A entrada parcial foi validada e exportada para PDF, PPTX e HTML. A ocorrência do título do card foi exatamente `1` em cada formato; `C4 Cocriar` apareceu nos três. Resultado: **PASS**; não foram criados cards adicionais para preencher a linha. Os arquivos editáveis e PDF ficaram somente na pasta temporária indicada.

Saída real da execução concluída (código zero do script; a reprovação de continuação é registrada como resultado da sondagem):

```text
EXAMPLE_1_CONTEXT=PASS
EXAMPLE_1_CONTINUATION=FAIL
EXAMPLE_1_SECTIONS=[["Três etapas revelam limites de atualização", "Síntese de Ateliê presencial: C2 Compreender e Ateliê presencial: C3 Confirmar e Retorno assíncrono: Rever limites", ["table"]], ["Três etapas revelam limites de atualização", "Síntese de Ateliê presencial: C2 Compreender e Ateliê presencial: C3 Confirmar e Retorno assíncrono: Rever limites", ["paragraph"]]]
EXAMPLE_2_SINGLE_PROPOSAL=PASS {"pdf": 1, "pptx": 1, "html": 1}
ARTIFACTS=/private/tmp/eric-verifier-c31f898-s12k0y9q
```

As duas sondagens próprias estão concluídas. A execução mecânica das três mutações permanece a cargo do principal; este Verifier não iniciou novas mutações ou escaladas nesta retomada.

## Review boundary

Este relatório julga c31f898. O autor informou que iniciou correções locais enquanto a solicitação de ferramenta estava pendente; essas correções não foram examinadas por este Verifier. A avaliação visual pertence ao revisor paralelo. Os quatro arquivos preexistentes de `pptx_pdf_visual_parity` não foram alterados por este Verifier.

## Resolution

O autor encerrou os quatro achados em d570a93. A suíte completa passou em 377 testes e 2421 subtestes. A execução mecânica pelo principal matou as três mutações escolhidas pelo Verifier; `proofs.md` registra a repetição no HEAD final. O fragmento da terceira mutação recebeu contexto adicional somente para distinguir o cabeçalho oficial do novo cabeçalho depreciado. A revisão inicial e os dois exemplos próprios acima permanecem preservados como histórico.
