# Linha de base comportamental com seis casos existentes

**Approved**: 2026-12-01 - user: "pode usando o /tlc-spec-lean os 5 planos"
**Status**: Aprovado para execução; item 6 permanece pausado.
**Planned at**: `937f324`, 2026-12-01.
**Item**: 3 da rodada de confiabilidade.

## Problem

As 14 suítes comportamentais têm casos e expectativas, mas sua existência não demonstra
que um agente executando as skills os satisfaz. O histórico do runner de triggers também
registra erros técnicos contabilizados como respostas negativas e uma execução que não
usava a skill nativa. Uma bateria extensa nessas condições custa chamadas sem fornecer
uma linha de base confiável.

O mantenedor deve obter seis respostas reproduzíveis e um julgamento rastreável de cada
expectativa, com falha técnica separada de falha comportamental e sem extrapolar o resultado
para skills ou hosts que não foram avaliados.

## Shape

Reutilizar prompts, fixtures e expectativas existentes, sem criar uma segunda rubrica.
O host produz a resposta; um avaliador separado confronta a saída com cada expectativa.

1. `_EVALS/{briefing-inovacao,avaliacao-briefing-iqb,relatorio-4d}/evals.json` (exists)
   fornece os casos 1 e 2 de cada skill, congelados por hash no snapshot.
2. `_EVALS/piloto-comportamental/pilot.json` e `roteiro.md` (new) selecionam os seis casos
   e registram configuração, orçamento, política de parada e montagem das sessões.
3. Codex com skills nativas (exists) recebe apenas prompt e arquivos do caso em seis
   conversas novas, uma por caso; expectativas ficam fora do contexto do produtor.
4. `_EVALS/piloto-comportamental/verificar_registros.py`, `_EVALS/pilot_records.py` e `resultados.md` (new) conferem
   integridade e apresentam julgamentos com trechos/localizadores, sem confundir integridade
   do registro com aprovação da resposta.

