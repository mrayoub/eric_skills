# Verificação independente do primeiro uso no Codex

**Verdict**: FAIL
**Mutations**: 3 - C3 e C4 detectadas, C6 sobreviveu
**Proofs**: `proofs.md` em `c549c75`
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| C4 permite duas consultas na retomada se o diretório temporário efetivo mudar. | Dois processos reais usaram a mesma instalação de `workshop-4d`, o mesmo `HOME` isolado e a mesma identidade `codex:resume-under-another-valid-tmpdir`. Somente `TMPDIR` mudou de `temp-A` para `temp-B`. Ambos retornaram 0 e imprimiram `workshop-4d: atualizada (1.4.1)`. O marcador inicial ainda existia e o mesmo nome de arquivo apareceu nos dois diretórios com estado `checked`. A seleção da raiz depende de `tempfile.gettempdir()` em `_DESIGN_SYSTEM/scripts/check_updates.py:143`. A prova de retomada reutiliza o mesmo ambiente em `_TESTS/test_session_updates.py`. | Escolher uma raiz de registros estável por conta, segura e gravável no sandbox Codex. Exercitar a retomada em processos distintos com `TMPDIR` válido diferente e exigir uma única consulta. | 663756b - C4 |
| C5 trata um arquivo legado de zero bytes como marcador v1 válido. | Criei o arquivo de zero bytes no caminho legado da identidade nova `codex:blank-legacy`, mantendo o catálogo válido e o diretório temporário gravável. A chamada retornou `(0, "", "")` e nenhum marcador novo apareceu. A validação genérica aceita conteúdo vazio em `_DESIGN_SYSTEM/scripts/check_updates.py:133`, inclusive na sondagem do legado na linha 167. O teste legado exercita três estados JSON válidos. | Exigir um registro v1 válido na sondagem do legado. Preservar o tratamento da reserva recém-criada por um processo concorrente e acrescentar prova do arquivo legado vazio. | 663756b - C5 |
| C6 não prova que o diretório de sessão é privativo. | A mutação `0o077 → 0o033` deixa a leitura para grupo e outros passar. O teste `test_codex_rejects_unusable_session_directory` continuou verde. Ele exercita acesso negado, link simbólico e proprietário diferente. | Em POSIX, criar um diretório de sessão próprio com modo `0740` e verificar saída 0, aviso de versão sem confirmação, nenhuma consulta e nenhum arquivo novo. | 663756b - C6 |

Na repetição em clone isolado, `check_proofs.py --mutations` aprovou 16 de 17 provas e executou as três mutações. A conferência de distribuição via `npx` encontrou `ENOTFOUND` no sandbox. A prova registrada pela autoria para `c549c75` inclui essa conferência aprovada.
