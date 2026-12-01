# Piloto primeiro uso verification

**Verdict**: FAIL
**Mutations**: 3 - probed C1, C3, C4 (`_EVALS/pilot_records.py`, `validate_first_use`); 1 killed, 2 not
**Proofs**: `proofs.md` at 438eda1
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Tirar `resume` do conjunto que exige zero leituras do catálogo não derruba nenhum teste; a regra de AC 7 não tem prova | mutação `resume deixa de exigir zero leituras do catálogo` não morta; `test_first_use_evidence` só monta `pass` no cenário `first` | adicionar caso `pass` em `resume` (e `repeat`, `compact`) com `catalog_reads=1` e afirmar que é rejeitado | 7e8e8e9 |
| Remover a exigência de `native_activation is True` num `pass` não derruba nenhum teste (AC 2). Além disso, nos cenários `repeat`, `compact` e `resume` dos dois hosts o registro declara `native_activation: true` sem linha de ativação na evidência | mutação `pass deixa de exigir ativação nativa` não morta; `evidencias/claude-repeat.txt`, `codex-resume.txt` etc. só mostram `init`/`thread` e a resposta | teste com `pass` completo e `native_activation=False` que deve falhar; no registro, marcar a ativação desses cenários como não observada ou citar a linha que a mostra | 7e8e8e9 |
| AC 1 não é cumprido: o Claude Code rodou `briefing-inovacao` 1.3.0 (`2eafcfb8…`, hash do `catalog.json` de HEAD), não a 1.2.1 do snapshot `937f324` (`cc7de247…`), e a partir da instalação de usuário (`~/.claude/skills`), não de projeto isolado como pedem o Shape (passo 3) e o `roteiro.md`. O validador aceita qualquer hash hexadecimal, e `resultados.md` abre com "comportamento conforme AD-006 nos sete cenários" sem ressalva; a divergência só aparece em Limites | `registro.json` hosts[1].package_hashes; `git show 937f324:catalog.json`; exemplo próprio 1: hashes arbitrários e diferentes entre os hosts → `validate_first_use` retorna `[]` | conferir `package_hashes` com o `catalog.json` de `snapshot_sha` no validador; recoletar `other_skill` do Claude com o pacote do snapshot em projeto isolado, ou rebaixar esse cenário e qualificar o título de `resultados.md` | 7e8e8e9 |
| A identidade da conversa não é sustentada pela evidência do Codex: todas as trilhas dizem `[thread] started/resumed`, sem pseudônimo, então nada no arquivo distingue `new_conversation` (conv-11df9dd4) de `repeat`/`resume` (conv-4380ba99). O validador também aceita `new_conversation` com a mesma sessão de `first` (Landing: identidade que distinga retomada de nova conversa; AC 5, 7) | `evidencias/codex-*.txt` linha 4; exemplo próprio 2: `new_conversation.session = first.session` → `[]` | gravar o pseudônimo estável da thread em cada trilha; no validador, exigir sessão diferente em `new_conversation` e igual à de `first` em `repeat`/`resume` | 7e8e8e9 |
| `catalog_reads` mistura tentativa e leitura real (AC 10): no `offline` do Claude a conexão foi recusada, mas o registro conta `catalog_reads: 1`, e o validador obriga `1` para qualquer `pass` em `offline`, então um registro correto ("zero leituras reais, uma tentativa") não pode passar | `evidencias/claude-offline.txt` (`Connection refused`, marcador `unavailable`); `pilot_records.py` `expected = ... else 1` | separar `catalog_attempts` de `catalog_reads` e definir para `offline` tentativa 1, leitura 0 | 7e8e8e9 |
| Evidência publicada com caminho local do usuário: o layout de diretórios da máquina aparece numa saída de ferramenta (sem nome de usuário, mas com a estrutura pessoal de pastas) | `evidencias/claude-first.txt:8` - `grep in '~/Desktop/workspaces/eric_skills/esteira-eric/SKILL.md'` | substituir por `<repo>/esteira-eric/SKILL.md`, como já foi feito com `<tmp>` | 7e8e8e9 |

## Walk C2 e C5 (independente)

- **Status x evidência.** Os 14 status batem com as trilhas: Claude `first` mostra uma execução do helper (as duas recusas do harness não rodaram) e criação de `catalog.json` no cache; `other_skill` e `new_conversation` mostram o helper e marcador `checked` (catálogo do cache); `repeat`, `compact` (com `compact_boundary`) e `resume` não têm linha de helper e a contagem do cache não muda; `offline` mostra aviso verdadeiro, marcador `unavailable`, continuidade e nenhum retry em `offline_2`. Codex `first`, `other_skill`, `new_conversation` e `offline` falham pela mesma `PermissionError` antes do catálogo (aviso ao usuário em 2 de 4, como diz `resultados.md`); `repeat` e `resume` sem helper; `compact` bloqueado com motivo técnico, sem consumir solicitação. Contagens de solicitações (7 e 8) conferem com `cenarios.json`.
- **Ressalvas que não chegam a achado.** No Codex o marcador nunca foi gravado, então o `pass` de `repeat`/`resume` mostra que o modelo não repetiu a consulta, não que o mecanismo `--once-per-session` funcionou. No Claude headless, `repeat` e `resume` usam o mesmo `--resume`; `resultados.md` declara isso em Limites. O `offline` do Codex como `fail` é defensável (o aviso de AC 8 faltou), mas a indisponibilidade em si não foi exercitada, como o próprio registro diz.
- **Conclusões.** Fora do título do Claude (achado 3), `resultados.md` se limita ao que as trilhas mostram, separa integridade de aprovação e manda o achado do Codex para plano próprio sem alterar skills.
- **Dados pessoais.** Nenhum nome, e-mail, `/Users/…`, UUID bruto ou token nos arquivos publicados (`GITHUB_TOKEN` aparece só como nome de variável numa mensagem do helper). Os pseudônimos `conv-xxxxxxxx` não correspondem a prefixos de transcrições locais em `~/.claude/projects` nem em `~/.codex/sessions`. Única exceção: o caminho do achado 6. A restauração do cache com o mesmo hash é declarada em `preflight.txt`, sem como conferir agora.

## Own examples

1. Hashes `0…0`/`1…1` e `2…2`/`3…3` nos dois hosts, resto do registro real → aceito (achado 3).
2. `new_conversation` do Claude com a mesma sessão de `first` → aceito (achado 4). Também aceito: `task_requests=0` num host com sete cenários `pass`, incoerência menor da mesma natureza.

Arquivos descartáveis em `/private/tmp/claude-945238751/-Users-mayoub-Desktop-workspaces-eric-skills/f3ed7d98-309b-4f1b-a34c-9c5cfd047c60/scratchpad/verify-p1/`.
