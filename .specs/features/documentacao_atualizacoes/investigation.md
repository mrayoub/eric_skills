# Investigação de verificação no primeiro uso por sessão

## Verdict

A frequência é implementável: identificar a conversa e a instalação da skill, reservar
uma tentativa e conservar o resultado fora do contexto do modelo. A instrução no SKILL.md
exige a chamada inicial; o registro no script impede repetir a consulta caso essa chamada
seja refeita. Isso não transforma um pacote Markdown em um hook obrigatório do host.

Há dois níveis de garantia: o script pode limitar suas próprias consultas quando executado;
o aplicativo precisa de integração própria para impor que seja executado em todo primeiro uso.
Não foi encontrado um evento universal de primeira ativação de skill para todos os hosts.

## Local evidence

Baseline examinada: `b47627e`, em 30/11/2026. Nenhuma skill, script distribuído ou configuração
do aplicativo foi alterada nesta investigação.

- `_DESIGN_SYSTEM/scripts/check_updates.py` possui cache de catálogo por 24 horas, mas não
  possui registro de sessão. A função `installed` encontra skills irmãs; o modo atual
  compara todas as encontradas, sem selecionar somente a skill em ativação.
- `load_catalog` pode gravar cache no disco; portanto, não é correto prometer ausência de
  toda escrita. O verificador não instala nem substitui arquivos das skills.
- No tratamento de exceções da consulta, `main` imprime o aviso e retorna 0. Com `--strict`,
  retorna 1 se encontrar versão nova. Código 0 não equivale a consulta bem-sucedida, e
  código 1 não equivale necessariamente a falha da consulta.
- `_TOOLS/build_dist.py` aceita no frontmatter somente name, description, license,
  allowed-tools e metadata. Incluir hooks específicos do Claude nesses pacotes seria
  uma mudança de compatibilidade, não apenas uma melhoria documental.
- A execução atual recebe `CODEX_THREAD_ID` e `CODEX_SESSION_ID`; somente a presença foi
  inspecionada, sem publicar seus valores. A documentação de código consultada fundamenta
  o uso de `CODEX_THREAD_ID`; a mera existência de outra variável não estabelece seu contrato.

## Documentation

Fontes primárias consultadas; Context7 usado primeiro para resolver OpenAI Codex e buscar
os contratos de identificação de comandos. Os binários locais não fornecem fonte legível
do mecanismo; a documentação oficial e o repositório público completaram essa análise.