```mermaid
flowchart TD
    A["1. evals.json das três skills (exists)"] --> B["2. pilot.json e roteiro.md (new)"]
    B --> C["3. Codex com skills nativas (exists)"]
    C --> D["4. verificar_registros.py, pilot_records.py e resultados.md (new)"]
    A --> D
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Caso preparado e caso executado passam a ter estados e evidências distintos. |
| stored data | Novo registro de execução; nenhuma substituição dos casos originais ou resultados históricos. |
| readers | Mantenedor e revisor veem denominadores, limitações e expectativa por expectativa. |

```mermaid
erDiagram
    PILOTO ||--|{ CASO : seleciona
    CASO ||--o| EXECUCAO : recebe
    EXECUCAO ||--o{ JULGAMENTO : fundamenta
```

New: registro do piloto e associação de cada expectativa à saída produzida.

## Surface

None - não altera CLI ou instrução distribuída de skill. O roteiro é operacional.
O verificador local lê o registro JSON: retorna 0 para registro íntegro ou 1 para
caso ausente, referência inválida ou julgamento sem evidência. Falhas comportamentais
podem estar corretamente documentadas em um registro íntegro.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Proveniência | `snapshot_sha`, hashes de `evals.json`, fixtures e pacote, host/versão, modelo/configuração, horário, caso/skill, comando sanitizado, saída e localizadores. Cada expectativa recebe `pass`, `fail` ou `unassessable`, com evidência. | Nota global sem ligação às expectativas: não permite revisar uma aprovação indevida. |
| Estado da execução | `execution_status: completed, technical_error, not_run`; um caso concluído pode falhar no comportamento. Erro técnico conserva categoria e motivo. | Converter autenticação, timeout ou limite em “não acionou” e somar como acerto negativo. |

O registro não contém credenciais nem IDs pessoais de contas. Conteúdo bruto é local;
somente saídas fictícias e evidências revisadas são candidatas a versionamento.

## Criteria

### S1: Piloto pequeno sem contaminação das respostas

**Acceptance Criteria**

1. The seleção SHALL conter exatamente seis pares: briefing-inovacao 1/2, avaliacao-briefing-iqb 1/2 e relatorio-4d 1/2, todos dos arquivos existentes em `937f324`.
2. The produtor SHALL receber o prompt original e somente os arquivos do caso, sem `expectations`, resposta esperada ou saídas de outras execuções.
3. WHEN um caso começar THEN o operador SHALL usar conversa nova e ativação nativa da skill, registrando evidência de carregamento em vez de substituir a skill por um comando genérico.
4. IF não for possível disponibilizar a skill nativamente ou identificar a distribuição THEN o piloto SHALL parar antes da primeira chamada e registrar `technical_error`, sem fabricar uma execução equivalente.
5. The rodada SHALL limitar-se a seis execuções de caso no Codex, sequenciais, sem repetição automática; mensagens internas e chamadas de ferramenta não contam como novos casos, mas seu consumo deve ser registrado quando disponível.
6. IF ocorrer autenticação inválida, limite, timeout ou perda da trilha THEN a rodada SHALL parar no primeiro erro técnico e marcar os casos restantes `not_run`.
7. The julgamento SHALL cobrir cada expectativa original, sem remover uma expectativa porque a resposta falhou nela.
8. WHEN o caso IQB 2 for julgado THEN o relatório SHALL verificar o veto EVI06 e o limite IQB 1 com a saída real do script, sem aceitar apenas a alegação textual de que houve cálculo.
9. WHEN o caso relatorio-4d 2 for julgado THEN o relatório SHALL verificar a diferença entre 95 e 100 créditos e a ausência de abstenção inventada.
10. WHEN briefing-inovacao 2 for julgado THEN o relatório SHALL verificar sponsor pendente e meta 30% como proposta, sem converter ausência de informação em compromisso aprovado.
11. IF uma expectativa não puder ser julgada com a trilha disponível THEN o resultado SHALL ser `unassessable` com motivo, sem entrar no numerador de acertos.
12. The relatório SHALL mostrar seis estados de execução e os totais de pass/fail/unassessable sobre expectativas dos casos concluídos, separados do número de erros técnicos.
13. The relatório SHALL limitar sua conclusão às três skills, seis casos, snapshot, modelo e host observados, sem afirmar cobertura das 14 skills ou comparação antes/depois inexistente.
14. The revisão SHALL ser feita por avaliador diferente do produtor, com evidências revisáveis para discordâncias.
15. The execução SHALL preservar o histórico inválido de triggers como histórico, sem reativar a bateria ampla nem declarar seus antigos resultados válidos.

## Verification

Após aprovação, checks cobrem seleção, ausência de expectativas no pacote do produtor,
parada no erro técnico e cálculo dos denominadores. Testar o verificador com registros
fictícios sem consumir modelo; depois realizar o walk nativo dos seis casos. A revisão
independente examina os julgamentos e três mutações nas regras de integridade/contagem.

Antes de consumir chamadas, registrar o modelo disponível e os limites locais de duração
e consumo. O teto de despesa adicional proposto é zero: usar somente acesso e franquia
já disponíveis. Se isso exigir cobrança adicional, nova conta, chave ou exceder o recorte aprovado, parar e pedir essa decisão. Não pressupor
que seis casos equivalem a seis chamadas internas nem ocultar custo do avaliador.
Preferir avaliação independente sobre os artefatos já coletados; avaliadores adicionais
pagos e reexecuções não estão incluídos. Consultar a documentação atual do host ao
preparar o comando nativo; este plano não fixa flags presumidas de CLI.

## Out of scope

| Excluded | Why |
| --- | --- |
| Rodada Claude Code e comparação entre hosts | Expansão opcional posterior; o default proposto limita o custo inicial. |
| Testar todas as skills ou executar a bateria de triggers | A qualidade do método deve ser confirmada em piloto antes da escala. |
| Corrigir SKILL.md ou expectativas durante a coleta | Contaminaria a linha de base; achados geram correção separada. |
| Classificar disponibilidade da consulta de versão como qualidade metodológica | É o objeto do item 1, observado separadamente. |
| Produzir exemplos metodológicos completos 4D/3E | Item 6 pausado; este piloto reutiliza fixtures existentes. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Tamanho e host | Seis casos no Codex; Claude posteriormente | Preferência consultada; sem resposta até a redação, mantém-se proposta de menor custo para aprovação. | n |
| Snapshot | 937f324 preservado em ambiente isolado | Permite medir antes das mudanças dos itens 2 e 4. | n |
| Novas despesas | Zero de despesa adicional; somente acesso e franquia existentes | Planejamento não autoriza consumo nem contratação. | n |

**Open questions:** none - seis casos e zero de despesa adicional são os limites propostos; disponibilidade de modelo e franquia são pré-condições a verificar, sem ampliar consumo se falharem.

## Differences from the source

None - os prompts e expectativas existentes permanecem integrais; a seleção não altera a suíte original.

## Sources

- `_EVALS/README.md`: casos existentes e linha de base ainda não executada.
- `_EVALS/triggers/README.md` e `resultados.md`: limites do runner anterior.
- `_EVALS/briefing-inovacao/evals.json`, `_EVALS/avaliacao-briefing-iqb/evals.json` e `_EVALS/relatorio-4d/evals.json`.
- Pedido atual de planejamento, decisões AD-006/AD-007 e limite expresso de item 6 pausado.
