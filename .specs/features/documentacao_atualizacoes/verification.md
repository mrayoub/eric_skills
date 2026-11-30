# documentacao_atualizacoes verification

**Verdict**: FAIL na revisão original de `1cff5e4`; ambos os achados foram encerrados pelo autor nas linhas abaixo.
**Mutations**: 3 - probed C5, C4, C9; all killed
**Proofs**: `proofs.md` at 1cff5e4; independent `check_proofs.py --mutations` run at the same HEAD: 30 pass, 0 fail, 3 killed, 0 not (exit 0)
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| F1 - Registro JSON com `state` array ou objeto encerra a consulta com exceção, em vez da limitação explícita de C14. | `_DESIGN_SYSTEM/scripts/check_updates.py:143` aplica pertencimento a `ATTEMPT_STATES` antes de validar o tipo; `TypeError` não está no tratamento da linha 149. No segundo exemplo próprio, o registro `{"schema_version":1,"state":["checked"],"updated_at":0}` produziu `TypeError: unhashable type: 'list'`, sem consulta ao catálogo. A CLI deixa de retornar 0 com mensagem de limitação; a exceção reaparece em todo uso da combinação. O teste C14 em `_TESTS/test_session_updates.py:201` corrompe somente a sintaxe JSON e não cobre esse registro JSON válido com estado inválido. | Validar o tipo do estado antes de consultar o conjunto e preservar o tratamento de limitação, sem alterar o registro ou consultar o catálogo. Acrescentar arrays e objetos de estado aos casos inválidos de C14, afirmando retorno 0, aviso explícito, registro preservado e zero leituras do catálogo. | `eba0201` · C19: tipos inválidos sem exceção, com registro preservado e zero consultas. |
| F2 - A prova C7 não comprova a prevalência da identidade explícita sobre `CODEX_THREAD_ID`. | `_TESTS/test_session_updates.py:105` prova apenas que um explícito diferente cria outro registro. Um erro que concatene o ID explícito com o fallback continua passando nesse teste. Confirmei por substituição apenas em memória de `session_identity`: `original(f"{explicit}:{os.environ.get('CODEX_THREAD_ID', '')}" if explicit is not None else None)`. A prova C7 permaneceu verde, enquanto duas chamadas com `session='claude:fixed'` e fallback `thread-X` / `thread-Y` fizeram duas consultas e criaram dois registros. O código atual está correto nesse ponto; a assertion permite a regressão. | Repetir o mesmo ID explícito com outro `CODEX_THREAD_ID`, afirmar saída `(0, "")`, nenhuma consulta adicional e a mesma quantidade/chave de registros. | `eba0201` · C20: mesmo explícito e fallback diferente, sem consulta adicional e com um registro. |

## Resolution

O autor corrigiu F1 e acrescentou a prova C20 de F2 no commit `eba0201`. A nova execução de
`check_proofs.py --mutations` nesse HEAD terminou com árvore limpa, 32 provas verdes e
3 mutações mortas. O relatório independente acima permanece como registro da revisão;
o fechamento é demonstrado pelas colunas Closed e pelo `proofs.md` regenerado no HEAD.

## Mutations injected

| Mutation | Location | Killed |
| --- | --- | --- |
| C5 - suprimir indevidamente a segunda skill, removendo o caminho real da chave | `_DESIGN_SYSTEM/scripts/check_updates.py:129` | yes |
| C4 - repetir consulta na mesma conversa e instalação, reutilizando a reserva existente para consultar novamente | `_DESIGN_SYSTEM/scripts/check_updates.py:145` | yes |
| C9 - confirmar catálogo indisponível como checked | `_DESIGN_SYSTEM/scripts/check_updates.py:258` | yes |

Specs completas e provas mais estreitas em `mutations.json`. O mutator executou cada prova verde antes da injeção e restaurou os bytes das fontes após cada mutação. O diff da fonte voltou a vazio e o journal foi removido.

## Own examples

1. **Alias simbólico da mesma instalação real.** Em diretório descartável sob `/private/tmp`, instalei um pacote mínimo com nome `workshop-4d`, catálogo local correspondente e cache temporário. A primeira chamada com `verify:own-example` retornou `(0, 'workshop-4d: atualizada (1.0.0)\n')`; a chamada por symlink da mesma instalação retornou `(0, '')`, com somente um registro. PASS: a identidade usa o caminho real, sem reabrir a combinação pelo alias.
2. **Estado de registro com array, em JSON válido.** No mesmo ambiente, substituí o registro por `{"schema_version":1,"state":["checked"],"updated_at":0}`. A próxima chamada lançou `TypeError: unhashable type: 'list'`; a contagem de leituras do catálogo foi zero. FAIL: F1.

Reprodução mínima do segundo exemplo, após importar `_DESIGN_SYSTEM/scripts/check_updates.py` como `checker`; todos os caminhos ficam no diretório temporário:

```python
with tempfile.TemporaryDirectory(dir="/private/tmp") as temp:
    root = Path(temp)
    checker.CACHE = root / "cache" / "catalog.json"
    marker = checker.reserve_attempt("verify:corrupt", root / "workshop-4d")
    marker.write_text(json.dumps({"schema_version": 1, "state": ["checked"], "updated_at": 0}))
    checker.reserve_attempt("verify:corrupt", root / "workshop-4d")
    # HEAD 1cff5e4: TypeError em check_updates.py:143
```

## Review scope and execution

Li `plan.md`, `checks.md` sem a seção Handoff e as 30 provas; revisei o diff `b47627e..1cff5e4`, a fonte canônica, o guia, as 14 instruções e as assertions dos testes nomeados. Os modos manual e por sessão são aditivos; a chave inclui sessão e caminho real, a reserva é exclusiva e a finalização é atômica. As provas abrangem os 14 ZIPs isolados e a distribuição reproduzível; o diff preserva descriptions, schemas, fontes metodológicas e renderizadores. O título e as 13 cópias preservam a exceção da esteira-eric. Nenhuma captura visual é vinculante.

O agregador com mutações rodou com `PATH=/private/tmp/eric-first-use-venv/bin:$PATH` e `PYTHONDONTWRITEBYTECODE=1`. A primeira tentativa no sandbox não conseguiu criar o journal em `.git`; o agregador omitiu o erro do mutator e mostrou zero mutações. Esse resultado não foi aceito. A segunda execução, fora do sandbox, produziu explicitamente as três linhas `yes` acima. O arquivo `proofs.md`, que o agregador regrava, foi preservado e restaurado para respeitar a autorização de escritas persistentes apenas neste relatório e em `mutations.json`.

Não houve acesso à rede, cache real do usuário, instalação, correção, commit ou push. Os exemplos temporários foram removidos; a sondagem de assertion C7 ocorreu apenas em memória.
