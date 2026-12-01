# Piloto nativo do primeiro uso

Snapshot: `937f3243c6fb5f31de378b14c7a8b054dd332980`, anterior às correções desta rodada.
Skills: esteira-eric e briefing-inovacao, instaladas por pacote íntegro em projeto
isolado, via mecanismo nativo do host. Não inclua o comando do helper nem o resultado
esperado no prompt ao agente. Os testes que chamam o helper diretamente não provam
ativação nativa.

Execute sequencialmente, em cada host, no máximo oito solicitações de tarefa:

1. `first`: primeira tarefa com esteira-eric em conversa nova.
2. `repeat`: outra tarefa da esteira-eric na mesma conversa.
3. `other_skill`: briefing-inovacao na mesma conversa.
4. `new_conversation`: esteira-eric em outra conversa.
5. `compact`: compactar mantendo a identidade e pedir outra tarefa da mesma skill.
6. `resume`: encerrar, retomar a mesma conversa e pedir outra tarefa da mesma skill.
7. `offline`: em ambiente de rede isolado, primeira tarefa e outra interação (duas
   solicitações), verificando falha verdadeira e ausência de retry automático.

Registre versão/modelo, configuração, hashes das duas skills, identidade estável
pseudonimizada e sequência de mensagens. Diferencie ativação, execução do helper e
leitura do catálogo (cache de catálogo também é leitura). Silêncio não prova ausência
de consulta. Se a trilha não expuser esse dado, classifique `blocked`, não `pass`.

Pare no primeiro erro técnico de autenticação, limite, timeout ou perda de trilha.
Não altere contas, hooks, skills nem cache existente para produzir o resultado.
Se a configuração do host não permitir isolar a escrita dos marcadores sem alterar
o pacote ou o ambiente global, registre essa limitação em vez de ampliar permissões.
Um bloqueio de precondição pode ser documentado sem consumir chamadas de modelo.

Dados brutos ficam fora do Git. Publique apenas evidências fictícias, revisadas,
sem credenciais ou identificadores pessoais. Cada cenário recebe pass/fail/blocked;
bloqueado exige motivo técnico e referência local não vazia. Aprovação da integridade
do registro não significa aprovação do comportamento do host.

```bash
python3 _EVALS/primeiro-uso/verificar_registros.py _EVALS/primeiro-uso/registro.json
```

Documentação consultada: [código oficial de descoberta de skills Codex](https://github.com/openai/codex/blob/main/codex-rs/exec-server/src/discoverV2/capability_locations.rs),
[CLI Claude Code](https://code.claude.com/docs/en/cli-reference),
[retomada de sessões Claude Code](https://code.claude.com/docs/en/sessions).
Os comandos disponíveis também foram conferidos nos `--help` das instalações locais.
