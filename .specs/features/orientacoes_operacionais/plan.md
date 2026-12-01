# Orientações atuais para Mural e seções do scorecard

**Approved**: 2026-12-01 - user: "pode usando o /tlc-spec-lean os 5 planos"
**Status**: Aprovado para execução; item 6 permanece pausado.
**Planned at**: `937f324`, 2026-12-01.
**Item**: 5 da rodada de confiabilidade.

## Problem

Os blueprints operacionais de Mural 3E/4D ainda nomeiam ações antigas como
`facilitate_4d_workshop` e `compile_3e_report`. Essas ações não são os nomes das skills
atuais. O scorecard, por sua vez, possui três chaves obrigatórias no contrato, mas quem
redige o documento não encontra uma correspondência curta entre títulos e `section_key`.
Isso dificulta o encaminhamento e favorece erros de preenchimento que não são metodológicos.

O leitor deve encontrar destinos atuais e copiar as três chaves corretas do scorecard,
sem depender de nomes históricos nem interpretar uma promessa de automação inexistente.

## Shape

Reutilizar os nomes de skills e as chaves já existentes; a mudança é documental e não
adiciona contrato, regra de pontuação, integração ou formato de exportação.

1. `workshop-3e/references/mural-board-3e-template.md` (exists) e
   `workshop-4d/references/mural-board-4d-template.md` (exists) substituem os quatro
   destinos antigos e descrevem o uso do blueprint conforme ferramentas disponíveis.
2. `scorecard-inovacao/references` e `scorecard-inovacao/SKILL.md` (exists) recebem
   uma tabela curta título→chave e o link para descobri-la antes de preparar o JSON.
3. `_DESIGN_SYSTEM/response-sections.json` (exists) e `contracts/innovation-scorecard.schema.json`
   (exists) são a fonte de conferência; permanecem inalterados.
4. `_TOOLS/build_catalog.py` e `_TOOLS/build_dist.py` (exists) versionam e empacotam
   somente as skills cujo conteúdo distribuído mudou.

```mermaid
flowchart LR
    A["1. workshop-3e/references/mural-board-3e-template.md e workshop-4d/references/mural-board-4d-template.md (exists)"] --> D["4. build_catalog.py e build_dist.py (exists)"]
    B["2. referências e SKILL.md scorecard (exists)"] --> D
    C["3. response-sections.json e schema (exists)"] --> B
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Nomes históricos deixam de funcionar como instrução operacional atual; originais de referência permanecem históricos. |
| stored data | Nenhuma migração, chave renomeada ou alteração de schema. |
| readers | Facilitador encontra a skill atual; produtor do scorecard encontra a chave exigida pelo contrato. |

Data: none - somente orientações e pacotes derivados; não muda dados dos projetos.

## Surface

None - nenhuma API, CLI ou assinatura de schema muda. O leitor usa os mesmos arquivos
de orientação com destinos atuais e uma tabela de correspondência.

## Landing

None - não adiciona dependência, persistência ou contrato consumido. Preserva literalmente
os IDs e chaves existentes; textos operacionais são reversíveis.

## Criteria

### S1: Instruções que correspondem às capacidades existentes

**Acceptance Criteria**

1. The blueprint 3E SHALL apontar `workshop-3e` no lugar de `facilitate_3e_workshop` e `relatorio-3e` no lugar de `compile_3e_report`.
2. The blueprint 4D SHALL apontar `workshop-4d` no lugar de `facilitate_4d_workshop` e `relatorio-4d` no lugar de `compile_4d_report`.
3. The orientação de Mural SHALL descrever o blueprint como suporte à montagem manual ou por ferramenta disponível e autorizada, sem garantir criação automática de board pela skill isolada.
4. The referência do scorecard SHALL mapear exatamente `Alinhamento e oportunidade`→`alignment_opportunity`, `Redução de riscos`→`risk_reduction` e `Próximo gate`→`next_gate`.
5. The `scorecard-inovacao/SKILL.md` SHALL apontar para essa referência no fluxo de preparação do conteúdo, antes da renderização.
6. The orientação SHALL indicar `section_key` como chave técnica do bloco, mantendo o título legível e sem apresentar seções auxiliares como novas chaves obrigatórias.
7. The alteração SHALL preservar os IDs de entregáveis, o schema do scorecard e a escala oficial de maturidade, sem acrescentar nota média ou renomear critérios.
8. The alteração SHALL preservar os arquivos históricos RC6 e seus nomes originais; a busca de nomes antigos deve distinguir arquivo histórico de instrução operacional.
9. The pacotes SHALL conter os textos atualizados com versões e hashes coerentes nas três skills afetadas, sem alteração artificial de versão nas demais.

## Verification

Conferir os quatro destinos nos dois blueprints e os três pares título/chave contra
as fontes existentes. Revisar leitura, links e promessas de automação. Não criar testes
que apenas repitam frases de uma edição editorial; reutilizar checks de links, integridade,
catálogo e canais de distribuição. A revisão independente deve examinar os destinos e a
correspondência com o schema, além de três mutações aplicáveis às garantias verificáveis
de links/mapeamento/distribuição. Se nenhum mecanismo apropriado suportar uma mutação,
registrar a limitação no preparo dos checks, sem inventar teste só para atingir contagem.

Rodar os CIs padrão antes do merge. Não regenerar exemplos visuais: a mudança não altera
render, dados canônicos ou layout. Não modificar arquivos oficiais de terceiros.

## Out of scope

| Excluded | Why |
| --- | --- |
| Criar integração ou publicar boards no Mural | Não há capacidade ou autorização adicional incluída nesta correção textual. |
| Reescrever a escala Strategyzer 0–5 ou o método do scorecard | Exige avaliação própria de conteúdo e licença. |
| Padronizar todo roteamento ou reescrever todas as skills | O recorte cobre os destinos antigos confirmados e a tabela ausente. |
| Alterar originais RC6 e arquivos de terceiros | São fontes históricas, não instruções ativas a corrigir. |
| Exemplos metodológicos completos 4D/3E | Item 6 pausado. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Tamanho da orientação | Uma tabela em referência existente, com link no SKILL.md | Evita inflar o corpo da skill e duplicar a tabela. | n |
| Fonte das chaves | Contrato e response-sections existentes | A correção ensina o contrato atual, sem redesenhá-lo. | n |
| Versionamento | Patch apenas nas três skills afetadas | Não há mudança de assinatura nem comportamento do render. | n |

**Open questions:** none - recorte editorial proposto para aprovação.

## Differences from the source

None - nomes técnicos atuais e chaves do contrato são preservados; só a orientação antiga muda.

## Sources

- `workshop-3e/references/mural-board-3e-template.md`: duas referências operacionais antigas.
- `workshop-4d/references/mural-board-4d-template.md`: duas referências operacionais antigas.
- `scorecard-inovacao/SKILL.md`, suas referências e `assets/scorecard-projeto.md`.
- `_DESIGN_SYSTEM/response-sections.json` e `_DESIGN_SYSTEM/contracts/innovation-scorecard.schema.json`.
- `.specs/STATE.md`, AD-002, AD-003 e AD-007; solicitação atual de planos, com item 6 pausado.
