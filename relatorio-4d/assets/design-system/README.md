# Sistema visual dos entregáveis de `eric_skills`

Esta pasta é o contrato compartilhado das treze skills. O `content_json` validado por schema é a fonte canônica; HTML, PDF, DOCX, PPTX e Markdown são derivados. O conteúdo e as fontes não mudam quando se troca o formato.

**Regra obrigatória:** nenhum arquivo é uma entrega final apenas por ter a aparência correta. Antes de renderizar, valide a resposta contra `contracts/deliverable-content.schema.json`, o perfil do seu `deliverable_type` e o schema específico quando existir. Falha de validação exige correção do conteúdo ou uma entrega parcial marcada como tal; não ignore o erro nem altere silenciosamente o schema para acomodar a resposta. Todos os formatos de uma mesma versão devem derivar do mesmo JSON validado. Esta regra preserva campos, ordem lógica, rastreabilidade e identidade visual entre skills.

## Arquivos normativos

- `tokens.json`: cores, tipografia, medidas e componentes versionados da baseline ERIC_RC6.
- `profiles.json`: tipo de entrega, variante, orientação, formatos e seções esperadas. A orientação é determinada pelo perfil; só muda por variante explicitamente aceita.
- `contracts/deliverable-content.schema.json`: envelope de conteúdo comum do ERIC_RC6.
- `contracts/*.schema.json`: contrato específico para **cada um dos 29 tipos** de entregável. Os schemas de briefing e 4D preservam os contratos adaptados do RC6; os demais exigem as seções decisivas do respectivo método.
- `content-profiles.json`: perfis opcionais (`metadata.content_profile`) que exigem seções além do contrato do tipo nas versões completas: `experimentation_model`, `experimentation_presentation` e `final_report`. Sem o campo, nada muda.
- `response-sections.json`: nomes canônicos de `data.section_key` exigidos nas versões completas dos tipos que usam contratos por seção.
- `contracts/five-c-workshop-record.schema.json` e `contracts/five-c-report.schema.json`: exigem síntese rastreável de C1 a C5 em versões completas.
- `contracts/test-card.schema.json` e `contracts/learning-card.schema.json`: exigem os quatro campos individuais, em ordem. O Learning Card completo exige citação nas observações.
- `scripts/render.py`: valida conteúdo e gera arquivos derivados de modo determinístico a partir de um JSON.
- `assets/logo_ccee.png`: timbre incorporado à saída visual; proveniente do ERIC_RC6.
- `assets/fonts/`: arquivos variáveis Montserrat e Roboto da biblioteca oficial Google Fonts; licenças OFL incluídas. Só as famílias indicadas em `tokens.json` são incorporadas ao HTML/PDF (hoje apenas Montserrat; a Roboto fica disponível sem uso). `assets/fonts/static/` contém instâncias estáticas para o ReportLab, geradas por `_TOOLS/make_static_fonts.py`.

## Uso pelas skills

Antes de montar o conteúdo, leia `references/linguagem-dos-entregaveis.md` e `references/guia-de-escrita.md` na
pasta da skill (fontes: `_SHARED/linguagem-dos-entregaveis.md` e `_SHARED/guia-de-escrita.md`).
Títulos, explicações e células de tabelas devem ser compreensíveis sem conhecimento
do método. Preserve os nomes de campos exigidos nos schemas; escreva seus valores
textuais para o leitor, explicando medidas e termos necessários.

