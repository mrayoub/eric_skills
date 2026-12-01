# Resultado do piloto de primeiro uso

**Comportamento validado:** não. A integridade do registro é verificável; os aplicativos
não passaram nos cenários de frequência por falta de pré-condições observáveis.

| Host | pass | fail | blocked | Solicitações deste piloto |
| --- | --- | --- | --- | --- |
| Codex | 0 | 0 | 7 | 0 |
| Claude Code | 0 | 0 | 7 | 0 |

O Codex carregou a skill e chamou o helper em execução suplementar do piloto
comportamental, mas o registro de sessão retornou PermissionError no sandbox isolado.
Isso sustenta a limitação de preparo, não a frequência de consulta. O Claude Code não
está autenticado. Os detalhes sanitizados estão em preflight.txt e registro.json.
Não foi alterado o pacote, cache existente, conta, hook ou ambiente global para contornar
os bloqueios; não houve chamada paga nem retry. Os sete cenários por host estão
explicitamente registrados como bloqueados e continuam sem evidência comportamental.

Uma rodada futura requer ambiente isolado em que o cache do host seja gravável e
consultas do helper sejam observáveis; Claude exige autenticação já disponível.
Não se recomenda adicionar hooks globais somente para fazer este piloto passar.
