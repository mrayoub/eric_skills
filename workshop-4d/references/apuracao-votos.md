# Conferência dos créditos D4 e C5

Quando houver registros suficientes, apure os créditos antes de publicar totais ou
ranking. A conferência mecânica cobre o recibo estruturado e a tabela vinculada;
não verifica automaticamente números em prosa nem transforma preferência em impacto.

Na raiz da skill, execute:

```bash
python3 assets/design-system/scripts/apurar_votos.py votacao.json
```

O recibo contém a regra efetivamente aplicada, elegíveis com IDs estáveis e cotas,
alternativas, alocações e créditos não utilizados com motivo. Preserve fonte/localizador.
Este exemplo mínimo é fictício; substitua pelos registros disponíveis, sem inventar votos:

```json
{"schema_version":1,"voting_id":"V1","official_stage_id":"d4","unit":"person","allow_fractional":false,"eligible":[{"id":"P1","quota":10}],"options":[{"id":"A","label":"Alternativa A"}],"allocations":[{"unit_id":"P1","option_id":"A","credits":8}],"unused":[{"unit_id":"P1","credits":2,"reason":"não utilizados, conforme ata"}],"citation_ids":["F01"]}
```

Use `official_stage_id: "c5"` para C5. A unidade pode ser `organization` quando a
regra for por organização. A cota não é necessariamente dez e o grupo não precisa
consumir todos os créditos; saldo só conta como explicado quando registrado com motivo.
Alocações repetidas do mesmo par elegível/alternativa são somadas. Frações só são aceitas
com `allow_fractional: true`; zero é permitido. Empates recebem a mesma posição e não
autorizam uma decisão automática.

Exit 0 significa `consistent`; exit 1 significa `incomplete` ou `invalid`, conforme o
JSON de saída; exit 2 indica uso, leitura ou JSON malformado. O relatório de apuração
inclui disponíveis, alocados, não utilizados e saldo sem explicação. Cinco créditos
ausentes não são cinco abstenções: preserve a lacuna e peça esclarecimento somente
quando necessário para a decisão.

No JSON canônico, guarde os recibos em `metadata.voting_records`. Os `citation_ids`
devem existir em `citations`. Se houver inventário aplicado, `session_id` e `stage_id`
do recibo podem vincular a votação a uma sessão e etapa reais, mantendo o ID oficial
D4/C5 separado dos nomes locais. Não crie uma nova seção obrigatória por causa da apuração.

Uma tabela conferível usa este `data`, com uma linha por alternativa e IDs paralelos
às linhas. O bloco precisa de `type: "table"` e do `export.variant_key` habitual:

```json
{"section_key":"d4_execution","voting_id":"V1","voting_option_ids":["A"],"columns":["Alternativa","Créditos"],"rows":[["Alternativa A",8]]}
```

Adapte `section_key` à seção existente do entregável e estágio aplicado. Não acrescente
`headers`, colunas extras ou linhas de total nesse bloco; resumos e comentários ficam
em blocos separados. O render recusa tabela vinculada divergente mesmo em entrega parcial.

Recibo incompleto sem contradição admite entrega `metadata.completeness: "partial"`
com lacuna explícita em `metadata.voting_gaps`, por exemplo
`["V1: falta explicar 5 créditos"]`. Mostre a mesma limitação no texto ao leitor.
Documento completo não pode conter recibo incompleto. Contradições devem ser corrigidas
com fonte, não contornadas pela marca partial. Sem detalhamento suficiente, preserve
o registro disponível e declare a apuração não verificável; não preencha cotas ou votos
por suposição. Documentos antigos sem recibo continuam legíveis, sem certificação mecânica.
