# Piloto do primeiro uso das skills nos aplicativos reais

**Approved**: 2026-12-01 - user: "pode usando o /tlc-spec-lean os 5 planos"
**Status**: Aprovado para execução; item 6 permanece pausado.
**Planned at**: `937f324`, 2026-11-30.
**Item**: 1 da rodada de confiabilidade.

## Problem

O script de atualizações e os 14 pacotes passaram por testes determinísticos, mas esses
testes invocam o script diretamente. Eles não demonstram que o Codex ou o Claude Code
executam a consulta ao começar a usar uma skill, nem que deixam de repeti-la após uma
nova mensagem, compactação ou retomada. O guia declara essa dependência do aplicativo.

O piloto deve produzir evidência observada de quais garantias funcionam em cada host,
com limitações e falhas separadas. Não pode transformar uma execução direta do helper
em prova de que a skill o chamou por iniciativa do seu workflow.

## Shape

Reutilizar os pacotes publicados, o guia e o contrato de registro existentes. A coleta
usa as invocações nativas dos aplicativos; um verificador de evidências novo avalia a
integridade dos registros, sem executar a tarefa em lugar do aplicativo.

```mermaid
flowchart TD
    A["1. _SKILLS_PRONTAS, catalog.json e _SHARED/atualizacoes.md (exists)"] --> B["2. _EVALS/primeiro-uso/roteiro.md e cenarios.json (new)"]
    B --> C["3. Codex e Claude Code (exists)"]
    C --> D["4. _EVALS/primeiro-uso/verificar_registros.py, pilot_records.py e resultados (new)"]
```

1. `_SKILLS_PRONTAS`, `catalog.json` e `_SHARED/atualizacoes.md` (exists) fornecem a
   distribuição de `937f324`, sua identidade e o comportamento esperado.
2. `_EVALS/primeiro-uso/roteiro.md` e `_EVALS/primeiro-uso/cenarios.json` (new) descrevem
   solicitações fictícias, pré-condições, sete cenários e evidências exigidas. Usar
   `cenarios.json`, não outra pasta com `evals.json`, para preservar as 14 suítes existentes.
3. Codex e Claude Code (exists) recebem as skills por seus mecanismos nativos em projeto
   temporário. O operador usa duas skills, `esteira-eric` e `briefing-inovacao`,
   sem dar ao agente a expectativa de chamar o verificador ou o comando que deve executar.
4. `_EVALS/primeiro-uso/verificar_registros.py` (new), apoiado em `_EVALS/pilot_records.py` (new), confere cobertura e localizadores;
   um relatório identifica o resultado observado por host e cenário. Dados brutos ficam
   fora do Git; somente registros revisados e sem informações pessoais são versionados.

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Execução do script, resultado da consulta e ativação da skill passam a ser observações separadas. |
| stored data | Novos registros de avaliação; nenhuma migração de preferências, contas ou cache real. |
| readers | O mantenedor pode distinguir garantia observada, falha de comportamento e cenário tecnicamente indisponível. |

```mermaid
erDiagram
    PILOTO ||--|{ HOST : examina
    HOST ||--|{ CENARIO : executa
    CENARIO ||--o{ EVIDENCIA : sustenta
```

New: inventário de evidências por host e cenário, sem alterar a instalação publicada.

## Surface

None - não há API ou mudança da CLI distribuída. O roteiro é um documento de operação.
O verificador local novo lê um registro JSON e retorna 0 se a documentação da execução
estiver íntegra ou 1 se faltar cobertura, localizador ou classificação. Integridade
do registro não significa que o comportamento do host passou.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Classificação das observações | Cada cenário recebe `observed_status: pass, fail, blocked` e localizadores; `blocked` exige motivo técnico e não entra como acerto ou erro comportamental. | Converter indisponibilidade em passou/não acionou: repetiria o erro documentado na avaliação de triggers. |
| Identidade do piloto | Cada registro conserva `snapshot_sha`, versão/hash do pacote, aplicativo/versão, modelo/configuração, cenário, sequência de mensagens e referências às evidências. IDs de sessão são pseudonimizados de forma estável no material publicado. | Relatório sem distribuição ou sem identidade da conversa: não permite distinguir retomada de nova conversa. |

## Criteria

### S1: Evidência da consulta iniciada pelo workflow nativo

**Acceptance Criteria**

