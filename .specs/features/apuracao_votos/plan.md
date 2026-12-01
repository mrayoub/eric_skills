# Apuração verificável dos créditos D4 e C5

**Approved**: 2026-12-01 - user: "pode usando o /tlc-spec-lean os 5 planos"
**Status**: Aprovado para execução; item 6 permanece pausado.
**Planned at**: `937f324`, 2026-12-01.
**Item**: 2 da rodada de confiabilidade.

## Problem

Os roteiros pedem votação reproduzível, mas os validadores atuais não reconciliam os
créditos por votante, o saldo e o total publicado. Uma tabela C5 alterada para 999
créditos em três alternativas, contra 50 declarados, não recebeu erro na sondagem
do validador. A conferência depende de leitura manual e pode deixar passar números
incompatíveis, inclusive em um documento formalmente válido.

O facilitador deve conseguir conferir um registro de votação e publicar uma tabela
que corresponda a ele, sem tratar ausências de registro como abstenções comprovadas.

## Shape

Reutilizar o envelope e o roteamento de validação existentes. Uma única função de
apuração, alcançável por testes, atende a CLI e a validação do conteúdo renderizado.

1. Registros D4/C5 -> `_DESIGN_SYSTEM/scripts/apurar_votos.py` (new): lê o recibo
   estruturado, verifica regras declaradas e calcula créditos e empates.
2. `metadata.voting_records` (new) conserva o mesmo recibo nos JSONs canônicos;
   `_DESIGN_SYSTEM/scripts/validators` (exists) passa a conferir recibos presentes.
3. `_DESIGN_SYSTEM/scripts/render.py` (exists) valida as tabelas vinculadas antes da
   exportação, mantendo as chaves de seção do estágio aplicado.
4. `_TOOLS/sync_shared.py`, catálogo e distribuição (exists) propagam a garantia aos
   pacotes independentes; as instruções 4D/5C explicam dados ausentes e uso do recibo.

