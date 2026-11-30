# Nomenclatura do design system e verificação no primeiro uso

**Approved**: 2026-11-30 - user: "plano aprovado pode executar"
**Status**: Concluído localmente; revisão independente encerrada e gate sem erros ou avisos. As provas regeneradas em proofs.md identificam o HEAD verificado.
**Publication authorized**: 2026-11-30 - user: "lembre-se de seguindo a skill /tlc-spec-lean que no final se estiver tudo certo vc deve executar os erges, commits e push para ir para o remoto executando todos os ci's padroes". Publicar a branch, integrar por PR após os checks obrigatórios e acompanhar os workflows padrão após o merge.
**Baseline**: `b47627e`.
**Scope update**: O usuário corrigiu a proposta: "a verificacao de versao de skills fosse obrigatoria no inicio de uso de cada skill e nao em cada requisicao" e pediu avaliar a primeira execução por sessão e seus riscos. Esta versão substitui a proposta de consulta apenas opcional.

## Problem

O título de `_DESIGN_SYSTEM/README.md` ainda usa `my_skills`. As 14 skills distribuem
um verificador, mas não estabelecem uma consulta obrigatória no primeiro uso por conversa.
O script tem cache do catálogo por 24 horas, sem registro por sessão ou por skill.
Repetir a instrução sem esse registro pode gerar novas consultas e avisos em cada turno.

O resultado desejado é consultar a versão antes da primeira tarefa de cada skill na
conversa e reaproveitar esse resultado nas tarefas seguintes, sem atualizar a instalação
automaticamente. A correção do título para `eric_skills` continua no escopo.

## Shape

Reutilizar o verificador, as fontes compartilhadas e os canais de distribuição existentes.
Acrescentar uma proteção no verificador para não repetir a consulta por conversa e skill;
as instruções dos SKILL.md continuam responsáveis por exigir a chamada inicial.
Um pacote Markdown isolado não oferece, por si só, execução compulsória pelo host.

```mermaid
flowchart TD
    A["1. SKILL.md das 14 skills, README.md, _TOOLS/README.md (exists) e _SHARED/atualizacoes.md (new)"] --> B["2. _DESIGN_SYSTEM/scripts/check_updates.py (exists)"]
    B --> C["3. _TOOLS/sync_shared.py (exists)"]
    D["3. _DESIGN_SYSTEM/README.md (exists)"] --> C
    C --> E["4. _TOOLS/build_catalog.py e _TOOLS/build_dist.py (exists)"]
```

1. Os 14 arquivos `SKILL.md` (exists) exigem a consulta no primeiro uso, com as instruções
   de sessão em `_SHARED/atualizacoes.md` (new), copiado para references em cada pacote.
   `README.md` e `_TOOLS/README.md` (exists) descrevem o mesmo uso para usuários e mantenedores.
2. `_DESIGN_SYSTEM/scripts/check_updates.py` (exists) recebe o modo adicional definido
   em Landing. A proteção identifica a skill que contém o script, reserva uma tentativa
   por conversa antes de consultar o catálogo e conserva o resultado distinto de falha.
3. `_TOOLS/sync_shared.py` (exists) distribui guia e script para as 14 skills e o título
   atualizado de `_DESIGN_SYSTEM/README.md` (exists) para as 13 que usam o design system.
4. `_TOOLS/build_catalog.py` e `_TOOLS/build_dist.py` (exists) atualizam versões, hashes e
   pacotes locais. O escopo termina em distribuição local verificável.

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Primeiro uso significa a primeira utilização de uma skill na conversa, não cada mensagem, chamada de ferramenta ou etapa interna. |
| stored data | Registro local por sessão e instalação de skill, separado do cache existente do catálogo; sem migração de dados do projeto. |
| readers | As 14 skills e seus usuários recebem a regra; o verificador passa a ler o registro; mantenedores continuam usando fontes canônicas. |

```mermaid
erDiagram
    CONVERSA ||--o{ TENTATIVA_DE_CONSULTA : identifica
    INSTALACAO_DE_SKILL ||--o{ TENTATIVA_DE_CONSULTA : participa
    TENTATIVA_DE_CONSULTA }o--o| CATALOGO_EM_CACHE : consulta
```

New: registro interno de tentativa, por conversa e caminho real da instalação, independente
 da versão instalada e do prazo de validade do cache do catálogo.

## Surface