1. Produza primeiro um JSON canônico com `schema_version`, `deliverable_type`, `locale`, `title`, `blocks`, `citations` e `metadata`. O `title` diz o assunto ou a mensagem; não repita o tipo do entregável, que o cabeçalho já mostra (o renderizador recusa). Na CDT e na Análise da CDT, o `title` é o título oficial do desafio, igual ao Rótulo Epic (o validador recusa a diferença). Nenhum texto do conteúdo pode ter travessão (—), meia-risca (–) ou hífen com espaços no lugar deles: use dois-pontos, vírgula, parênteses, ponto ou “de X a Y”. O renderizador recusa e lista os campos. Preserve IDs estáveis de blocos e citações. Não use o layout para esconder dado ausente ou trocar a conclusão.
2. Escolha o `deliverable_type` do perfil correspondente à entrega. Quando um método produzir vários arquivos, cada um recebe seu tipo e sua própria versão de conteúdo. Leia o schema desse tipo e, quando aplicável, `response-sections.json` antes de compor blocos. Uma entrega completa só pode usar `metadata.completeness = complete` se todas as seções obrigatórias e as fontes exigidas estiverem presentes. Use a orientação padrão do perfil, salvo variante explicitamente aceita pelo perfil e pedida pelo usuário.
   Em todos os estados dos cards, use `data.section_key` e `data.text` em exatamente quatro blocos textuais, na ordem do método: Test Card = `hypothesis`, `test`, `measure`, `criteria`; Learning Card = `hypothesis`, `observations`, `learning`, `action`. Se faltar informação decisiva, identifique `metadata.completeness` como `partial` ou `inconclusive`; a validação comum continua obrigatória. Mantenha os quatro campos com pendências explícitas, sem inventar dados. Cada campo de card é uma frase objetiva de até 280 caracteres, validada em todos os estados; riscos, guardrails, leituras contrárias, protocolo e fontes detalhadas ficam no plano do experimento ou no caderno, não no card. Cards parciais e inconclusivos não exigem fontes ou vínculo ainda inexistentes; Learning Cards completos mantêm as exigências de fonte nas observações e vínculo ao Test Card.
   O Learning Card completo exige `metadata.test_card_id` e `metadata.test_card_version`, iguais ao `artifact_id` e `content_version` do Test Card executado.
   Nos registros 4D/3E/5C, relatórios 3E/5C e scorecard, cada síntese obrigatória deve ter texto visível em `paragraph`, `heading`, `callout` ou `metric`. Quebras, listas, tabelas e grades podem complementar a entrega, mas não substituir essas sínteses; texto só com espaços não é uma síntese.
3. Valide o JSON e renderize com `python scripts/render.py input.json --out-dir pasta --formats html,pdf,md` a partir desta pasta. O renderizador executa os schemas antes de criar arquivos. `--formats` é opcional e usa os formatos padrão do perfil. Para DOCX/PPTX, passe o formato explicitamente quando permitido e instale as bibliotecas indicadas em `requirements.txt`. O PDF é gerado pelo ReportLab para os 29 tipos, instalado só com `pip install -r requirements.txt`, sem bibliotecas do sistema, em Windows, macOS e Linux. O HTML não é usado para gerar o PDF, mas segue o PDF: mesma estrutura, medidas, estilos (`style_specs` de `pdf_reportlab.py`) e, na apresentação, a mesma sequência de slides (`plan_slides`). Se o PDF não puder ser gerado (dependência ausente ou falha inesperada do motor), o renderizador gera os demais formatos e registra `unavailable.pdf` no manifesto; informe isso ao usuário e ofereça DOCX, sem declarar que o PDF foi entregue. Conteúdo que não cabe na página continua sendo erro: divida o conteúdo.
   No potencial de inovação, o total e a classificação usam as notas publicadas com uma casa decimal; o total é arredondado uma vez após a aplicação dos pesos.
   Os arquivos de leitura mostram automaticamente ID, versão e estado em português. Ausência ou `null` em `completeness` exige validação completa; versões parciais e inconclusivas mantêm seu estado. A data só aparece na identificação quando informada em `metadata.date`, sem usar a hora da exportação.
4. Guarde o JSON junto dos derivados. O renderizador grava um manifesto com hashes do conteúdo, dos tokens, do perfil e dos arquivos. Reexecutar o mesmo JSON e as mesmas versões sobrescreve somente os derivados daquele ID; alterações de conteúdo exigem novo `content_version`.

5. Para `briefing_validation` e `innovation_potential_assessment` completos, o renderizador recalcula notas, vetos, totais e classes e rejeita o JSON se algum número divergir. Corrija o conteúdo com o resultado do script da skill (`iqb.py` ou `score.py`); não edite números à mão.

