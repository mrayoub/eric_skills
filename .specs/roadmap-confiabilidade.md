# Planos da rodada de confiabilidade

Base avaliada: `937f324`. Planos elaborados em 01/12/2026 com a skill `tlc-spec-lean`.
Autorização atual: criar os planos dos itens 1 a 5. Eles ainda não autorizam execução,
alteração de skills ou chamadas de modelo. A publicação destes documentos segue AD-007.

Esta numeração corresponde às cinco recomendações da conversa posterior à entrega da
verificação de versão. Não corresponde à numeração P0/P1/P2 do relatório de auditoria
original: deduplicação do design system, por exemplo, não integra esta rodada.

| Item | Plano | Estado | Resultado esperado |
| --- | --- | --- | --- |
| 1 | [Primeiro uso nos aplicativos reais](features/piloto_primeiro_uso/plan.md) | Coletado: Claude 7/7 pass; Codex 2 pass, 4 fail, 1 blocked | Evidência de consulta por skill/conversa no Codex e Claude Code. |
| 2 | [Apuração dos votos D4/C5](features/apuracao_votos/plan.md) | Concluído e verificado (gate 0 erros) | Créditos reconciliados e tabela vinculada ao registro, com lacunas explícitas. |
| 3 | [Piloto comportamental](features/piloto_evals_comportamentais/plan.md) | Coletado: 4 casos concluídos (25/25 pass), 4D com erro técnico | Seis casos existentes no Codex, com erros técnicos separados dos comportamentais. |
| 4 | [Consistência entre plano e cards](features/consistencia_cards/plan.md) | Concluído e verificado (gate 0 erros) | Conferência explícita de IDs/versões, preservando conjuntos parciais e cards isolados. |
| 5 | [Orientações operacionais](features/orientacoes_operacionais/plan.md) | Concluído e verificado (gate 0 erros) | Destinos atuais nos blueprints Mural e mapa título→section_key do scorecard. |
| 6 | Exemplos metodológicos completos 4D/3E | **Pausado pelo usuário** | Retomar somente mediante instrução explícita; sem plano ou execução nesta rodada. |

Os pilotos 1 e 3 devem usar o snapshot congelado para medir a distribuição anterior
às correções. Não precisam rodar um após o outro, mas respondem a perguntas diferentes:
frequência da consulta e qualidade do conteúdo produzido. O item 1 prevê sete cenários
por host, no máximo oito solicitações de tarefa por host; isso não é um teto de chamadas
internas. O item 3 propõe seis execuções sequenciais de caso no Codex, sem retries; modelo
e disponibilidade de franquia são registrados antes da execução, com zero de despesa
adicional proposto. Nenhuma chamada ocorreu na
criação dos planos.

Uma ordem prática após aprovação é preparar os pilotos 1/3 no snapshot, executar o item
5, e implementar 2 e 4 em sequência. Os itens 2 e 4 não dependem um do outro, mas alteram
o mesmo design system e sua distribuição; serializar reduz conflitos e facilita o exame
dos contratos. Os pilotos podem gerar achados que exijam planos de correção separados.

As portas novas dos itens 2 e 4 são propostas visíveis em `Landing`, sujeitas à aprovação.
Elas devem ser registradas como decisões compartilhadas quando aprovadas, não antes.
Fixtures técnicas mínimas dos itens 2/4 não substituem nem retomam os exemplos pausados.

Próxima etapa: revisão humana dos planos; após aprovação, congelar checks, implementar
e submeter cada feature à verificação independente, commits, push e merge com os CIs padrão.

## Situação em 01/12/2026

Itens 2, 4 e 5 implementados, com verificação independente e achados fechados em
`5b91c49`. Item 1 coletado nos dois hosts: Claude Code conforme AD-006 nos sete cenários;
no Codex com sandbox padrão a consulta falha com `PermissionError` antes do catálogo, achado
que pede plano de correção próprio. Item 3 coletado: quatro casos concluídos com 25/25
expectativas atendidas; os casos 4D precisam de nova rodada com timeout maior, aprovado antes.
Item 6 permanece pausado.

A [correção de primeiro uso no Codex](features/primeiro_uso_codex/plan.md) foi
implementada e verificada em separado. Os resultados do piloto acima registram o
comportamento do snapshot avaliado.
