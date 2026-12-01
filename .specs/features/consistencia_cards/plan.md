# Consistência entre plano de experimentação, Test Cards e Learning Cards

**Approved**: 2026-12-01 - user: "pode usando o /tlc-spec-lean os 5 planos"
**Status**: Aprovado para execução; item 6 permanece pausado.
**Planned at**: `937f324`, 2026-12-01.
**Item**: 4 da rodada de confiabilidade.

## Problem

Learning Cards já exigem ID e versão do Test Card e rejeitam autorreferência, mas a
validação individual não verifica se esse Test Card existe no conjunto de arquivos ou
se a versão coincide. O plano de experimentação também não possui uma lista estruturada
de cards associados. Um documento pode estar válido isoladamente e apontar para uma
versão que os arquivos reunidos não contêm.

O mantenedor deve conseguir conferir as relações de um conjunto disponível, sem tornar
obrigatória a entrega conjunta e sem dizer que a ausência de um arquivo prova inexistência.

## Shape

Reutilizar os IDs, versões e campos de vínculo existentes; conferir o conjunto em uma
CLI separada, com um núcleo testável, sem transformar o render individual em busca global.

1. JSONs canônicos -> `_DESIGN_SYSTEM/scripts/check_experiment_bundle.py` (new): lê os
   arquivos declarados pelo operador e identifica tipo, `artifact_id` e `content_version`.
2. Contratos `experiment-plan`, `test-card` e `learning-card` (exists) mantêm suas formas;
   o plano admite `metadata.test_card_refs` (new) para referências prospectivas opcionais.
3. `check_experiment_bundle.py` (new) resolve pares ID/versão exatos, diferencia lacuna
   de contradição e retorna relatório; não busca arquivos fora dos caminhos informados.
4. Guias de `experimentacao-inovacao` (exists), `workshop-3e` (exists), `relatorio-3e`
   (exists) e `_TOOLS/sync_shared.py` (exists) tornam a conferência descobrível e distribuída.

```mermaid
flowchart TD
    A["1. check_experiment_bundle.py (new)"] --> B["2. experiment-plan, test-card e learning-card (exists); test_card_refs (new)"]
    B --> C["3. check_experiment_bundle.py: resolução (new)"]
    C --> D["4. experimentacao-inovacao, workshop-3e, relatorio-3e e sync_shared.py (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Validade isolada não passa a significar conjunto completo; conjunto fechado exige declaração do operador. |
| stored data | Referências opcionais no plano; IDs, versões e documentos antigos sem migração. |
| readers | CLI usa referências explícitas; render individual continua autônomo; skills recomendam conferir conjuntos disponíveis. |

```mermaid
erDiagram
    EXPERIMENT_PLAN }o--o{ TEST_CARD : referencia_versao
    LEARNING_CARD }o--|| TEST_CARD : deriva_de_versao