## Regras visuais

- Relatórios analíticos e matrizes: A4 paisagem (`report_landscape`). Entrevista Inicial de sete campos, avaliações e documentos narrativos: A4 retrato (`report_portrait`). Briefing: A4 paisagem em uma página (`executive_one_page`), com erro se o conteúdo não couber. Cada bloco do Briefing precisa de `section_key` correspondente a um slot do `layout.json`; blocos sem slot são recusados pelo ID, para evitar perda silenciosa no PDF. Apresentação: 16:9 (`presentation`). Test Cards e Learning Cards: A4 retrato, um card por página.
- As Apresentações 4D (`four_d_presentation`) e 3E (`three_e_presentation`) são devolutivas curtas derivadas da mesma análise do relatório: cinco seções obrigatórias, no máximo 6 slides de conteúdo, títulos de 4 a 14 palavras e até 4 blocos e 140 palavras por slide. Na 4D, o renderizador confere as três partes da hipótese de solução.
- A Apresentação 5C (`five_c_presentation`) segue o mesmo desenho de slides, com seções próprias (ponto de partida, formato, dores, mapa das dores, menções, diagnóstico × escuta, propostas, priorização e próximos passos), títulos de 4 a 14 palavras e até 4 blocos e 140 palavras por slide, porque usa cards para mapas de dores e propostas. A priorização é obrigatória por padrão; só pode faltar quando o usuário pedir e o JSON declarar `metadata.omitted_sections: ["prioritization"]`.
- Apresentações completas exigem mensagem principal de até 35 palavras na capa, título-mensagem de 4 a 12 palavras em cada slide e no máximo 4 blocos e 60 palavras por slide. Use `metric` para números-chave; coloque detalhes e evidências completas no relatório ou apêndice. Slides que excedem a área no PDF ReportLab são recusados.
- Todos os formatos usam as famílias de `tokens.json` (`font_brand` nos títulos, `font_body` no corpo; hoje Montserrat nas duas), com as cores e a escala dos tokens. Trocar a família no token troca HTML, PDF, DOCX e PPTX juntos; o PDF exige as instâncias estáticas Regular, Medium e Bold da família em `assets/fonts/static/`. O renderer não reduz corpo abaixo de 8 pt nem texto abaixo de 7,5 pt; pagina conteúdo extenso. O HTML mostra a folha na medida física do perfil (A4 retrato, A4 paisagem ou slide 16:9). Cartões, Briefing e slides são páginas fixas, como no PDF; relatórios aparecem como uma folha contínua na tela e, na impressão, o navegador pagina com as mesmas margens e o rodapé “página X de Y”.
- Todo PDF passa pela verificação de `scripts/pdf_quality.py`: texto fora da página, fonte abaixo de `density.minimum_font_size` ou caracteres sobrepostos reprovam o arquivo, que não é entregue. Corrija dividindo o conteúdo ou mudando a variante; nunca reduza a fonte. As 22 amostras passam na verificação; `--pdf-engine reportlab` cobre os 29 tipos, inclusive a apresentação executiva, e o Plano 036 o torna o motor único.
- Logo no cabeçalho, título e identificação no topo, corpo dentro da área segura, referências e metadados no fim. Relatórios usam seções em cards tabulados; seções curtas vizinhas podem ficar lado a lado, exceto nos tipos de `SINGLE_COLUMN_TYPES` (`pdf_reportlab.py`), hoje a CDT e a Análise da CDT, em que cada seção ocupa a largura inteira; trechos entre `**` saem em negrito no HTML, no PDF e no DOCX (a CDT usa isso só na Descrição); os arquivos da CDT não mostram citações e o MD e o TXT dela trazem só os campos, para colar no Jira; `card_grid` cria grades de 1 a 4 colunas para métricas, jornadas, ideias e comparações. Use `table` para dados que exigem cabeçalho e linhas. Não invente preenchimento de cards para completar uma grade. Cores distinguem níveis visuais; estados como “pendente” e “inconclusivo” também aparecem por texto.
- MD mantém toda a semântica e as citações. DOCX/PPTX, quando solicitados, usam texto e tabelas editáveis, sem converter páginas inteiras em imagem. O DOCX compartilha com o PDF as fontes, cores, orientação, faixas de seção, tabelas, cartões, painel de notas e, no Briefing, a geometria dos slots do `layout.json`.
- Antes de distribuir mudanças no DOCX, rode `python3 _TOOLS/check_docx_pdf_parity.py --out-dir /tmp/comparacao-docx` na raiz do repositório, com LibreOffice e `pdftoppm` instalados. O `report.json` registra páginas, medida do papel, texto cortado e diferenças de imagem; `pictures/` traz cada página lado a lado e seu diff. O comparador reprova página extra, página ausente, tamanho incorreto ou caracteres fora da folha. Examine as imagens também: motores de texto podem rasterizar a mesma fonte de forma diferente, e passar no comparador não significa igualdade de pixels.
- A equivalência de conteúdo é obrigatória. Idempotência significa que os mesmos JSON, perfil, tokens, fontes e versão do renderer produzem o mesmo conteúdo, geometria e aparência; bytes de PDF/DOCX/PPTX podem variar por metadados internos das bibliotecas e não são usados como critério de equivalência visual.

