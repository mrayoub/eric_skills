# Verificação de versão no primeiro uso

Antes da primeira tarefa de cada skill em uma conversa, execute a consulta abaixo.
Use o resultado nas interações seguintes: não consulte novamente a cada mensagem,
etapa, chamada de ferramenta, compactação ou retomada com o mesmo identificador.
Outra skill ou outra conversa tem sua própria primeira consulta.

## Executar

Requer Python 3. Substitua `<pasta-da-skill>` pelo caminho da skill em uso, mantendo
as aspas para caminhos com espaços. Execute o script da raiz dessa skill, não a cópia
interna de `assets/design-system`.

No Codex local, o processo recebe `CODEX_THREAD_ID`:

```bash
python3 "<pasta-da-skill>/scripts/check_updates.py" --once-per-session
```

No Claude Code, use a identidade `claude:...` já expandida no início do SKILL.md.
Passe o valor literal no argumento abaixo; não suponha que a substituição seja uma
variável disponível no shell:

```bash
python3 "<pasta-da-skill>/scripts/check_updates.py" --once-per-session --session-id "claude:<identificador-expandido>"
```

Não execute esse exemplo com o placeholder. Não use ID de turno, PID, horário nem um
novo identificador a cada mensagem. Sem execução de scripts ou identidade estável,
informe uma vez que a versão não pôde ser confirmada e continue a tarefa. Preserve
essa limitação no contexto da conversa; não afirme que a consulta foi realizada.

## Interpretar

O modo por sessão consulta somente a skill em uso. A primeira chamada informa versão
atualizada, versão disponível, alteração local ou impossibilidade de consultar. As
repetições da mesma combinação de conversa e instalação saem silenciosamente, sem
ler o catálogo nem repetir o aviso. Isso também vale se a primeira tentativa falhar.

O registro local distingue tentativa iniciada, consulta concluída e consulta
indisponível. Uma tentativa interrompida deixa a versão sem confirmação. Uma falha
de catálogo pode retornar código 0. Com `--strict`, uma versão nova retorna 1.
Em caso de falha, informe ao usuário que a versão não foi confirmada, continue a tarefa
e reutilize esse resultado na conversa.

Sem acesso ao repositório privado, configure `GITHUB_TOKEN` no ambiente local ou
consulte quem mantém as skills. Não envie o valor do token no chat ou nos arquivos.

## Repetir por pedido do usuário

Para nova consulta explícita, retire o modo por sessão. `--refresh` também ignora o
cache do catálogo; esse comando lista as skills encontradas na pasta de instalação:

```bash
python3 "<pasta-da-skill>/scripts/check_updates.py" --refresh
```

O catálogo pode ficar no cache do usuário (`~/.cache/eric-skills/`) por 24 horas.
No Codex, novas tentativas ficam em um diretório temporário privativo e a consulta
pode ler o cache mesmo quando o sandbox bloqueia a escrita nele. Se o catálogo em
cache vencer e a rede estiver bloqueada, a versão fica sem confirmação. Nos demais
hosts, os marcadores continuam no cache do usuário.

O marcador registra a primeira tentativa por conversa e instalação. A retomada usa
esse registro enquanto ele existir. O Codex prefere a raiz temporária padrão do
sistema para usar o mesmo marcador entre processos. Se o sandbox restringir essa
raiz, o script tenta usar a área temporária acessível ao processo. A limpeza dessa
área ou uma mudança nas raízes disponíveis pode permitir outra tentativa.

Consultar não instala nem substitui as skills. Atualizar exige pedido do usuário e
segue o canal de instalação existente. A instrução exige a consulta inicial; impor
sua execução pelo aplicativo depende do host. Os pacotes comuns não instalam hooks.
