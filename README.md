# Skills de inovação da GEIN-CCEE

Catorze skills no padrão aberto [Agent Skills](https://agentskills.io/specification) para a Esteira
Robusta de Inovação Colaborativa (ERIC) da CCEE: briefing, avaliação IQB, potencial, workshops e
relatórios 4D, 3E e 5C, experimentação, scorecard, relatório final e o Cadastro de Demanda Tecnológica (CDT) para a Tecnologia, mais a `esteira-eric`, porta de entrada
que diagnostica a etapa do projeto e indica a próxima skill. Pedidos diretos (por exemplo, "faça o relatório 4D")
continuam indo direto para a skill específica. Funcionam no Claude (app e
Claude Code), no ChatGPT/Codex e em outras ferramentas compatíveis.

Todas as skills seguem o mesmo [guia de escrita](_SHARED/guia-de-escrita.md), copiado para a pasta `references/`
de cada uma, com os sinais de texto gerado em série e como evitá-los.

Na `briefing-inovacao`, as entregas são **Entrevista Inicial de sete campos**,
**Briefing** de uma página e **Perguntas para fechar lacunas**. A skill
`avaliacao-briefing-iqb` identifica qual desses documentos está avaliando.

Cada skill tem versão própria (`metadata.version` no `SKILL.md`) e é atualizada de forma independente.
O [`catalog.json`](catalog.json) registra a versão publicada de cada uma.

Os relatórios 4D, 3E e 5C oferecem **Relatório oficial** e **Apresentação oficial** como padrão, com receita comum,
fontes e tom analítico. O playbook orienta cada método, com aplicações adaptadas e pocket documentadas por sessão.
Os modelos anteriores continuam disponíveis como **Relatório depreciado** e **Apresentação depreciada**.
Veja os seis modelos em [`_SAMPLES_ENTREGAVEIS`](./_SAMPLES_ENTREGAVEIS/README.md) e na galeria local.

## 1. Instalar com `npx skills` (Claude Code, Codex, Cursor, Copilot e outras)

```bash
npx skills add mrayoub/eric_skills --all                 # as 14 skills em todas as ferramentas detectadas
npx skills add mrayoub/eric_skills --skill relatorio-4d  # só uma skill
npx skills add mrayoub/eric_skills --all -g              # instalação global (todos os projetos)
npx skills add mrayoub/eric_skills --skill relatorio-4d -a claude-code codex  # ferramentas específicas
npx skills update                                        # atualiza só as skills que mudaram
```

Enquanto o repositório for privado, é preciso ter acesso a ele no GitHub, com credencial configurada no `git`.

## 2. Instalar pelo arquivo `.skill`

<!-- Fontes: https://support.claude.com/en/articles/12512180-use-skills-in-claude (consultado em 2026-10-09);
     https://learn.chatgpt.com/docs/build-skills (pasta $HOME/.agents/skills do Codex). -->

Baixe diretamente em [`_SKILLS_PRONTAS/`](_SKILLS_PRONTAS/) no repositório ou na Release
[`pacotes`](https://github.com/mrayoub/eric_skills/releases/tag/pacotes), que tem a versão
mais recente das 14 skills (mais `catalog.json` e `SHA256SUMS`); cada versão também tem sua própria Release
(`<skill>-v<versão>`). `python3 _TOOLS/build_dist.py` atualiza a pasta versionada e
`python3 _TOOLS/build_dist.py --check` confirma que ela corresponde às fontes. Cada `.skill`
é um ZIP com a pasta da skill na raiz.

- **Claude.ai ou app do Claude:** Customize → Skills → *Upload a skill*. Se a interface não aceitar a
  extensão `.skill`, renomeie uma cópia para `.zip`. Envie o pacote completo nesse fluxo: anexar o
  arquivo a uma conversa para análise não comprova sua instalação. Ao atualizar, preserve também
  `references/`, `scripts/` e `assets/`; salvar somente o `SKILL.md` deixa dependências ausentes.
- **ChatGPT:** envie o mesmo arquivo pelo fluxo de instalação de skills.
- **Claude Code (manual):** descompacte em `~/.claude/skills/`.
- **Codex (manual):** descompacte em `~/.agents/skills/`.

## 3. Clonar o repositório (mantenedores)

Clone o repositório e crie links simbólicos de cada pasta de skill em `~/.claude/skills/` e
`~/.agents/skills/`. Um `git pull` atualiza todas as instalações.

## 4. Verificar atualizações

As skills exigem uma tentativa de consulta no primeiro uso de cada uma por conversa.
No Codex local, o verificador usa a identidade da conversa recebida do aplicativo:

```bash
python3 "<pasta-da-skill>/scripts/check_updates.py" --once-per-session
```

As próximas interações reutilizam a tentativa, inclusive quando o catálogo ficou indisponível.
Veja [o guia distribuído em cada pacote](_SHARED/atualizacoes.md) para Claude Code,
limitações de outros ambientes e consulta manual. Para consultar novamente por pedido do usuário:

```bash
python3 <pasta-da-skill>/scripts/check_updates.py
```

O modo manual lista cada skill como `atualizada`, `instalada X; disponível Y` ou `alterada localmente`.
Não instala atualizações; pode gravar catálogo e tentativas no cache local. Com o repositório privado,
defina `GITHUB_TOKEN` para ler o catálogo.

## 5. Publicar uma nova versão (mantenedores)

1. Edite a skill ou a fonte compartilhada (`_DESIGN_SYSTEM/`, `_SHARED/`, `_ERIC_CONTEXT/`).
2. `python3 _TOOLS/sync_shared.py` e `python3 _TOOLS/build_sources.py`.
3. `python3 _TOOLS/build_catalog.py --bump` sobe a versão das skills cujo conteúdo mudou (`--bump minor` ou `major` quando couber).
4. Rode `python3 _TOOLS/build_dist.py` e inclua `_SKILLS_PRONTAS/` no commit.
5. Rode os testes e abra um pull request. A CI recusa conteúdo de skill alterado sem `--bump`, confere os três
   canais (`python3 _TOOLS/check_channels.py`) e compara os pacotes versionados. Depois do merge,
   a CI publica as Releases das versões novas.

Uma mudança no design system altera o pacote das 13 skills e, portanto, a versão de todas.

## Preferências do usuário

Cada skill aceita ajustes de comportamento do próprio usuário, guardados só na máquina dele e nunca enviados para
outro lugar. Quando você pede uma mudança permanente ("sempre", "nunca", "daqui para frente"), a skill propõe gravá-la,
mostra o texto e o alcance (só ela ou todas as skills; você em todos os projetos ou só o projeto atual) e grava com o
seu "sim". As regras do método continuam valendo acima de qualquer preferência.
Preferências vindas da pasta do projeto aparecem como não confirmadas até você aprovar o conjunto; qualquer mudança
nesses arquivos exige nova confirmação.

- Arquivos: `~/.config/eric-skills/<skill>.md` e `todas.md`; no projeto, `.eric/preferencias/`.
- Ver: `python3 <skill>/scripts/preferencias.py listar`.
- Padrão de fábrica: `python3 <skill>/scripts/preferencias.py resetar <skill>` ou `resetar --todas-as-skills`
  (guarda uma cópia `.bak`).

Funciona no Claude Code e no Codex locais. No Claude.ai e no ChatGPT, que não guardam arquivos entre conversas,
cole a preferência nas instruções do Projeto ou na memória do app.

## Licença

Conteúdo da CCEE sob a Licença de Uso Restrito CCEE ([`LICENSE`](LICENSE)). Material de terceiros está
listado em [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), com titulares e licenças próprios.