## Proveniência e limites

Baseline de tokens e decisões: `ERIC_RC6/sdd/specs/DELIVERABLE_DESIGN_SPEC.md`, ADR-008 e ADR-0027, versão consultada em 25 set 2026. A referência 4D rasterizada orienta qualidade e hierarquia; seu conteúdo e o corte no rodapé não devem ser copiados. HTML/PDF incorporam as fontes fornecidas. Para aparência equivalente em DOCX/PPTX editáveis, instale essas mesmas fontes no programa que abre os arquivos. Se uma biblioteca, fonte ou logo não estiver disponível, o renderizador informa o limite; não declara fidelidade visual idêntica silenciosamente.

## Relatórios e apresentações oficiais

Os tipos `four_d_official_report`, `three_e_official_report` e `five_c_official_report` usam a receita de finalidade,
introdução, estruturação, descrição/execução/desfecho por etapa aplicada, conclusão e recomendações. Os tipos
`four_d_official_presentation`, `three_e_official_presentation` e `five_c_official_presentation` seguem contextualização,
estruturação, execução por etapa, conclusão, recomendações, decisão condicional e call to action. Todos geram HTML e
PDF; relatórios também geram DOCX e apresentações, PPTX, além do JSON canônico, MD, TXT e manifesto.

`official-methods.json` contém nomes, ordem e significados dos playbooks. O inventário
`metadata.method_application.sessions` declara o escopo por sessão: integral (`standard`), adaptado (`adapted`) ou
pocket (`pocket`). O validador exige correspondências ou exclusões justificadas para cada etapa oficial e IDs únicos
para as etapas aplicadas. As sínteses obrigatórias vêm desse inventário, não de uma quantidade fixa de letras.
Aplicação pocket pode ser completa no seu escopo; falta de registro de etapa prevista exige parcial ou inconclusivo.

O renderer valida a receita e a ordem. Os layouts de relatório são em fluxo e sua geometria não limita cada seção a
uma caixa fixa; etapas com IDs adaptados recebem o componente em fluxo na ordem da receita. Nas apresentações,
slots definem as áreas físicas compartilhadas de cada slide. As apresentações oficiais usam títulos de 4 a 14
palavras, até 4 blocos e 140 palavras por slide e resumo da capa até 35 palavras, sem limite global de seis slides.
`metadata.decision_required` explícito determina se o slide de decisão é obrigatório.

Os seis tipos antigos `four_d_report`, `four_d_presentation`, `three_e_report`, `three_e_presentation`,
`five_c_report` e `five_c_presentation` mantêm seus identificadores e contratos; os nomes visíveis passam a
Relatório depreciado ou Apresentação depreciada. Não converta JSON histórico automaticamente.
