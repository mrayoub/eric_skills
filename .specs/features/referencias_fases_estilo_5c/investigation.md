# Investigation

Análise da skill `relatorio-5c` 1.4.4 e dos quatro samples entregues em Downloads. Nenhum renderer, contrato, pacote ou sample foi alterado nesta investigação.

## Findings

| Finding | Evidence | Implication |
| --- | --- | --- |
| F1: o contexto da fase não é uma informação visual própria nas apresentações | Nas 13 páginas da apresentação oficial de Downloads não há rótulo de fase independente. Na depreciada de 14 páginas, C5 aparece incidentalmente no título de priorização; não há identificação sistemática. | O título analítico não pode ser a única identificação do slide. A etapa precisa acompanhar também tabelas e continuações. |
| F2: o agrupamento para slides descarta o vínculo do heading com a seção | `_DESIGN_SYSTEM/scripts/pdf_reportlab.py`, `_sections`, transforma heading em texto e blocos. `plan_slides` transmite título e conteúdo, sem identidade da etapa/sessão. PDF, HTML e PPTX consomem esse planejamento. | A origem precisa sobreviver ao planejamento, à paginação e à renderização nos três formatos. Acrescentar C2 apenas ao título de uma amostra não corrige a causa. |
| F3: o relatório oficial contém os nomes dos Cs, mas fragmenta sua hierarquia | O sample oficial tem 20 headings e 20 parágrafos. C1 descrição aparece na página 1; execução e desfecho, na página 2. C3 desfecho abre a página 3. `plan_flow` cria uma célula por `section_key`, sem um grupo pai da fase. | A correção é uma hierarquia de fase com três subpartes; não se trata de recuperar texto apagado. Repetir a fase em continuações mantém o leitor situado. |
| F4: os samples oficiais não exercitam a linguagem visual dos few-shots | Os dois oficiais versionados têm apenas heading e paragraph. A apresentação depreciada versionada tem três `card_grid` e três tabelas; o relatório depreciado usa faixas de fase e pares de seções. | A receita oficial exige texto, mas não impede quadros, cards e tabelas. Os exemplos e as instruções de composição precisam demonstrá-los sem substituir as sínteses obrigatórias. |
| F5: a geração de Downloads reduziu também a demonstração visual do depreciado | A apresentação depreciada gerada tem um `card_grid` e três tabelas; o few-shot versionado tem três grades, para relatos, mapa e propostas. A adaptação para uma base fictícia comum preservou o estilo dos componentes existentes, mas omitiu duas aplicações desse estilo. | A regeneração precisa preservar os bons padrões de exibição e adaptar sua quantidade às evidências disponíveis. Não deve inventar uma terceira proposta para ocupar três cards. |
| F6: as provas anteriores não cobravam esses resultados | A feature `entregaveis_oficiais` valida receita, densidade e formatos; a revisão editorial avalia o tom. Nenhuma obrigação exige contexto de fase visível em cada slide nem comparação visual dos oficiais com os few-shots depreciados. | Os novos critérios incluem resultados semânticos e capturas comparadas por um revisor visual independente. |

## Examined sources

- Os quatro `entrada.json` e seus PDFs em `/Users/mayoub/Downloads/Samples-5C-skill-1.4.4`.
- Os quatro `input.json` e os PDFs 5C correspondentes em `_SAMPLES_ENTREGAVEIS`.
- Os quatro layouts 5C, os planners de slides e relatórios, o renderer e os validadores envolvidos.
- `relatorio-5c/references/exemplos/README.md`, o exemplo de apresentação da autora e as orientações de escrita e entregas.
- `.specs/STATE.md`, o plano anterior e suas provas de referência.

O histórico local não revelou outro conjunto nomeado como few-shots 5C. Foi enviada uma pergunta opcional ao usuário para confirmar se as referências pretendidas são as amostras depreciadas versionadas e o exemplo da autora. As imagens selecionadas e seus hashes estão em `evidence/sources.json`; a aprovação do plano também permite corrigir essa seleção antes de implementar.

## Baseline

![Apresentação oficial sem rótulo de fase](evidence/baseline-oficial-c2.png)

![Apresentação depreciada sem rótulo de fase](evidence/baseline-depreciada-dores.png)

![Relatório oficial com a fase dividida em cartões independentes](evidence/baseline-relatorio-oficial.png)
