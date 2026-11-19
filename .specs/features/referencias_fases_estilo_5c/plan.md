# Referências de fase e estilo visual dos quatro entregáveis 5C

**Approved**: 2026-11-17 - user: "plano aprovado pode rodar"

**Scope update**: user: "lembre que provavelmente esses pontos tbm precisam ser corrigidos nas skill 4d e 3e". Verificar e aplicar a mesma correção nos doze entregáveis das três skills de relatório, respeitando os poucos exemplos visuais próprios de cada método. As quatro capturas 5C continuam vinculantes para os componentes que representam.

## Problem

Quem lê as apresentações oficial e depreciada da skill `relatorio-5c` 1.4.4 precisa deduzir a fase do workshop pelo assunto do slide. O título informa um achado, mas a identificação da etapa não permanece visível quando o material passa a um quadro, a uma tabela ou a uma continuação. No relatório oficial, descrição, execução e desfecho têm nomes de fase em títulos isolados, mas são apresentados como cartões independentes; a fase deixa de organizar visualmente o conjunto. O relatório depreciado mantém uma hierarquia reconhecível de C1 a C5.

Os novos samples oficiais usam apenas parágrafos e não demonstram os cards, quadros e tabelas dos bons exemplos depreciados. A apresentação depreciada gerada em Downloads também reduziu três conjuntos de cards do exemplo versionado a apenas um. O leitor perde referências do método e encontra uma apresentação mais uniforme do que a linguagem visual solicitada. As evidências e localizadores estão em [investigation.md](investigation.md).

Quando a correção estiver pronta, o leitor identificará a fase ou o contexto editorial de cada slide sem depender do título do achado. O relatório oficial mostrará cada fase como unidade visual, preservando descrição, execução e desfecho distintos. Os quatro samples usarão os bons padrões visuais já existentes, com a receita própria de cada entregável e sem inventar conteúdo para preencher componentes.

## Shape

Reutilizar os componentes, tokens, fontes e planejadores do design system central. A resolução de fase e sessão ficará em uma função compartilhada alcançável pelos testes de manutenção; PDF, HTML e editáveis receberão o mesmo contexto, incluindo as continuações.

1. `relatorio-5c/SKILL.md` e `relatorio-5c/references` (exists), junto das skills irmãs `relatorio-4d` e `relatorio-3e`, orientam a composição de JSON com receita, inventário da aplicação e componentes visuais adequados ao conteúdo.
2. `_DESIGN_SYSTEM/contracts` e `_DESIGN_SYSTEM/scripts/validators` (exists) validam o JSON, os vínculos opcionais explícitos da door 1 e sua coerência com as etapas aplicadas.
3. `_DESIGN_SYSTEM/scripts/workshop_context.py` (new) resolve etapa, sessão, conteúdo transversal ou seção editorial. `_DESIGN_SYSTEM/scripts/pdf_reportlab.py` (exists) conserva essa identidade nos slides e agrupa as três partes de cada fase nos relatórios oficiais 4D, 3E e 5C.
4. `_DESIGN_SYSTEM/scripts/render.py` e `_DESIGN_SYSTEM/scripts/pdf_reportlab.py` (exists) exibem contexto e componentes em PDF, HTML, DOCX e PPTX usando `_DESIGN_SYSTEM/layouts` (exists), inclusive o slot da door 2.
5. `_LAYOUT_STUDIO/index.html` e `_GALERIA/gerar.py` (exists) oferecem os layouts atualizados e mostram exemplos que exercitam cards, quadros e tabelas. `_SAMPLES_ENTREGAVEIS` (exists) mantém as referências fictícias versionadas.
6. `_TOOLS/sync_shared.py`, `_TOOLS/build_catalog.py` e `_TOOLS/build_dist.py` (exists) sincronizam a fonte central, atualizam versões e geram pacotes. `_TOOLS/build_official_samples.py` (exists) e `_TOOLS/workshop_sample_visuals.py` (new) mantêm os exemplos; `_TOOLS/generate_workshop_review.py` (new) gera os doze novos samples numa pasta externa, copiados para uma nova pasta em Downloads, preservando a pasta 1.4.4.

