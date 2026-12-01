# Resultado do piloto de primeiro uso

Coleta em 01/12/2026, snapshot `937f324`. Substitui o registro anterior, em que os 14
cenários estavam bloqueados por limitações do ambiente de quem coletava.

| Host | pass | fail | blocked | Solicitações de tarefa |
| --- | --- | --- | --- | --- |
| Codex (codex-cli 0.172.0, sandbox workspace-write) | 2 | 4 | 1 | 7 |
| Claude Code (2.1.333, claude-opus-5-5) | 7 | 0 | 0 | 8 |

**Claude Code: comportamento conforme AD-006 nos sete cenários, com ressalva de AC 1.** O host carregou a instalação de usuário, não a cópia do projeto isolado; `briefing-inovacao` era 1.3.0, não a 1.2.1 do snapshot (ver Limites). A primeira tarefa de
cada skill por conversa executou o helper uma vez e leu o catálogo (rede ou cache de 24 h).
Repetição, compactação confirmada por `compact_boundary` e retomada não consultaram de novo.
Com o catálogo indisponível, houve uma tentativa e zero leituras reais; o usuário recebeu
aviso verdadeiro, o marcador ficou `unavailable`, a tarefa continuou e a interação seguinte não repetiu a tentativa.

**Codex: a consulta nunca chega ao catálogo no sandbox padrão.** A skill nativa foi ativada
e o helper foi executado em toda primeira tarefa, mas `--once-per-session` grava o marcador
em `~/.cache/eric-skills`, fora das raízes graváveis do `workspace-write`. O helper responde
`PermissionError` e encerra antes do catálogo. A tarefa continua, mas a versão nunca é
confirmada. O aviso ao usuário apareceu em 2 de 4 tentativas. Repetição e retomada não
reinvocaram o helper. Compactação ficou `blocked`: `codex exec` não oferece compactação manual.

## Achado para plano de correção separado

No Codex com sandbox padrão, a verificação de versão do primeiro uso não funciona: falha
o registro da tentativa e, mesmo que gravasse, a rede dos comandos fica desligada. Opções
a avaliar em plano próprio: guardar o marcador em local gravável dentro do sandbox, tentar
o catálogo mesmo sem marcador, ou declarar a limitação do host no guia. As skills não foram
alteradas para fazer o piloto passar.

## Limites

- Claude Code carregou a instalação de usuário (`~/.claude/skills`, links para o repositório),
  que tem precedência sobre a do projeto. `esteira-eric` é idêntica ao snapshot;
  `briefing-inovacao` difere só na versão e nos scripts do design system, com guia e helper
  da consulta idênticos.
- No modo headless do Claude Code, `repeat` e `resume` usam o mesmo `--resume`; a retomada
  ocorreu depois de outra conversa.
- A indisponibilidade foi produzida só para o helper (proxy recusado para o GitHub, API do
  host liberada) e com o cache do piloto sem catálogo.
- O cache real do usuário foi guardado antes da coleta e restaurado com o mesmo hash depois.
  Contas, hooks, permissões e skills não foram alterados.
- Integridade do registro não é aprovação do host. Os resultados valem para estes hosts,
  versões e modelos.

Evidências sanitizadas em `evidencias/`; trilhas brutas ficam fora do Git.
