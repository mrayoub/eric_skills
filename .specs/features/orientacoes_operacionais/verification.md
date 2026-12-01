# Orientações operacionais verification

**Verdict**: FAIL
**Mutations**: 3 - probed C1, C2, C4 (mapa título→section_key, destino do blueprint 3E, âncora do link SKILL.md→mapa)
**Proofs**: `proofs.md` at f2e1236
**Verifier**: independent sub-agent (author != verifier)

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| C1/AC3 só parcialmente atendido: o cabeçalho dos blueprints ficou condicional, mas as "Notas de implementacao" ainda mandam, sem condição, criar o board por ferramentas MCP de nome específico, cuja existência não foi verificada. O mesmo arquivo passa a dizer duas coisas diferentes, e o walk de C1 não percebeu isso. | `workshop-3e/references/mural-board-3e-template.md:178-182` e `workshop-4d/references/mural-board-4d-template.md:201-204`: "O board deve ser criado via `mcp.mural.write.create_board`...", "devem ser criadas via `mcp.mural.write.create_section`" | Condicionar as notas ("Se houver ferramenta Mural disponível e autorizada...") ou tirar os identificadores de ferramenta, mantendo a alternativa manual/conversacional como caminho normal || 5b91c49 - C5 (`_TESTS/test_operational_guidance.py`); notas Mural condicionadas |
| O mapa título→section_key e os quatro destinos não têm prova que os fixe: as duas mutações semânticas só morreram porque qualquer byte alterado deixa o pacote desatualizado. Se a chave errada fosse reconstruída com bump coerente, todos os proofs passariam. | mutações `alignment_opportunity -> alignment_opportunities` e `relatorio-3e -> compile_3e_report` foram mortas apenas por `test_checked_in_packages_are_current`; C2 e C1 são walks | Criar um teste que compare os três pares de `estrutura-e-adaptacao.md` com `response-sections.json["innovation_scorecard"]` e com os `const` do schema, e que garanta que os blueprints citam `workshop-*`/`relatorio-*` e não `facilitate_*`/`compile_*` || 5b91c49 - C5 (`_TESTS/test_operational_guidance.py`); notas Mural condicionadas |
| O link do SKILL.md para o mapa pode perder a âncora sem que nada falhe: `check_links` só confere o arquivo e ignora o `#fragmento`. | mutação `#títulos-e-chaves-do-conteúdo-canônico -> #secao-inexistente` não morta por `check_channels.check_links(Path('scorecard-inovacao'))` | Validar o fragmento contra os slugs dos títulos do arquivo de destino em `check_links`, ou cobrir o link no teste do item anterior || 5b91c49 - C5 (`_TESTS/test_operational_guidance.py`); notas Mural condicionadas |

## Walked independently

- **C1**: `workshop-3e`, `workshop-4d`, `relatorio-3e` e `relatorio-4d` existem como pastas de skill e correspondem aos nomes atuais. Os quatro nomes antigos aparecem agora só em `plan.md`. Os originais RC6 (`*-playbook-original-rc6.md`) não citam esses nomes e não mudaram. O texto condicional está nas linhas 16 (3E) e 18 (4D). As notas de implementação continuam sem condição (finding 1).
- **C2**: os três pares batem exatamente com `scorecard-inovacao/assets/design-system/response-sections.json` (`['alignment_opportunity','risk_reduction','next_gate']`) e com os `const` de `contracts/innovation-scorecard.schema.json`. Os títulos batem com os H2 de `assets/scorecard-projeto.md`. O link no SKILL.md aparece no passo do JSON canônico, antes de `render.py`, e a âncora resolve no slug do GitHub. Fica explícito que as seções auxiliares não criam novas chaves. Observação sem bloqueio: o schema também exige `data.text` não vazio, e o mapa cita só `section_key`.
- **C3**: o commit `7863608` muda 5 arquivos. `git diff f50ed02..HEAD -- scorecard-inovacao workshop-3e workshop-4d` não mexe em schema do scorecard, `response-sections.json`, `official-methods.json`, escala, rubrica, IDs nem originais RC6. As outras alterações nessas pastas (`apurar_votos.py`, `check_experiment_bundle.py`, `render.py`, validators e `experiment-plan.schema.json`) vêm de outras features, via `sync_shared`. O `fontes.md` só atualizou o hash da referência editada.
- **AC9 / versão**: o scorecard foi de `1.2.1` para `1.3.0`, um minor e não o patch que o plano supunha. A causa são os scripts compartilhados de outras features, não esta edição, então não há bump artificial. Fica só como observação.

## Mutations injected

| Mutation | Location | Killed |
| --- | --- | --- |
| mapa: alignment_opportunity -> alignment_opportunities | `scorecard-inovacao/references/estrutura-e-adaptacao.md:58` | yes (apenas por pacote desatualizado) |
| blueprint 3E: relatorio-3e -> compile_3e_report | `workshop-3e/references/mural-board-3e-template.md:162` | yes (apenas por pacote desatualizado) |
| SKILL.md: âncora do mapa -> #secao-inexistente (link checker) | `scorecard-inovacao/SKILL.md:85` | no |