```mermaid
flowchart TD
    A["1. relatorio-5c/SKILL.md e relatorio-5c/references (exists)"] --> B["2. _DESIGN_SYSTEM/contracts e scripts/validators (exists)"]
    B --> C["3. scripts/workshop_context.py (new) e scripts/pdf_reportlab.py (exists)"]
    C --> D["4. scripts/render.py e scripts/pdf_reportlab.py (exists)"]
    L["4. _DESIGN_SYSTEM/layouts (exists)"] --> D
    D --> E["5. _LAYOUT_STUDIO/index.html, _GALERIA/gerar.py e _SAMPLES_ENTREGAVEIS (exists)"]
    D --> F["6. _TOOLS/sync_shared.py, build_catalog.py e build_dist.py (exists)"]
    F --> G["6. Pacotes versionados e doze samples em Downloads (new)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Título do achado, fase aplicada e seção editorial passam a ter papéis distintos na apresentação. Uma síntese transversal pode referenciar várias fases; capa, método, decisão e fontes não recebem um C arbitrário. |
| stored data | Os IDs dos quatro tipos e suas receitas permanecem. `data.stage_refs` é uma extensão opcional dos headings; o inventário `metadata.method_application.sessions` existente pode ser declarado também nos depreciados para representar adaptações. Não há conversão destrutiva de JSONs históricos. |
| readers | Skill, validadores, planejadores, renderers, Layout Studio, galeria, amostras e pacotes passam a conservar e mostrar o contexto. Consumidores antigos continuam podendo ler os mesmos blocos e textos. |

```mermaid
erDiagram
    ENTREGAVEL ||--o{ SESSAO : registra
    SESSAO ||--o{ ETAPA_APLICADA : contem
    ENTREGAVEL ||--|{ SECAO : organiza
    SECAO }o--o{ ETAPA_APLICADA : referencia
    SECAO ||--o{ PAGINA_OU_SLIDE : origina
    ETAPA_APLICADA ||--o{ SUBPARTE_OFICIAL : organiza
    SUBPARTE_OFICIAL ||--|{ BLOCO : preserva
    BLOCO }o--o{ FONTE : cita
    ENTREGAVEL ||--o{ ARQUIVO_DERIVADO : gera
    SKILL ||--|| PACOTE : distribui
```

New: relação opcional explícita de seção com uma ou mais etapas aplicadas, e contexto de exibição derivado que sobrevive à paginação. Os IDs de etapas continuam únicos no documento, conforme o inventário existente. O agrupamento visual das três subpartes não cria outro contrato de conteúdo.

## Surface

None - nenhuma API HTTP ou opção de CLI nova. O comando de renderização existente conserva seus argumentos, seus formatos e a falha com código diferente de zero para entrada inválida. A extensão opcional do JSON e o slot consumido pelo Studio estão definidos em Landing. Acesso é local, pelo mesmo processo de geração dos arquivos.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Vínculo de uma seção com as etapas aplicadas | Heading pode declarar `data.stage_refs: ["presencial_c2", "presencial_c3"]`, lista ordenada de IDs únicos referenciando `metadata.method_application.sessions[*].stages[*].id`. Rótulo, significado e sessão vêm desse inventário. Nos oficiais, uma chave canônica como `execution_presencial_c2` ou `presencial_c2_outcome` já resolve seu vínculo; uma anotação explícita não pode contradizê-la. Nos depreciados novos, a skill fornece inventário e vínculos nos headings de conteúdo metodológico. | Buscar C2 por palavra no título ou obrigar o autor a embutir a fase no título analítico: perde mudanças de nome/significado e falha nas continuações. Criar outro inventário paralelo: permite divergência com o inventário já aprovado. |
| 2. Área de contexto nos layouts das apresentações 5C | Acrescentar slot `name: "contexto_workshop"`, `section_key: "contexto_workshop"`, `display_mode: "content_only"` aos dois layouts 5C. O renderer reserva essa área para fase/sessão ou contexto editorial, preservando título e conteúdo. Studio importa, edita e exporta o slot pelo mecanismo existente. Geometria é ajustável, sem reduzir tipografia para criar espaço. | Usar o título ou o rodapé técnico de versão como único local da fase: mistura informações com funções diferentes e perde legibilidade. Acrescentar o rótulo apenas em um motor: mantém PDF, HTML e PPTX divergentes. |

Os contextos de abertura, estruturação, síntese, recomendações, decisão, chamada à ação e fontes são derivados das chaves editoriais existentes; não constituem novas fases do workshop. Um heading transversal usa `stage_refs` com os vínculos efetivos. Entrada histórica sem vínculo resolvível continua renderizável, com `Etapa não informada`, sem inventar correspondência; samples e novas saídas da skill não podem depender desse fallback.

## Criteria

### S1: Situar o leitor em todos os slides das duas apresentações (P1)

**Acceptance Criteria**

1. WHEN uma das duas apresentações 5C é renderizada THEN o sistema SHALL mostrar em cada slide de conteúdo um rótulo de contexto separado do título analítico.
2. WHEN o slide pertence a uma única etapa aplicada THEN o sistema SHALL mostrar código e nome dessa etapa, por exemplo `C2 Compreender`, resolvidos pelo inventário da execução.
3. WHEN a apresentação contém sessões distintas THEN o sistema SHALL identificar a sessão junto da fase nos slides cuja leitura depende dessa distinção.
   - `remoto_c3` e `presencial_c3` com profundidades diferentes → contextos distintos; nenhum resultado de cocriação atribuído ao remoto.
4. WHEN uma seção resulta de várias fases THEN o sistema SHALL mostrar seu caráter transversal e os vínculos declarados, sem escolher apenas um C por conveniência.
   - Mapa derivado de C2 e C3 → `Síntese de C2 Compreender e C3 Confirmar`, com sessão quando necessária.
5. WHEN o slide é capa, estruturação, conclusão, recomendação, decisão, chamada à ação ou fontes THEN o sistema SHALL exibir seu contexto editorial, sem atribuir uma fase que não ocorreu.
6. WHEN tabela, cards ou texto de uma seção geram mais de um slide THEN o sistema SHALL repetir o mesmo contexto de fase/sessão em todas as continuações e conservar a identificação de continuação.
7. IF um `stage_refs` contém ID inexistente, repetido ou contraditório com a chave canônica oficial THEN a validação SHALL falhar antes de criar derivados finais.
8. WHEN uma aplicação é adaptada ou pocket THEN o sistema SHALL usar os nomes e significados da aplicação documentada, mostrando apenas as etapas incluídas e preservando lacunas visíveis.
   - Etapa chamada `Confrontar condições`, com correspondência vazia ou múltipla → rótulo aplicado, sem renomeá-la para `C5 Conduzir` por inferência.
9. WHEN JSON histórico não possui vínculo resolvível THEN o sistema SHALL continuar aceitando a entrada e indicar `Etapa não informada` no contexto do conteúdo metodológico, preservando o conteúdo original.
10. WHEN a skill compõe uma nova apresentação ou regenera um sample THEN o JSON SHALL conter contexto resolvível para todos os slides metodológicos, sem o fallback `Etapa não informada`.

### S2: Manter cada fase como unidade visual no relatório oficial (P1)

**Acceptance Criteria**

11. WHEN o Relatório oficial 5C é renderizado THEN o sistema SHALL agrupar visualmente cada fase aplicada sob um cabeçalho de código e nome, mantendo `Descrição da etapa`, `Execução realizada` e `Desfecho` como três subpartes distintas.
12. WHEN uma fase continua em outra página THEN o sistema SHALL repetir seu cabeçalho com identificação de continuação antes do conteúdo remanescente, sem deixar subpartes isoladas sem contexto.
13. WHEN o conjunto de uma fase cabe na área útil disponível THEN o sistema SHALL manter o conjunto na mesma página; IF não cabe THEN o sistema SHALL dividi-lo em limites legíveis, preservando todos os textos e fontes.
14. WHEN fases e sessões são adaptadas ou pocket THEN o relatório oficial SHALL conservar o agrupamento da aplicação real, sua ordem, sua sessão e suas três subpartes, sem exigir etapas excluídas por desenho.
15. WHEN o Relatório depreciado 5C é renderizado THEN o sistema SHALL manter suas faixas reconhecíveis de fase e sua estrutura por Cs, sem substituir sua organização pela receita oficial.

### S3: Aplicar os padrões visuais dos few-shots ao conteúdo de cada receita (P1)

**Acceptance Criteria**

16. WHEN a skill compõe evidências e temas paralelos com fontes THEN os dois tipos de apresentação SHALL usar a composição de cards de `captures/fewshot-dores.png`, com título analítico, síntese e ressalva adequados aos registros, preservando a identidade visual do componente.
17. WHEN a skill compõe comparação entre diagnóstico e escuta ou outros itens comparáveis sustentados THEN os entregáveis SHALL usar o padrão de quadro/tabela de `captures/fewshot-triangulacao.png`, sem converter as células em um parágrafo corrido.
18. WHEN a skill compõe propostas comparáveis com dependências e benefícios esperados THEN as duas apresentações SHALL usar a composição de `captures/fewshot-propostas.png`, adaptando a quantidade de cards às propostas existentes.
   - Duas propostas documentadas → dois cards; uma terceira proposta não pode ser inventada para completar a linha.
19. WHEN o relatório oficial organiza suas fases e o depreciado é exercitado como referência THEN os relatórios SHALL preservar a hierarquia visual de fase e a família de componentes de `captures/fewshot-relatorio.png`, com as diferenças de receita descritas neste plano.
20. WHEN os quatro exemplos são compostos THEN os artefatos SHALL demonstrar texto analítico junto de cards, quadros ou tabelas onde os dados sustentam esses componentes, sem transformar todo o conteúdo em cartões de parágrafo idênticos.
21. WHEN um quadro, tabela ou grade é incluído no oficial THEN o documento SHALL conservar as sínteses textuais obrigatórias e seus vínculos às fontes; um componente visual não substitui descrição, execução, desfecho ou fechamento.
22. WHEN os exemplos mudam de conteúdo THEN o sistema SHALL preservar fontes, cores, faixas, espaçamento, hierarquia, área útil e alinhamentos dos componentes de referência, com títulos e dados próprios da execução.
23. IF a informação ultrapassa o espaço disponível THEN o sistema SHALL paginar ou dividir o conteúdo sem reduzir fontes para caber, sem cortar conteúdo e mantendo contexto nas continuações.

### S4: Conferir a mesma leitura em cada formato e nos leitores locais (P1)

**Acceptance Criteria**

24. WHEN uma apresentação oficial ou depreciada é exportada para PDF, HTML e PPTX THEN o sistema SHALL preservar os mesmos vínculos de fase/sessão, títulos analíticos, fontes e componentes visuais em todos os slides correspondentes.
25. WHEN um relatório oficial ou depreciado é exportado para PDF, HTML e DOCX THEN o sistema SHALL preservar fases, subpartes aplicáveis, textos e fontes, com DOCX editável e contexto repetido quando houver continuação.
26. WHEN o mantenedor seleciona qualquer apresentação 5C no Layout Studio, edita o slot `contexto_workshop`, exporta e reimporta o layout THEN o Studio SHALL conservar nome, posição e dimensões do slot e o renderer SHALL usar o layout exportado.
27. WHEN o mantenedor seleciona cada um dos quatro entregáveis 5C na galeria THEN a galeria SHALL abrir a versão atualizada com a identificação de fase e os componentes visuais previstos, mantendo disponíveis os editáveis.
28. WHEN os quatro samples de comparação são gerados THEN o sistema SHALL salvá-los em uma nova pasta em Downloads, com um índice local, mantendo intacta a pasta `Samples-5C-skill-1.4.4` e usando a mesma base fictícia nos quatro entregáveis.

### S5: Distribuir a correção com provas semânticas e visuais (P1)

**Acceptance Criteria**

29. WHEN a implementação é concluída THEN as cópias compartilhadas, catálogo e pacotes SHALL estar sincronizados, com incremento das versões das skills cujo conteúdo distribuível mudou e sucesso nos checks de distribuição.
30. WHEN os motores compartilhados são alterados THEN a suíte de manutenção SHALL continuar aceitando os tipos históricos e os demais métodos, preservando as receitas, nomes e significados dos três métodos.
31. WHEN a feature é verificada THEN um Verifier independente SHALL avaliar o mapeamento de fases, os limites das continuações, dois exemplos próprios e três mutações das regras de maior risco.
32. WHEN os quatro padrões visuais são verificados THEN um revisor visual independente SHALL comparar cada captura de referência com uma captura da saída correspondente na mesma escala, registrando concordâncias e diferenças permitidas por AD-005.
33. WHEN a implementação é declarada concluída THEN `validate_verification.py` SHALL retornar código zero com provas no HEAD final, achados fechados por commit e julgamento visual aprovado; uma suíte verde isolada não basta.

### S6: Corrigir também os entregáveis 4D e 3E (P1)

**Acceptance Criteria**

34. WHEN os entregáveis 4D e 3E são renderizados THEN o sistema SHALL aplicar os critérios de contexto, continuação, adaptação, agrupamento, editabilidade e componentes visuais às fases D1 a D4 e E1 a E3, respectivamente.
35. WHEN os exemplos 4D e 3E são recompostos THEN os entregáveis SHALL usar seus componentes e exemplos próprios, sem copiar achados ou numerações de fase do 5C.
36. WHEN os samples de revisão são gerados THEN o sistema SHALL disponibilizar em Downloads os doze entregáveis, organizados por método e identificação oficial/depreciado, preservando as pastas anteriores.

## Out of scope

| Excluded | Why |
| --- | --- |
| Refazer a revisão humana do plano já aprovado | A aprovação acima autoriza a construção e a ampliação expressa inclui 4D e 3E. |
| Alterar o significado de D1 a D4 ou E1 a E3 | 4D e 3E passam a receber a mesma identificação e agrupamento visual, com seus próprios nomes, receitas e exemplos; a ampliação não muda os métodos. |
| Reescrever receitas, ordem dos Cs ou critérios de completude | A correção preserva AD-002, AD-003 e AD-004. Identificação visual não altera significado, cobertura ou evidências. |
| Criar fases para capa, fechamento, decisão ou fontes | Esses são contextos editoriais; atribuir C1 ou C5 automaticamente criaria informação metodológica falsa. |
| Restaurar todas as pendências antigas de paridade PPTX/PDF | Os registros locais preexistentes permanecem preservados. Regressões causadas por esta correção fazem parte desta feature. |
| Publicar ou fazer merge como parte do planejamento | Nenhuma publicação é necessária para revisar o plano. O fluxo futuro preservará a proteção de main e as autorizações vigentes, sem presumir nova aprovação. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Referências chamadas de few-shots | Os exemplos depreciados versionados em `_SAMPLES_ENTREGAVEIS/five_c_*`, com as quatro páginas preservadas abaixo; o exemplo da autora orienta escrita e vínculos de fases | São os bons exemplos localizados no projeto; foi enviada pergunta opcional para indicar outra referência antes da implementação. A seleção fica visível nesta revisão. | n |
| Alcance desta correção | Os doze entregáveis das skills de relatório 4D, 3E e 5C, oficiais e depreciados | Ampliação expressa: "lembre que provavelmente esses pontos tbm precisam ser corrigidos nas skill 4d e 3e". | y |
| Rótulo separado do título | Área própria para contexto; o título continua expressando o achado | O usuário pede recuperar a referência de fase preservando a forma de apresentar o conteúdo. | n |
| Compatibilidade de JSONs antigos | Extensão opcional, sem migração destrutiva; vínculo desconhecido é explicitado, nunca inventado | Os tipos depreciados continuam disponíveis conforme AD-002; novos samples e saídas da skill recebem os vínculos. | n |
| Comparação visual | Os poucos padrões preservados nas capturas são contratos de apresentação; títulos, quantidades e conteúdo variam segundo a execução | Usuário: "apesar de usar o conteudo de outra forma o estilo visual [...] deveriam seguir os bom exemplos desses few shots". | y |

**Open questions:** none - plano e referências aprovados; ampliação expressa inclui 4D e 3E.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| As apresentações dos few-shots mostram título analítico, componentes e fontes, sem rótulo de fase separado | Mantêm esses padrões e acrescentam contexto de fase/sessão ou editorial numa área própria | y - AD-005; alteração expressamente solicitada na correção do usuário |
| O relatório depreciado agrupa cada C sem a receita oficial de três subpartes | O oficial usa o mesmo princípio de fase visível, com descrição, execução e desfecho distintos sob esse agrupamento e repetição de contexto nas continuações | y - AD-005; restaura a referência de fase mantendo a receita oficial já solicitada |
| As capturas contêm os títulos, números e quantidades do exemplo fictício anterior | Os novos samples preservam o estilo dos componentes, com textos, contagens e quantidade de cards sustentados pela base da execução | y - AD-005; usuário autorizou conteúdo apresentado de outra forma, preservando o estilo visual |

## Sources

- Pedido atual do usuário em 17/11/2026 - binding: recuperar referência de fase nas duas apresentações e no relatório oficial, preservar o que funciona no depreciado e seguir o estilo dos bons few-shots.
- `.specs/STATE.md`, AD-001 a AD-005 - binding quanto à proteção de main, compatibilidade dos IDs, escopo aplicado, tom analítico e nova exigência visual.
- `relatorio-5c/references/exemplos/5c-oficial-sessao-coletiva-apresentacao.md` - binding quanto ao tratamento metodológico e analítico: por exemplo `Slide 5: dores da sessão remota (C2)` e o mapa relacionado a C2/C3. Referência textual de escrita e método, sem reutilização de seus números e achados.
- PDFs e JSONs atuais de Downloads - evidência do defeito, não modelos de saída aprovados. [Investigação e capturas de baseline](investigation.md); hashes, páginas e dimensões em [sources.json](evidence/sources.json).
- As imagens abaixo preservam páginas dos exemplos depreciados versionados. Binding quanto ao estilo visual dos componentes; as diferenças expressamente solicitadas estão registradas acima. O conteúdo fictício e sua quantidade de itens não são dados de uma nova execução.

![Few-shot de evidências em cards](captures/fewshot-dores.png) - binding visual conforme o pedido atual; conteúdo fictício varia segundo a execução.

Origem: `_SAMPLES_ENTREGAVEIS/five_c_presentation/sample-five-c-presentation-v1.0.0.pdf`, página 4. Critério 16.

![Few-shot de quadro de triangulação](captures/fewshot-triangulacao.png) - binding visual conforme o pedido atual; conteúdo fictício varia segundo a execução.

Origem: mesmo PDF, página 9. Critério 17.

![Few-shot de propostas em cards](captures/fewshot-propostas.png) - binding visual conforme o pedido atual; conteúdo fictício varia segundo a execução.

Origem: mesmo PDF, página 10. Critério 18.

![Few-shot de hierarquia de fases no relatório](captures/fewshot-relatorio.png) - binding visual conforme o pedido atual; conteúdo fictício varia segundo a execução.

Origem: `_SAMPLES_ENTREGAVEIS/five_c_report/sample-five-c-report-v1.1.0.pdf`, página 1. Critério 19.
