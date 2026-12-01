# Estado das especificações

## Decisions

| ID | Status | Decisão | Razão |
| --- | --- | --- | --- |
| AD-001 | active | Proteger `main`: exigir pull request, checks `versionamento` e `testes` atualizados, sem aprovação obrigatória de terceiro; aplicar também a administradores e bloquear force push e exclusão. | Usuário escolheu a opção 3 ("3") para impedir entrada de pacotes desatualizados. O repositório tem um único mantenedor; aprovação de terceiro impediria merges sem acrescentar a verificação solicitada. |
| AD-002 | active | Relatórios oficiais e apresentações oficiais 4D/3E/5C usam seis novos IDs; os seis IDs antigos permanecem para os depreciados. | Plano entregaveis_oficiais aprovado pelo usuário em 17/11/2026; preserva JSONs anteriores. |
| AD-003 | active | Playbooks fornecem nomes, significados e ordem padrão; adaptações e versões pocket têm escopo por sessão, sem confundir exclusão por desenho com lacuna. | Orientação expressa do usuário na revisão do plano entregaveis_oficiais; completude é relativa ao escopo aplicado. |
| AD-004 | active | Os seis oficiais usam a voz analítica da apresentação 5C da autora, preservando evidências, limites e densidades próprias de documento ou pitch. | Orientação expressa do usuário; referência compartilhada tom-oficial.md. |
| AD-006 | active | As 14 skills exigem tentativa de verificação de versão no primeiro uso por conversa e instalação. Repetições, compactação e retomada com o mesmo identificador reutilizam a tentativa; consulta indisponível não confirma versão. O modo manual e a instalação de atualizações continuam separados. | Plano documentacao_atualizacoes aprovado em 30/11/2026: "plano aprovado pode executar". O registro usa a identidade do host/conversa e o caminho real da skill; hosts sem identidade ou execução têm limitação explícita. |
| AD-007 | active | Ao concluir trabalho verificado neste repositório, efetuar commits, push, PR e merge no remoto com os CIs padrão aprovados. Preservar a proteção de main, sem bypass dos checks; acompanhar também os workflows disparados após o merge. | Instrução explícita do usuário em 30/11/2026: "no final se estiver tudo certo vc deve executar os erges, commits e push para ir para o remoto executando todos os ci's padroes". Esta autorização substitui o limite anterior de entrega somente local. |
| AD-008 | active | Nesta rodada, elaborar somente os cinco planos de confiabilidade; manter o item 6 (exemplos metodológicos completos 4D/3E) pausado até instrução explícita de retomada. Não confundir aprovação da entrega anterior com aprovação destes novos planos. | Usuário: "crie os planos para os itens de 1 a 5, o 6 deixe pausado por enquanto"; esclarecimento de que a implementação sucede a revisão dos planos, confirmado com "ok" em 01/12/2026. Índice: roadmap-confiabilidade.md. |

### Referências visuais 5C

| ID | Decisão | Razão | Status |
| --- | --- | --- | --- |
| AD-005 | Nos quatro entregáveis 5C, a identificação da etapa ou do contexto editorial deve permanecer visível separadamente do título analítico; os oficiais preservam a receita nova e seguem o estilo visual dos bons exemplos depreciados. | Correção expressa do usuário em 17/11/2026: "em nenhuma das apresentacoes [...] estao definindo sobre qual fase do workshop aquele slide se refere" e "apesar de usar o conteudo de outra forma o estilo visual [...] deveriam seguir os bom exemplos desses few shots". A identificação de fase já preservada no relatório depreciado é referência a manter. A implementação depende da revisão do plano referencias_fases_estilo_5c. | active |

### Rodada de confiabilidade aprovada

| ID | Status | Decisão | Razão |
| --- | --- | --- | --- |
| AD-009 | active | Executar os cinco planos da rodada de confiabilidade, com pilotos nos limites aprovados e verificação independente por feature; item 6 permanece pausado. Substitui somente o limite de planejamento da AD-008. | Usuário em 01/12/2026: "pode usando o /tlc-spec-lean os 5 planos". |
| AD-010 | active | Recibos opcionais de votação usam schema_version 1, voting_id e tabela vinculada; apuração compartilhada retorna consistent/incomplete/invalid sem reconstruir votos ausentes. | Landing aprovado de apuracao_votos; adoção aditiva sem backfill. |
| AD-011 | active | Conferência de experimentação resolve pares exatos artifact_id/content_version; test_card_refs opcional no plano e conjunto aberto por padrão, --closed explícito. | Landing aprovado de consistencia_cards; preserva render individual e versões históricas. |