```mermaid
flowchart LR
    A["1. apurar_votos.py (new)"] --> B["2. metadata.voting_records (new) e validators (exists)"]
    B --> C["3. render.py (exists)"]
    C --> D["4. sync_shared.py, catálogo e distribuição (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Voto apurado significa soma reconciliada com a regra declarada, não estimativa pelo relato. |
| stored data | Metadados opcionais novos; nenhum backfill obrigatório dos documentos antigos. |
| readers | CLI, validador e render usam a mesma apuração; skills orientam o preenchimento com fontes. |

```mermaid
erDiagram
    RECIBO ||--|{ UNIDADE_ELEGIVEL : declara
    RECIBO ||--|{ ALTERNATIVA : oferece
    RECIBO ||--o{ ALOCACAO : registra
    RECIBO ||--o{ SALDO : explica
    RECIBO ||--o{ TABELA : sustenta
```

New: recibos opcionais e vínculo explícito de tabela por `voting_id` (door 1).

## Surface

None - nenhuma rota HTTP; a interface nova é a CLI local descrita a seguir.

CLI local, disponível a qualquer operador:
`python3 scripts/apurar_votos.py recibo.json`. Entrada: um recibo UTF-8. Saída: JSON
com `status`, totais por alternativa, créditos disponíveis/alocados e achados.
Exit codes: 0 reconciliado; 1 incompleto ou contraditório; 2 entrada malformada,
uso ou IO. Não sobrescreve a entrada. Sem arquivo, retorna 2 e instrução de uso.

A validação do JSON canônico recebe o metadado opcional e a tabela vinculada pelos
chamadores existentes do render. Contradição bloqueia a exportação com votação e
campo identificáveis; lacuna explicitada admite somente entrega parcial.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Recibo versionado | `{"schema_version":1,"voting_id":"V1","official_stage_id":"d4","unit":"person","allow_fractional":false,"eligible":[{"id":"P1","quota":10}],"options":[{"id":"A","label":"A"}],"allocations":[{"unit_id":"P1","option_id":"A","credits":8}],"unused":[{"unit_id":"P1","credits":2,"reason":"não utilizados, conforme ata"}],"citation_ids":["ATA1"]}`; `unit` aceita `person` ou `organization`, estágio aceita `d4` ou `c5`. `metadata.voting_records` é uma lista desses recibos. | Texto livre como fonte aritmética única: não identifica elegíveis, cotas nem o que falta. |
| 2. Tabela conferível | `data: {"voting_id":"V1","voting_option_ids":["A"],"columns":["Alternativa","Créditos"],"rows":[["A",8]]}`; uma linha por alternativa, duas colunas nesse bloco de apuração. Outros comentários usam blocos separados. | Inferir colunas pelo título ou conferir só um total oculto: aceita tabela visível incompatível. |
| 3. Resultado | `status: consistent, incomplete, invalid`, `available_credits`, `allocated_credits`, `unused_credits`, `options:[{id,credits,rank}]`, `findings:[{code,path,message}]`; empate recebe a mesma posição, próxima posição usa ranking de competição. | Resolver empate por ordem de entrada: cria decisão que o grupo não tomou. |
| 4. Lacuna explícita e sessão | `metadata.voting_gaps: ["V1: falta explicar 1 crédito"]` para recibo incompleto em entrega partial; recibo pode declarar `session_id` e `stage_id`, que devem corresponder ao inventário aplicado e a seu official_stage_id. | Marcar partial sem identificar a votação e a lacuna: oculta o que impede a reconciliação. |
| 5. Lacuna nos derivados | Cada lacuna usada para admitir recibo incompleto deve aparecer literalmente em `data.text` de um bloco `paragraph`. | Manter lacuna somente no metadado: omite a limitação dos formatos de leitura. |

As portas são propostas, não contratos já adotados pelo repositório. Ao aprovar, registrar
o padrão compartilhado em STATE antes de distribuir. Sem dependência externa nova.

## Criteria

### S1: Apuração com limites e rastreabilidade

**Acceptance Criteria**

1. WHEN um recibo declarar nove elegíveis com dez créditos e alocações 54/36 THEN a apuração SHALL retornar `consistent`, disponíveis 90 e alocados 90.
2. IF um elegível alocar 11 de uma cota 10 THEN a apuração SHALL retornar `invalid`, mesmo que outro tenha saldo de 1.
3. IF dez elegíveis de dez créditos alocarem 95 e não houver registro dos cinco restantes THEN a apuração SHALL retornar `incomplete` com saldo não explicado 5, sem criar abstenção.
4. WHEN os cinco créditos restantes tiverem saldo e motivo documentados THEN a apuração SHALL reconciliar 95 alocados e 5 não utilizados contra 100 disponíveis.
5. The apuração SHALL respeitar cotas e unidade declaradas, sem impor dez créditos ou voto por pessoa a uma adaptação por organização.
6. IF IDs de elegíveis ou alternativas forem duplicados, ou uma alocação apontar ID desconhecido THEN a apuração SHALL retornar `invalid` com o caminho do conflito.
7. The apuração SHALL somar alocações repetidas do mesmo par unidade/alternativa, preservando o limite individual; duas alocações 3 e 4 contam 7, não duas pessoas.
8. IF créditos forem negativos, booleanos, não finitos ou fracionários sem permissão THEN a apuração SHALL rejeitá-los; zero é permitido.
9. WHEN frações forem explicitamente permitidas THEN a apuração SHALL reconciliar 0,1 + 0,2 com 0,3 em aritmética decimal, sem arredondar antes da conferência.
10. WHEN duas alternativas tiverem 20 créditos THEN a apuração SHALL mostrar empate e posição igual, sem escolher vencedora; IDs estabilizam apenas a apresentação.
11. IF uma tabela vinculada mostrar 999 contra 20 apurados THEN o render SHALL rejeitá-la, inclusive com `completeness: partial`.
12. IF um recibo estiver incompleto sem contradição THEN o render SHALL admitir somente entrega marcada parcial, com a lacuna identificada, sem selo de apuração completa.
13. WHEN um documento antigo não tiver recibo THEN a validação SHALL preservar sua leitura anterior, sem afirmar que a apuração foi mecanicamente conferida.
14. WHEN a votação vier de sessão adaptada THEN o vínculo SHALL preservar sessão e estágio aplicados, sem exigir um ID de sessão literal `d4` ou `c5`.
15. The documentação SHALL limitar a garantia aos recibos e tabelas vinculadas; números de narrativa livre continuam sujeitos à revisão humana.
16. The distribuição SHALL manter a apuração funcional dentro de cada pacote que contém o design system, sem depender de uma pasta irmã instalada.

## Verification

Derivar checks após aprovação, cobrindo créditos por unidade, totais, saldo inexplicado,
organizações, frações, empates e contradição em tabela parcial. Usar fixtures fictícias
mínimas, não material de `_SAMPLE/`. Verificar CLI, integração com render, sincronização,
versionamento, pacotes e CIs padrão; revisão independente com três mutações nos limites
por unidade, reconciliação e vínculo da tabela. Não exigir PDF visual novo: este recorte
preserva o render e o formato de tabela existentes. Se o build mudar layout, ampliar a prova.

## Out of scope

| Excluded | Why |
| --- | --- |
| C2, eleição geral, votação ponderada multicritério ou escolha automática da solução | O recorte é a soma de créditos D4/C5 e a regra explicitamente declarada. |
| Reconstituir votos individuais ausentes a partir do total | Produziria evidência inexistente. |
| Conferir automaticamente todo número em prosa ou percentuais livres | A garantia começa em dados estruturados e tabelas vinculadas. |
| Recusar documentos históricos por não terem recibo | Não há migração retroativa autorizada. |
| Exemplos metodológicos completos 4D/3E | Item 6 pausado; fixtures técnicas não são exemplos de referência. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Registro mínimo | Recibo por votação com cotas individuais e fontes | Permite conferir limites que o total agregado esconde. | n |
| Frações | Proibidas por padrão; adaptação pode declará-las | Mantém o padrão sem proibir uma regra documentada diferente. | n |
| Dados antigos | Metadado opcional, sem certificação automática | Preserva contratos consumidos e evita falsos positivos. | n |

**Open questions:** none - contratos e limites acima são propostas para revisão humana.

## Differences from the source

None - preserva adaptações por sessão de AD-003 e a separação entre voto e evidência de impacto.

## Sources

- `workshop-4d/references/preparacao-e-registro-4d.md` e `workshop-5c/references/preparacao-e-registro-5c.md`.
- `_DESIGN_SYSTEM/scripts/validators/_common.py`, `validators/__init__.py` e `scripts/render.py`.
- `_DESIGN_SYSTEM/contracts/deliverable-content.schema.json` e `response-sections.json`.
- `.specs/STATE.md`, AD-002, AD-003 e AD-007; sondagem de auditoria em `937f324` descrita em Problem.