None - não há API HTTP nova. A CLI existente ganha `--once-per-session` e
`--session-id <host:id>`. Sem o primeiro argumento, o comando manual atual conserva o
comportamento e pode ser usado para repetir uma consulta explicitamente.
No Codex, o modo pode usar `CODEX_THREAD_ID` quando não houver identificador explícito.
No Claude Code, o guia orienta passar a substituição documentada `${CLAUDE_SESSION_ID}`;
não presume que ela exista como variável de ambiente de todo processo.
O novo modo consulta somente a skill que contém o script. O modo manual continua
listando as instalações encontradas, como hoje. Os resultados visíveis de versão não
mudam; uma repetição no novo modo termina com código 0 e saída vazia.
Sem identificador estável, o novo modo informa a limitação, não cria marcador global e
não inventa um ID diferente em cada turno. Esse caso não fornece a garantia mecânica.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Extensão aditiva da CLI distribuída | `--once-per-session`, com `--session-id <host:id>` opcional quando houver `CODEX_THREAD_ID`; chamadas antigas permanecem válidas. | Mudar o comportamento de toda chamada antiga: afetaria consultas manuais e checagens de manutenção. |
| Registro interno versionado de tentativa | Chave SHA-256 do par serializado `[host:id, caminho_real_da_skill]`; conteúdo com `schema_version: 1`, `state` em `started`, `checked` ou `unavailable`, e horário. Fica em diretório de cache do usuário, separado do catálogo e fora da pasta da skill. | Usar PID, ID de turno, marcador único para todas as skills, ou TTL de 24 horas: não representam a primeira utilização de cada skill na conversa. |

O registro é cache descartável, não contrato público de dados. A reserva precisa ser
atômica para evitar duas consultas concorrentes. Falha ou interrupção não pode gerar
um registro que afirme versão confirmada. Não se promete execução exatamente uma vez
sob morte do processo, perda do disco ou ausência de integração com o host.

## Criteria

### S1: Nome atual e primeira consulta por skill e conversa (P1)

**Acceptance Criteria**

1. WHEN o leitor abrir a fonte ou uma das 13 cópias do README THEN o título SHALL identificar `eric_skills`, preservando a indicação de treze skills e a ausência de design system na esteira-eric.
2. WHEN uma das 14 skills for usada pela primeira vez na conversa THEN seu SKILL.md SHALL exigir a consulta antes da tarefa, com link interno para `references/atualizacoes.md`.
3. WHEN o modo `--once-per-session` executar com sessão e instalação ainda sem registro THEN o verificador SHALL reservar uma tentativa para essa combinação e consultar somente a skill que contém o script.
4. WHEN o mesmo modo repetir a mesma sessão e instalação THEN o verificador SHALL encerrar com código 0 e saída vazia, sem consultar o catálogo nem repetir o aviso anterior.
5. WHEN mudar a sessão ou a instalação da skill THEN o verificador SHALL permitir uma nova tentativa para a combinação ainda não registrada.
6. WHEN duas chamadas concorrerem na mesma combinação THEN o verificador SHALL iniciar no máximo uma consulta; compactar ou retomar a mesma conversa com o mesmo identificador não cria combinação nova.
7. IF o catálogo estiver indisponível THEN o verificador SHALL conservar estado `unavailable`, distinto de `checked`, e não alegar que a instalação está atualizada nem repetir tentativas automaticamente para essa combinação.
8. IF o registro de tentativa ficar em `started` por interrupção THEN o sistema SHALL preservar a ausência de confirmação, sem converter esse estado em atualização confirmada; uma nova consulta exige pedido explícito.
9. IF o identificador de sessão estiver ausente ou ainda for um placeholder literal THEN o modo SHALL informar a limitação sem criar marcador compartilhado entre conversas ou inventar uma identidade por turno.
10. WHEN o usuário pedir nova consulta THEN o comando manual sem `--once-per-session` SHALL permitir executá-la, incluindo o `--refresh` existente para ignorar o cache do catálogo.
11. The guia SHALL distinguir tentativa por sessão, resultado da consulta e cache do catálogo de 24 horas; também explicar que consulta não instala atualização e não pressupõe disponibilidade de execução em todo app.
12. WHEN a distribuição for conferida THEN as verificações de sincronização, fontes, catálogo, canais locais e pacotes SHALL encerrar com código 0, incluindo guia e script nos 14 pacotes.
13. The implementação SHALL preservar descriptions, IDs de schemas, fontes metodológicas e comportamento dos entregáveis; nenhuma atualização será instalada automaticamente.

## Proposed copy

Título na fonte do design system:

