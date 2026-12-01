# Template Mural: Workshop 4D de Aprofundamento e Ideacao

## Índice

- [Visao geral do board](#visao-geral-do-board)
- [Area 1 · Abertura](#area-1--abertura)
- [Area 2 · D1: Percepcao (Unfreeze)](#area-2--d1-percepcao-unfreeze)
- [Area 3 · D2: Diagnostico (Diagnose)](#area-3--d2-diagnostico-diagnose)
- [Area 4 · D3: Desenho (Design)](#area-4--d3-desenho-design)
- [Area 5 · D4: Decisao (Decide)](#area-5--d4-decisao-decide)
- [Area 6 · Fechamento](#area-6--fechamento)
- [Convencoes visuais](#convencoes-visuais)
- [Notas de implementacao](#notas-de-implementacao)
- [Fonte e adaptações](#fonte-e-adaptações)

> **Nota:** este template nao utiliza emojis, em conformidade com a politica zero emojis do ERIC (ADR-012). As dimensoes sao identificadas por codigos de cor e nomes.

Este documento descreve o blueprint de board Mural que apoia a skill `workshop-4d`. Monte o board manualmente ou por ferramenta disponível e autorizada; a skill isolada não garante sua criação automática. O board segue a metodologia 4D e serve como suporte visual e colaborativo para o workshop.

Use o board para D1 a D4 em qualquer fase. Se a rodada for retomada, registre versão e data de cada contribuição; no RC6, o relatório completo pode alimentar o BP1.

---

## Visao geral do board

O board e dividido em **6 areas** principais, dispostas em fluxo horizontal (da esquerda para a direita):

```
+----------+  +----------+  +----------+  +----------+  +----------+  +----------+
| ABERTURA |  | D1       |  | D2       |  | D3       |  | D4       |  |FECHAMENTO|
| Contexto |->| PERCEPCAO|->|DIAGNOST. |->| DESENHO  |->| DECISAO  |->| Outputs  |
| 5 min    |  | 20-25min |  | 60-70min |  | 45-50min |  | 25-30min |  |          |
+----------+  +----------+  +----------+  +----------+  +----------+  +----------+
```

---

## Area 1 · Abertura

**Cor:** Cinza claro (#E0E0E0)
**Posicao:** Canto superior esquerdo

### Elementos

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo do board | Texto grande | "Workshop 4D: [nome do desafio]" |
| Contexto | Texto | Resumo do desafio com fonte e versão, de qualquer fase |
| Participantes | Lista | Nomes ou quantidade de participantes |
| Timer | Widget | 3 horas |
| Regras do workshop | Post-it | "Todas as ideias sao bem-vindas", "Sem julgamento", "Foco no problema" |

---

## Area 2 · D1: Percepcao (Unfreeze)

**Cor:** Amarelo (#FFF3CD)
**Posicao:** Apos abertura, lado esquerdo
**Tempo:** 20-25 min

### Subsecao 2.1: Elefante na Sala

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D1] Elefante na Sala" |
| Instrucao | Texto | "O que nao esta sendo dito? Escreva anonimamente um post-it." |
| Zona de post-its | Area livre | Participantes arrastam post-its anonimos |
| Pergunta-guia | Post-it fixo | "Se pudesse dizer uma coisa que ninguem esta falando, qual seria?" |

### Subsecao 2.2: Mapa Emocional

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D1] Mapa Emocional" |
| Instrucao | Texto | "Em uma palavra, qual sentimento domina voce em relacao a esse desafio?" |
| Grade de sentimentos | Grid 3x3 | Pre-preenchido com: Ansiedade / Esperanca / Cansaco / Empolgacao / Medo / Confianca / Frustracao / Curiosidade / Outro |
| Zona de post-its | Area | Participantes agrupam por sentimento |

---

## Area 3 · D2: Diagnostico (Diagnose)

**Cor:** Azul claro (#CCE5FF)
**Posicao:** Centro-esquerda
**Tempo:** 60-70 min

### Subsecao 3.1: Jornada do Usuario

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D2] Jornada do Usuario" |
| Instrucao | Texto | "Desenhe a jornada de quem vive o problema" |
| Linha do tempo | 3 colunas | **Antes** / **Durante** / **Depois** |
| Coluna Antes | Area de post-its | O que acontece? Onde dói? Onde gera valor? Onde há retrabalho? Complemento: quem faz o quê antes? |
| Coluna Durante | Area de post-its | O que acontece? Onde dói? Onde gera valor? Onde há retrabalho? Complemento: qual é o momento crítico? |
| Coluna Depois | Area de post-its | O que acontece? Onde dói? Onde gera valor? Onde há retrabalho? Complemento: qual é o resultado e o que melhora ou piora? |

### Subsecao 3.2: Barco da Inovacao

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D2] Barco da Inovacao" |
| Ilustracao do barco | Desenho | Esboco de um barco com 4 areas |
| **Ventos: Impulsionadores** | Area verde | "O que nos impulsiona? Forcas, dados, tendencias" |
| **Ancoras** | Area vermelha | "O que nos trava? Resistencias, limitacoes" |
| **Icebergs: Riscos** | Area laranja | "O que pode dar errado? Suposicoes nao validadas" |
| **Porto: Futuro desejado** | Area roxa | "Onde queremos chegar? Cenario ideal" |

---

## Area 4 · D3: Desenho (Design)

**Cor:** Verde claro (#D4EDDA)
**Posicao:** Centro-direita
**Tempo:** 45-50 min

### Subsecao 4.1: Brainwriting Estruturado

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D3] Brainwriting Estruturado" |
| Instrucao | Texto | "Gere ideias em 3 logicas. Escreva individualmente." |
| Coluna Eliminar | Post-its azuis | "O que podemos parar de fazer? O que pode ser cortado?" |
| Coluna Simplificar | Post-its verdes | "O que podemos reduzir, automatizar ou melhorar?" |
| Coluna Mudar logica | Post-its roxos | "Qual paradigma precisa ser quebrado?" |

### Subsecao 4.2: Consolidacao Estrategica

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D3] Consolidacao Estrategica" |
| Instrucao | Texto | "Agrupe as ideias em 3 grupos" |
| Zona Incrementais | Area | Melhorias contínuas em práticas existentes |
| Zona Estruturais | Area | Mudanças de processo ou modelo de trabalho |
| Zona Radicais | Area | Propostas que mudam a lógica atual |

Avalie a natureza da mudança e a complexidade separadamente. Para cada proposta, registre **Complexidade (baixa/média/alta)** e a justificativa; se ainda não houver suporte, marque como pendente. Exemplos ilustrativos: uma melhoria incremental pode exigir integração difícil entre sistemas; uma mudança radical pode ser simples de executar em um pequeno piloto.

---

## Area 5 · D4: Decisao (Decide)

**Cor:** Roxo claro (#E8D5F5)
**Posicao:** Direita
**Tempo:** 25-30 min

### Subsecao 5.1: Apresentacao

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo da secao | Texto | "[D4] Decisao" |
| Resumo consolidado | Texto | Copias das propostas da area D3 |

### Subsecao 5.2: Alocacao de Capital

| Elemento | Tipo | Conteudo |
|---|---|---|
| Instrucao | Texto | "Voce tem 10 creditos para investir. Pode distribuir ou concentrar; use todos e so invista no que topa defender." |
| Tabela de propostas | Grid | Lista de propostas com espaco para votos |
| Votos | Sticky notes numericos | Distribuicao simultanea de 10 creditos; registre participante, proposta e quantidade e confira o total alocado |
| Totalizador | Calculo automatico | Soma dos investimentos por proposta |

### Subsecao 5.3: Verificacao de Consistencia

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo | Texto | "[D4] Verificacao de Consistencia" |
| Defesa da prioridade | Pergunta aos investidores | "Quem investiu 3 creditos ou mais? Por que essa proposta merece prioridade? Qual risco voce esta disposto(a) a assumir?" |
| Checklist complementar | Lista de verificacao | [ ] As propostas enderecam as ancoras? [ ] Aproveitam os ventos? [ ] Mitigam os riscos? |

---

## Area 6 · Fechamento

**Cor:** Cinza escuro (#D3D3D3)
**Posicao:** Canto inferior direito

### Elementos

| Elemento | Tipo | Conteudo |
|---|---|---|
| Titulo | Texto | "[FIM] Resumo do Workshop" |
| Outputs consolidados | Texto automatico | Lista de todos os outputs gerados |
| Proximos passos | Texto | "Acionar relatorio-4d para consolidar o Relatorio 4D" |

---

## Convencoes visuais

| Dimensao | Cor | Codigo |
|---|---|---|
| Abertura | Cinza | ABERT |
| D1: Percepcao | Amarelo | D1 |
| D2: Diagnostico | Azul | D2 |
| D3: Desenho | Verde | D3 |
| D4: Decisao | Roxo | D4 |
| Fechamento | Cinza escuro | FIM |

## Notas de implementacao

- Quando houver integração Mural disponível e autorizada pelo usuário, crie o board e suas seções/post-its com as ferramentas que essa integração oferecer (os nomes variam por host; confirme antes de usar), sempre com confirmação do usuário.
- Sem integração disponível, entregue a estrutura acima para montagem manual do board.
- Ao final, se a mesma integração permitir leitura, extraia os outputs do board; caso contrário, peça ao usuário a exportação ou as fotos dos post-its.
- Em caso de indisponibilidade do Mural, a skill opera apenas em modo conversacional.

## Fonte e adaptações

Alinhado ao DOCX `assets/Modelo 4D de Aprofundamento.docx` fornecido em 28 set 2026: Ventos / Âncoras / Icebergs / Porto e 10 créditos por participante. O histórico RC6 permanece preservado nos assets. Outra regra só deve ser usada como adaptação explícita, combinada antes da votação e registrada na execução.
