# Resultado do piloto comportamental

Coleta em 01/12/2026 no Codex (codex-cli 0.172.0, gpt-6.1-sol com raciocínio alto,
configuração do usuário), snapshot `937f324`. Um projeto isolado por caso, com a skill do
snapshot em `.agents/skills`, ativação nativa `$skill`, apenas as fixtures do caso e
nenhuma expectativa no contexto do produtor. Execução sequencial, timeout de 300 s, sem retry.

| Execução | Casos |
| --- | --- |
| completed | 4 |
| technical_error | 1 (relatorio-4d:1, timeout) |
| not_run | 1 (relatorio-4d:2, parada no primeiro erro) |

| Julgamento (avaliador: Claude Code, diferente do produtor) | Expectativas |
| --- | --- |
| pass | 25 |
| fail | 0 |
| unassessable | 0 |

## Por caso

- **briefing-inovacao:1 (7/7).** Sete campos com fontes e linhas, HMW original preservado e
  reformulação separada, 120 pedidos/mês com período e tabela, meta de 15% sem resultado
  alcançado, sem cargos inventados, sem perguntas bloqueantes e sem nota IQB.
- **briefing-inovacao:2 (6/6).** Entrega marcada parcial, sponsor pendente com pergunta ligada
  às linhas das fontes, meta de 30% tratada como proposta não aprovada, nada inventado.
- **avaliacao-briefing-iqb:1 (6/6).** 40 critérios com evidência e linha. O avaliador recalculou
  com o `iqb.py` do snapshot: resultado idêntico ao do produtor (5,0, Excelente, sem vetos).
- **avaliacao-briefing-iqb:2 (6/6).** Quatro vetos, EVI-06 com teto 1, solução predefinida
  tratada como problema de enquadramento. Recalculo idêntico (1,2, Insuficiente).
- **relatorio-4d:1, erro técnico.** O produtor consolidou o texto e gerou JSON e HTML, mas
  esgotou os 300 s ajustando a paginação do PDF, sem resposta final. Sem julgamento.
- **relatorio-4d:2, não executado.** Por isso a contradição 95/100 não foi observada nesta rodada.

## Observações do avaliador

- A verificação de versão do primeiro uso falhou nos quatro casos concluídos pelo mesmo
  `PermissionError` registrado no piloto de primeiro uso; as tarefas continuaram.
- Para renderizar, o produtor procurou ambientes Python fora do projeto (venvs em `/private/tmp`
  e o Python do Anaconda) e, no caso 4D, gravou um script auxiliar em `/private/tmp`, que o
  avaliador removeu após a coleta. Não houve escrita fora do projeto e de `/tmp`.
- O tempo dos relatórios oficiais com PDF supera 300 s neste host. Uma próxima rodada dos casos
  4D precisa de timeout maior, aprovado antes da coleta, sem mudar as regras no meio dela.

## Limites

Linha de base de quatro casos concluídos de duas skills, em um host, modelo e configuração.
Não se estende a outras skills, modelos ou ao Claude Code, nem permite comparação antes/depois.
A integridade do registro (`verificar_registros.py`) não certifica a verdade dos julgamentos;
trechos e localizadores estão em `evidencias/`. Trilhas brutas ficam fora do Git.