```markdown
# Sistema visual dos entregáveis de `eric_skills`
```

Instrução de abertura em cada SKILL.md:

```markdown
## Verificação de versão

Antes da primeira tarefa desta skill em cada conversa, execute a verificação de versão
conforme [o guia](references/atualizacoes.md). Reutilize o resultado nas próximas
interações da mesma conversa; não repita a consulta em cada mensagem ou etapa.
```

O guia detalhará o novo modo e o identificador aplicável a cada ambiente. A instrução
é obrigatória no workflow, mas execução imposta pelo host exige integração própria.
Não adicionar hooks de Claude Code ao frontmatter dos pacotes comuns: o validador atual
de distribuição os recusa e esse mecanismo não é compartilhado pelos demais hosts.

## Verification

A investigação preliminar e seus limites estão em `investigation.md`. A implementação
exige testes de comportamento do script: mesma skill repetida; outra skill; outra sessão;
chamadas concorrentes; catálogo indisponível com saída 0; versão nova com `--strict` e
saída 1; marcador interrompido; identificador ausente; caminho com espaços; consulta manual.
Usar catálogo local e diretórios temporários, sem rede nem cache real do usuário.
Não chamar protótipo da proteção de teste aprovado da implementação final.

As verificações de manutenção continuam sendo `sync_shared.py --check`,
`build_sources.py --check`, `build_catalog.py --check`, `check_channels.py --sem-npx`
e `build_dist.py --check`. A cobertura deve conferir todos os 14 membros e os ZIPs.
Um Verifier independente deve revisar as provas e testar três mutações, incluindo
supressão indevida de uma segunda skill e repetição indevida na mesma conversa.
Não há mudança de tela, captura vinculante ou necessidade de regenerar PDF/PPTX.

## Out of scope

| Excluded | Why |
| --- | --- |
| Instalação automática de updates | O pedido é verificar versões no primeiro uso. |
| Hooks globais ou dependência de um plugin próprio | Exigem integração e confiança específicas do host; não acompanham automaticamente um pacote standalone. |
| Prometer execução compulsória em todo app | Markdown não oferece um evento de execução universal; ambientes sem ID e sem execução exigem tratamento explícito. |
| Renomear IDs, originais ou demais ocorrências históricas de my_skills | Somente o título do README foi selecionado. |
| Alterar a contagem de treze para catorze no design system | A esteira-eric continua sem o sistema. |
| Refatorar outros protocolos, gatilhos ou renderizadores | Não é necessário para a consulta por sessão. |
| Bypass de checks, force push ou alteração da proteção de main | A publicação foi autorizada, mas continua sujeita ao PR e aos CIs padrão do repositório. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Frequência | Obrigatória no primeiro uso de cada skill na sessão, sem repetir a cada requisição | Pedido explícito do usuário, transcrito no Scope update. | y |
| Sessão retomada ou compactada | Mesma conversa com o mesmo identificador conserva o registro | Evita repetir em compactação; depende do identificador fornecido pelo host. | n |
| Falha de catálogo ou permissão de execução | Informar a impossibilidade uma vez e permitir a tarefa principal | Compatível com a tolerância atual do script; bloquear o trabalho por indisponibilidade de rede ampliaria o impacto. | n |
| Host sem identificador estável | Instrução de uma vez por conversa, com limitação explícita de garantia mecânica | Não há identidade universal documentada; integração específica é escopo separado. | n |
| Versões dos pacotes | Incremento minor das 14 skills após implementar e verificar | O novo modo é uma capacidade aditiva; confirmar convenção na implementação. | n |

**Open questions:** none - plano e escolhas propostas aprovados pelo usuário em 30/11/2026.

## Differences from the source

None - a correção explícita do usuário substitui a frequência opcional da versão anterior.
Nenhuma referência visual foi fornecida.

## Sources

- Pedido do usuário sobre execução obrigatória no primeiro uso e avaliação dos riscos.
- `investigation.md`: evidências locais, protótipo descartável, riscos e documentação consultada em 30/11/2026.
- `_DESIGN_SYSTEM/scripts/check_updates.py`: cache e códigos de saída atuais.
- `_TOOLS/build_dist.py`: frontmatter aceito; `_TOOLS/sync_shared.py`: distribuição compartilhada.
- `.specs/STATE.md`: decisões existentes preservadas e AD-006 registra a regra aprovada nesta implementação.
- Instrução posterior do usuário autoriza commits, push e merges com CIs padrão; AD-007 preserva essa orientação para este repositório.