- [Codex exec-server, Command metadata](https://github.com/openai/codex/blob/main/codex-rs/exec-server/README.md#command-metadata):
  o processo recebe CODEX_THREAD_ID a partir do threadId; o identificador da chamada de
  ferramenta é separado. Isso fundamenta usar a conversa, não o turno ou a ferramenta.
- [Construção de skills em ChatGPT e Codex](https://learn.chatgpt.com/docs/build-skills):
  o formato contém instruções e arquivos auxiliares, carregados quando a skill é usada.
- [Hooks do Codex](https://learn.chatgpt.com/docs/hooks): hooks têm configuração e confiança
  próprias e recebem session_id; não foi identificado um evento SkillStart universal.
- [Claude Code, substituições e ciclo de vida](https://code.claude.com/docs/en/skills#available-string-substitutions):
  CLAUDE_SESSION_ID pode ser substituído no conteúdo da skill. Isso não deve ser confundido
  com disponibilidade universal dessa variável no ambiente do shell. A documentação também
  descreve persistência do conteúdo entre turnos e reapresentação após compactação.
- [Claude Code, hooks](https://code.claude.com/docs/en/hooks#hooks-in-skills-and-agents):
  existem hooks específicos de skill; once se aplica a hooks do frontmatter e remove o
  hook após execução bem-sucedida. Falha, bloqueio ou timeout podem fazê-lo executar de novo.
  Isso não constitui solução portátil para os pacotes atuais.

## Disposable probe

Executado somente com biblioteca padrão, dados fictícios e diretório temporário removido
ao final. Não houve consulta à rede nem alteração das instalações das skills.

| Prova | Resultado observado |
| --- | --- |
| Verificador atual com caminho de catálogo inexistente | Código 0, aviso de catálogo indisponível e nenhuma declaração de versão atualizada. |
| Catálogo fictício com versão 999.0.0 e modo strict | Código 1 e indicação de versão disponível. |
| Protótipo de reserva atômica, 32 chamadas concorrentes para a mesma sessão e skill | Uma única reserva vencedora. |
| Mesmo identificador de sessão com outra skill | Nova reserva permitida. |
| Outra sessão com a mesma skill | Nova reserva permitida. |
| Nova chamada para combinação já reservada | Reserva recusada, permitindo pular a consulta. |

O protótipo usou threads e criação exclusiva de arquivo. Demonstra a viabilidade do
controle de frequência, mas não valida a implementação futura, múltiplos processos,
Windows, permissões, encerramento abrupto ou a ativação real pelo aplicativo.

## Risks

| Risco | Consequência | Tratamento proposto |
| --- | --- | --- |
| Depender somente da memória da conversa | Compactação, releitura ou interpretação podem repetir ou omitir a consulta. | Instrução explícita no início e registro externo por identidade estável. Omissão da chamada inicial continua dependendo do host. |
| Confundir sessão, processo e turno | PID ou toolCallId variam durante uma conversa; marcador global pode impedir a consulta em outras skills ou conversas. | Chave por host, conversa e caminho real da instalação; nunca um marcador único ou data do dia. |
| Tratar retorno 0 como sucesso | Uma falha de rede passa a ser registrada como versão confirmada. | Resultado estruturado ou separação interna entre checked e unavailable, preservando a CLI antiga. |
| Concorrência | Duas ativações podem consultar e avisar simultaneamente. | Reserva atômica antes da consulta e testes entre processos na implementação. |
| Interrupção após reservar | A consulta pode não terminar, embora exista registro. | Estado started não vale como confirmação; não prometer exatamente uma execução concluída sob falhas; permitir repetição explícita. |
| Marcador sem permissão ou persistência | A proteção não consegue garantir ausência de repetição. | Informar a limitação sem declarar sucesso; não gravar na pasta instalada; testar permissões e ambientes temporários. |
| Cache de catálogo antigo | Nova sessão pode comparar contra um catálogo de até 24 horas; atualização publicada durante a conversa não gera novo aviso. | Explicitar a defasagem e conservar refresh manual. Cache de dados e frequência de execução são regras diferentes. |
| Rede indisponível ou repositório privado | A primeira tarefa pode sofrer timeout ou receber aviso; bloquear a tarefa tornaria a rede pré-requisito de toda skill. | Propor tentativa obrigatória com falha explícita e não bloqueante, sem retries automáticos na mesma combinação. Essa política depende da revisão do plano. |
| Portabilidade entre hosts | Hooks de Claude não são reconhecidos pelos demais; apps sem execução ou identidade estável não oferecem a mesma garantia. | Preservar frontmatter compatível, usar identidade documentada onde disponível e declarar a limitação nos outros ambientes. |
| Estado crescendo entre conversas | Marcadores antigos acumulam arquivos. | Registrar horário e definir retenção de manutenção; expirar um marcador pode permitir nova consulta em uma conversa muito antiga e deve ser documentado. |

## Recommendation

Adotar a tentativa obrigatória no primeiro uso, com proteção por conversa e skill em
ambientes identificáveis. Tornar a falha visível uma vez e continuar o trabalho é a
proposta de menor impacto; não confundir isso com versão atualizada. A atualização da
skill continua sendo uma ação separada.

Não usar apenas uma frase no SKILL.md como prova de execução única, nem usar cache de
24 horas como se fosse sessão. Não adicionar hooks exclusivos de um host aos pacotes
comuns sem uma decisão separada sobre distribuição e compatibilidade.

O plano foi revisado para refletir a obrigatoriedade solicitada, com a limitação explícita
de que impor a primeira chamada pelo aplicativo é diferente de evitar repetições no script.
