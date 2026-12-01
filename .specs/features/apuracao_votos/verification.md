# Apuracao_votos verification

**Verdict**: FAIL
**Mutations**: 3 - probed C2, C3, C11
**Proofs**: `proofs.md` at f2e1236
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Saldo sem registro pode virar abstenção em `unused_credits` e nenhum teste falha; o "sem criar abstenção" do C3 não é conferido na saída | mutação `unexplained += balance` -> `unexplained += balance; unused[unit] += balance` (`apurar_votos.py:123`) não morta; `test_voting.py:59-60` só confere status, inexplicado, alocados e que a entrada não mudou | em `test_unexplained`, afirmar `unused_credits == 0` (e `available_credits == 100`) na saída || 5b91c49 - C3/C11/C6 em `_TESTS/test_voting.py` |
| A recusa de `headers` na tabela vinculada não tem prova própria: o caso `headers` do teste também troca o rótulo da linha, que já falha por outro motivo | mutação que remove `or 'headers' in data` (`apurar_votos.py:193`) não morta; `test_voting.py:145` - `t['headers']=['Oculto'];t['rows'][0][0]='B'` | no caso `headers`, manter a linha correta (`['A',20]`) e afirmar que o erro aparece || 5b91c49 - C3/C11/C6 em `_TESTS/test_voting.py` |
| C6 exige "o caminho do conflito" também para IDs duplicados, mas o teste só confere o caminho nas alocações com ID desconhecido | `test_voting.py:79-81` afirma apenas `status == 'invalid'` para `eligible`/`options` duplicados; o código produz `eligible[1].id` (exemplo próprio), mas nada o prende | afirmar que algum `finding.path` termina em `[1].id` nos dois casos de duplicidade || 5b91c49 - C3/C11/C6 em `_TESTS/test_voting.py` |
