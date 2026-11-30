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
indisponível. Uma tentativa interrompida não confirma versão. Código 0 sozinho não
prova sucesso: falhas de catálogo também retornam 0; com `--strict`, versão nova
retorna 1. Uma falha não bloqueia a tarefa principal.

Sem acesso ao repositório privado, configure `GITHUB_TOKEN` no ambiente local ou
consulte quem mantém as skills. Não envie o valor do token no chat ou nos arquivos.

## Repetir por pedido do usuário

Para nova consulta explícita, retire o modo por sessão. `--refresh` também ignora o
cache do catálogo; esse comando lista as skills encontradas na pasta de instalação:

```bash
python3 "<pasta-da-skill>/scripts/check_updates.py" --refresh
```

A consulta pode guardar o catálogo por 24 horas e registros de tentativa no cache do
usuário (`~/.cache/eric-skills/`), fora das instalações. Cache de catálogo e primeira
utilização por conversa são controles diferentes. Uma versão publicada durante uma
conversa longa não gera nova consulta automática. Apagar os registros permite novas
tentativas; eles não expiram automaticamente enquanto a conversa pode ser retomada.

Consultar não instala nem substitui as skills. Atualizar exige pedido do usuário e
segue o canal de instalação existente. A instrução exige a consulta inicial; impor
sua execução pelo aplicativo depende do host. Os pacotes comuns não instalam hooks.