```

New: referências opcionais plano→Test Card; conferência das relações já existentes
Learning Card→Test Card. Unicidade no conjunto por `(artifact_id, content_version)` (door 2).

## Surface

None - nenhuma rota HTTP; a interface nova é a CLI local descrita a seguir.

CLI local disponível a qualquer operador:
`python3 scripts/check_experiment_bundle.py arquivo.json ... [--closed]`.
Recebe um ou mais JSONs canônicos TC/LC/plano, com conjunto aberto por padrão.
Retorna JSON `status`, `documents`, `findings`, referências e localizadores de
arquivos/campos. Exit codes: 0 consistente ou incompleto aberto; 1 contradição ou
incompleto fechado; 2 uso, IO, JSON malformado ou tipo não suportado.

Sem caminho de entrada, a CLI retorna 2 com instrução de uso. Não sobrescreve arquivos.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Referências do plano | `metadata.test_card_refs: [{"artifact_id":"TC-01","content_version":"1"}]`, opcional em `experiment_plan`. LC conserva `test_card_id` e `test_card_version` existentes. | Extrair vínculos por semelhança dos títulos: não distingue versões nem hipóteses parecidas. |
| 2. Identidade | Par exato de strings `(metadata.artifact_id, metadata.content_version)`; versões `1` e `1.0.0` não são normalizadas. Dois conteúdos JSON distintos com o mesmo par são conflito. | Impor SemVer ou escolher a maior versão automaticamente: muda contratos anteriores e pode vincular resultado ao teste errado. |
| 3. Saída e completude | `status: consistent, incomplete, invalid`; `findings:[{code,source_file,path,target_id,target_version,message}]`; `--closed` declara inventário completo e torna referência não resolvida bloqueante. | Ausência de arquivo sempre como erro ou sempre como sucesso: confunde recorte parcial com conjunto completo. |

Ao aprovar a porta compartilhada, registrar o contrato em STATE. Não há dependência
externa nova nem registro central obrigatório de experimentos.

## Criteria

### S1: Vínculos verificáveis sem exigir pacote completo

**Acceptance Criteria**

1. WHEN plano, TC e LC tiverem referências para o mesmo par exato existente THEN a CLI SHALL retornar `consistent` e exit 0.
2. IF o TC referenciado não estiver no conjunto aberto THEN a CLI SHALL retornar `incomplete`, exit 0 e a referência não resolvida, sem afirmar que o TC inexiste.
3. IF a mesma referência não resolvida ocorrer com `--closed` THEN a CLI SHALL retornar `incomplete` e exit 1.
4. IF o LC pedir TC-01 versão 2 e o conjunto contiver somente TC-01 versão 1 THEN a CLI SHALL retornar `incomplete`, informar a versão solicitada e a disponível, sem substituir 2 por 1; exit 0 aberto e exit 1 fechado.
5. WHEN TC-01 versões 1 e 2 coexistirem THEN a CLI SHALL resolver cada referência pela versão exata, sem tratar as duas versões como duplicação inválida.
6. IF dois JSONs diferentes declararem o mesmo ID e versão THEN a CLI SHALL retornar `invalid`; repetição do mesmo caminho ou cópias com o mesmo conteúdo JSON contam uma vez.
7. IF um LC referenciar sua própria identidade THEN a CLI SHALL rejeitar a autorreferência, preservando a garantia individual existente.
8. The conferência SHALL aceitar versões existentes como `1` e `1.0.0`, sem exigir SemVer ou convertê-las uma na outra.
9. WHEN um plano sem `test_card_refs` for validado individualmente THEN o render SHALL manter sua compatibilidade; na conferência do conjunto, a ausência da lista deve ser indicada como cobertura de vínculo não verificável, status `incomplete`.
10. WHEN houver plano com Test Cards prospectivos sem Learning Cards THEN a CLI SHALL preservar validade do conjunto, sem exigir resultados de testes ainda não realizados.
11. IF `test_card_refs` estiver presente e malformado THEN a conferência SHALL rejeitar o campo com caminho explícito, mesmo em documento marcado parcial.
12. The conferência SHALL comparar identidade e versão, sem reprovar variação textual entre hipótese planejada e hipótese descrita no aprendizado.
13. The CLI SHALL ler somente os caminhos informados, sem varrer a pasta pessoal, consultar rede ou alterar arquivos de entrada.
14. WHEN um card for entregue isoladamente THEN as instruções SHALL preservar esse uso e explicar que validar o card não prova a presença do documento referenciado.
15. The pacotes com design system SHALL incluir a mesma CLI, funcionando sem instalação de skills irmãs.

## Verification

Derivar checks de conjunto aberto/fechado, ausência, versão errada, duas versões válidas,
conflito de identidade, repetição idêntica e autorreferência. Comparação de conteúdo
desconsidera apenas formatação e ordem de chaves JSON; diferenças em dados continuam
conflito. Não usar comparação literal de hipótese ou heurística semântica como prova.
A presença de outra versão não prova contradição: em conjunto parcial, a versão pedida
pode estar fora do recorte. Somente referências resolvidas no tipo correto são conferidas.

Usar fixtures fictícias mínimas. Preservar testes individuais do vínculo TC/LC e rodar
integração da CLI, schemas, render isolado, sync, catálogo, pacotes e CIs padrão. Revisão
independente inclui três mutações em resolução de versão, distinção aberto/fechado e
detecção de conflito. Não criar exemplos metodológicos completos ou resultados fictícios
apresentados como evidência real. Nenhuma referência visual é alterada.

## Out of scope

| Excluded | Why |
| --- | --- |
| Julgar se observações sustentam aprendizado e decisão | É uma avaliação metodológica, não comparação determinística de arquivos. |
| Registro central, banco, descoberta automática ou migração de todos os projetos | O conjunto é explícito, local e pode ser parcial. |
| Exigir LC para todo TC ou invalidar entrega isolada | Testes prospectivos e entregas parciais são legítimos. |
| Substituir o vínculo já implementado no plano legado 011 | A feature estende a validação ao conjunto, sem refazer a garantia individual. |
| Exemplos metodológicos completos 4D/3E | Item 6 pausado. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Completude | Aberto por padrão; `--closed` explícito | Ausência no recorte não prova ausência no projeto. | n |
| Identidade | Par exato ID/versão já declarado | Evita reinterpretação dos documentos publicados. | n |
| Adoção | Plano novo pode declarar lista; planos antigos continuam renderizáveis | Não há autorização para backfill obrigatório. | n |

**Open questions:** none - regras do conjunto são propostas para revisão.

## Differences from the source

None - mantém os quatro campos dos cards, versões existentes e resultados prospectivos do 3E.

## Sources

- `_DESIGN_SYSTEM/contracts/{experiment-plan,test-card,learning-card}.schema.json`.
- `_DESIGN_SYSTEM/scripts/validators/learning_card.py` e exemplos canônicos existentes.
- `plans/011-learning-card-ligado-ao-test-card.md`: vínculo individual já entregue.
- SKILL.md de `experimentacao-inovacao`, `workshop-3e` e `relatorio-3e`; AD-003 e AD-007.