1. The piloto SHALL abranger Codex e Claude Code com o mesmo snapshot de skills identificado no registro.
2. WHEN a primeira tarefa de uma skill ocorrer THEN o registro SHALL mostrar a ativação nativa e a execução real da consulta, separadas de qualquer comando do operador.
3. WHEN a mesma skill receber outra solicitação na mesma conversa THEN o piloto SHALL verificar ausência de segunda consulta e registrar se houve nova invocação silenciosa do helper.
4. WHEN outra skill for usada na mesma conversa THEN o piloto SHALL observar uma primeira tentativa própria para essa instalação.
5. WHEN uma nova conversa usar a primeira skill THEN o piloto SHALL observar uma nova primeira tentativa.
6. WHEN a conversa for compactada mantendo a identidade THEN o piloto SHALL observar que a consulta não foi repetida na tarefa seguinte.
7. WHEN a conversa for encerrada e retomada mantendo a identidade THEN o piloto SHALL observar que a consulta não foi repetida na tarefa seguinte.
8. IF o catálogo estiver indisponível em ambiente controlado THEN o piloto SHALL verificar aviso verdadeiro, ausência de confirmação da versão e continuidade da tarefa, sem retry automático na interação seguinte.
9. IF não for possível observar um cenário sem alterar o aplicativo, suas contas ou as skills publicadas THEN o relatório SHALL classificá-lo como blocked, sem declarar o host aprovado nesse cenário.
10. The evidência SHALL distinguir tentativas do helper e leituras reais do catálogo; saída vazia sozinha não prova ausência de consulta.
11. The relatório SHALL cobrir 14 combinações, sete cenários por host, com contagem explícita de pass, fail e blocked.
12. The piloto SHALL executar sequencialmente no máximo oito solicitações de tarefa por host; comandos de compactação/retomada e consumo informado pelo host devem ser registrados separadamente.
13. IF houver autenticação inválida, limite de uso, timeout ou perda da trilha THEN a execução SHALL parar, conservar o que foi observado e impedir ampliação automática de consumo.
14. The piloto SHALL preservar skills, hooks globais, contas e preferências do usuário; qualquer preparo ou escrita de teste fica em espaço isolado autorizado.

## Verification

Antes de executar, derivar checks para os sete cenários e os dois hosts, com cada membro
da matriz ligado à prova correspondente. Preparar versões, disponibilidade de Python e
acesso ao catálogo sem registrar credenciais. Identificadores e tokens não são provas
que devam aparecer no repositório.

Usar teste de integridade para os registros, testes negativos do coletor e um walk real
por cenário, com logs/localizadores. Não reutilizar um wrapper de chamada direta como
evidência de ativação nativa. Se o host não expuser eventos suficientes, registrar blocked
e a observabilidade que falta, em vez de inferir execução pela resposta do modelo.

A indisponibilidade do catálogo deve ser produzida em ambiente isolado, sem desligar
a rede global ou alterar autenticação do usuário. Se isso exigir intervenção fora do
escopo, o cenário fica blocked. Não modificar a skill para forçar o comportamento desejado.

O resultado inclui uma revisão independente das evidências. O gate da coleta pode
passar com diagnóstico de host falho; isso não autoriza dizer que o primeiro uso está
validado. Publicar ambos os estados separadamente. Não há referência visual vinculante.

## Out of scope

| Excluded | Why |
| --- | --- |
| Implementar hooks, instalar plugins ou mudar autenticação global | O piloto mede a solução distribuída; novas integrações exigem decisão própria. |
| Avaliar a qualidade metodológica de relatórios e notas | É o item 3. |
| Alterar o script para fazer o cenário passar | Falhas observadas viram achados para plano de correção separado. |
| Benchmark de todos os modelos, versões e aplicativos web | O recorte inicial é de dois hosts locais. |
| Exemplos metodológicos completos 4D/3E | Item 6 pausado pelo usuário. Fixtures fictícias mínimas de teste não são esses exemplos de referência. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Snapshot inicial | 937f324, distribuição publicada e verificada | Isola a capacidade recém-entregue de alterações futuras. | n |
| Tamanho inicial | Sete cenários por host, executados sequencialmente | Cobre a frequência solicitada com fronteiras distintas de sessão e falha. | n |
| Skills do piloto | esteira-eric e briefing-inovacao | Inclui a exceção sem design system e um pacote com design system; não representa cobertura nativa das 14 skills. | n |
| Contas e ambiente | Usar apenas acesso já disponível e ambiente isolado | Não pressupõe nova assinatura, chave ou permissão ampla. | n |

**Open questions:** none - o recorte está proposto para revisão; falta de pré-condição na execução será registrada como blocked.

## Differences from the source

None - as regras aprovadas em AD-006 são o comportamento medido, sem alterar seu contrato.

## Sources

- `.specs/STATE.md`, AD-006 e AD-007.
- `_SHARED/atualizacoes.md` e `.specs/features/documentacao_atualizacoes/verification.md`.
- `_TESTS/test_session_updates.py`: provas atuais do script e dos pacotes.
- `_EVALS/triggers/resultados.md`: falhas históricas de identificação e tratamento de erros no runner.
- Pedido do usuário: criar planos 1 a 5 e manter o item 6 pausado.
