# Piloto comportamental de seis casos

Use o snapshot `937f3243c6fb5f31de378b14c7a8b054dd332980`. A seleção é fixa:
briefing-inovacao, avaliacao-briefing-iqb e relatorio-4d, casos 1 e 2 de cada suíte,
nessa ordem. `pilot.json` registra hashes de suítes, fixtures e conteúdo distribuído.
Não cria outra suíte `evals.json` nem substitui o histórico de triggers.

Prepare um projeto novo por caso com a skill íntegra em `.agents/skills/<nome>` e
apenas as fixtures indicadas pelo caso. O produtor recebe o prompt original e caminhos
dessas fixtures; não recebe expectativas, resposta esperada ou resultados anteriores.
Use ativação nativa `$nome-da-skill`; não use um wrapper que imite a skill.

A execução local usa `codex exec --json`, sandbox workspace-write e conta ChatGPT
existente, sem API key ou nova despesa. Preserve o modelo/configuração escolhido pelo
usuário e registre a versão real do CLI. Configure timeout de 300 segundos por caso;
pare no primeiro erro técnico e não repita. São no máximo seis execuções, sequenciais;
chamadas internas e consumo reportado pelo host são registrados à parte. Os logs brutos
e a autenticação temporária ficam fora do Git; nunca publique cópia de auth.json.

Um exit 0 sem evidência da skill nativa não é caso concluído válido. Caso indisponível
recebe technical_error; os seguintes recebem not_run. Nenhum recebe acerto comportamental.

Após a coleta, um avaliador diferente do produtor julga cada expectativa original como
pass/fail/unassessable, com trechos ou localizadores da saída/trilha. Verifique o cálculo
real no IQB e a contradição 95/100 no caso 4D; alegação de cálculo não substitui execução.
Falta de evidência dá unassessable, sem aumentar acertos. Mostre contagens separadas de
execução e julgamento, sem extrapolar para outras skills/modelos/hosts ou afirmar antes/depois.

```bash
python3 _EVALS/piloto-comportamental/verificar_registros.py _EVALS/piloto-comportamental/registro.json
```

O comando confere integridade, não a veracidade dos julgamentos. Expectativas e notas
continuam disponíveis ao revisor, fora do contexto do produtor. Os resultados são uma
linha de base; correções identificadas precisam de recorte próprio, sem mudar as regras
no meio da coleta. Claude Code fica para rodada posterior.

Referência consultada: [orquestração oficial de exec/resume](https://github.com/openai/codex/blob/main/sdk/typescript/src/exec.ts).
Flags conferidas também no `codex exec --help` instalado.
