# Consistencia cards verification

**Verdict**: FAIL
**Mutations**: 3 - probed C4, C2/C3 (lacuna x contradição), C6
**Proofs**: `proofs.md` at f2e1236
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Referência resolvida em documento que não é Test Card pode virar lacuna (`incomplete`, exit 0 em conjunto aberto) sem que nenhum teste falhe; o plano diz que só referências resolvidas no tipo correto são conferidas | mutação `C2/C3 referência resolvida em tipo errado vira lacuna (incomplete) em vez de contradição` não morta (`check_experiment_bundle.py:110`); nenhum teste cobre o código `target_type` (exemplo próprio: LC com `test_card_id=EP-01` apontando para um plano retorna `invalid`, exit 1 em HEAD, mas sem prova) | teste com LC apontando para o par ID/versão de um plano no conjunto, afirmando `status == 'invalid'`, exit 1 e finding `target_type` || 5b91c49 - C2/C6 e `test_target_type` em `_TESTS/test_experiment_bundle.py` |
| C6 não prova que cópias com o mesmo conteúdo JSON em outra ordem de chaves contam uma vez; a comparação poderia ficar sensível à ordem e o teste continua verde | mutação `C6 cópia com chaves em outra ordem passa a ser conflito` não morta (`check_experiment_bundle.py:69`); `test_conflicts` usa `copy.deepcopy` serializado da mesma forma (`_TESTS/test_experiment_bundle.py:76`) | acrescentar cópia do TC com chaves em ordem inversa e indentação diferente, afirmando `consistent`, exit 0 e um único documento || 5b91c49 - C2/C6 e `test_target_type` em `_TESTS/test_experiment_bundle.py` |
| C6 afirma só `invalid` para o conflito, não que o motivo é conflito de identidade; qualquer outro finding bloqueante satisfaria a asserção | `_TESTS/test_experiment_bundle.py:84` - `(code,out['status'])==(1,'invalid')` | afirmar também um finding `identity_conflict` com `target_id == 'TC-01'` e `target_version == '1'` || 5b91c49 - C2/C6 e `test_target_type` em `_TESTS/test_experiment_bundle.py` |
| C2 não fixa o tipo do finding nem a redação que evita afirmar inexistência; o critério exige "sem afirmar que o TC inexiste" | `_TESTS/test_experiment_bundle.py:50-51` confere só `target_id`/`target_version` de `findings[0]` | afirmar `code == 'unresolved_reference'`, o `source_file`/`path` de origem e que a mensagem não diz que o documento inexiste || 5b91c49 - C2/C6 e `test_target_type` em `_TESTS/test_experiment_bundle.py` |

Notas sem finding:

- Exemplos próprios em HEAD (fora do repositório): cópia do TC com chaves invertidas e `indent=4` resultou em `consistent`, exit 0; LC pedindo TC-01 v2 com v1 e v3 presentes resultou em `incomplete` com `available_versions ['1','3']`; LC com `test_card_id` igual ao próprio ID e outra versão resultou em `self_reference`; sequência A, B (diferente), A do mesmo par resultou em `identity_conflict`; plano com `test_card_refs: []` em `--closed` resultou em `consistent`. As regras se sustentam; a lacuna está nas provas.
- Plano legado com `--closed` e inventário completo retorna exit 1 (`refs_not_declared`). Coerente com a Surface ("incompleto fechado" = 1) e com o AC 9, mas o operador pode ler como falha; vale explicitar na documentação compartilhada.
- C13 prova exit 2 e que o arquivo de entrada não muda; "sem rede e sem varrer pasta pessoal" fica só pela leitura do código (que de fato não importa rede nem lista diretórios).
- Mutação de resolução por versão (C4) foi morta por `test_wrong_version`.
