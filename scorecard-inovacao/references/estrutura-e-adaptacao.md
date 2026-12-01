# Estrutura, fonte e limites

## Proveniência

O Innovation Project Scorecard é © Strategyzer AG; o nome e o instrumento original pertencem à Strategyzer, e a adaptação institucional abaixo não é endossada por ela. O PDF oficial não acompanha a skill: use os links abaixo.

- [Ferramenta oficial da Strategyzer](https://www.strategyzer.com/library/innovation-project-scorecard), com link para o PDF do instrumento.
- [Explicação da Strategyzer](https://www.strategyzer.com/library/innovation-project-scorecard-evidence-trumps-opinion): uso em apresentações para investimento, acompanhamento de sprints e avaliação do projeto a qualquer momento; alinhamento estratégico, redução de riscos e potencial da oportunidade.
- [Força da evidência](https://www.strategyzer.com/library/business-testing-is-your-hypothesis-really-validated): o tipo e a quantidade de evidência importam; relatos e ações reais têm forças diferentes.

O PDF oficial consultado em setembro de 2026 tem uma página. Sua estrutura é resumida abaixo em palavras próprias, sem reproduzir o formulário.

## O que o instrumento oficial examina

| Bloco | Dimensões do instrumento | Pergunta de análise |
|---|---|---|
| Alinhamento estratégico | identidade da organização; orientação de inovação; patrocínio da liderança | Há coerência estratégica e apoio para executar a ideia? |
| Potencial da oportunidade | retorno esperado | Há base para estimar o valor da oportunidade? |
| Desejabilidade | segmento; proposta de valor; canais; relacionamento | O público tem o problema, percebe valor, pode ser alcançado e mantém relação com a solução? |
| Capacidade de entrega | recursos; atividades; parceiros | A organização consegue criar e entregar a solução? |
| Viabilidade econômica | receitas; custos | Existe evidência do mecanismo econômico e de seus custos? |
| Adaptação ao contexto | indústria; mercado; tendências; forças macroeconômicas | A ideia resiste às mudanças do ambiente? |

Na área de redução de riscos, o instrumento apresenta uma escala de 0 a 5 que progride de ausência de evidência até comportamento real de mercado. Os marcos intermediários distinguem relatos, reações diante de artefatos e ações com compromisso crescente. A escala não é uma taxa de sucesso do teste nem uma probabilidade estatística. O alinhamento e o retorno também são julgados por força do suporte; consulte o PDF oficial para aplicação literal.

## Adaptação institucional

Em serviço público, operação regulada ou melhoria interna, preserve a pergunta de cada bloco e declare as traduções. Exemplos possíveis, sujeitos ao projeto:

| Bloco original | Tradução possível | Cuidado |
|---|---|---|
| Segmento e proposta de valor | usuários/agentes afetados e melhoria observável na jornada | Uso obrigatório não demonstra preferência ou benefício. |
| Canais e relacionamento | acesso, comunicação, suporte e continuidade da jornada | Entrega de mensagem não comprova compreensão ou ação. |
| Recursos, atividades e parceiros | capacidade técnica, operação, governança e dependências | Protótipo funcional não comprova operação sustentada. |
| Receitas e custos | valor institucional, custo total, economia e efeitos adversos | Não chame economia projetada de receita observada. |
| Forças externas | obrigações legais, regulação, segurança, acessibilidade e infraestrutura | Registre riscos específicos como linhas adicionais, sem atribuí-los ao instrumento original. |

Se uma dimensão oficial não fizer sentido, marque `não aplicável` e justifique; se fizer sentido mas não houver dados, marque `sem evidência`. Uma adaptação pode usar níveis qualitativos ou uma rubrica numérica própria, desde que documentada antes da avaliação. Não compare diretamente notas de rubricas diferentes.

## Uso por fase

| Fase | Evidência que pode entrar | Conclusão que ainda exige cuidado |
|---|---|---|
| Descoberta | problemas, contexto, entrevistas, observação do processo atual | Não atribuir efeito a uma solução ainda não testada. |
| Definição | hipóteses, desenho do valor, protótipos e restrições | Não pontuar intenção como adoção. |
| Experimentação | Test Cards, medidas e Learning Cards, com amostra e versão | Não generalizar um teste formativo curto para população. |
| Piloto e adoção | comportamento, resultados operacionais, custos e guardrails | Não extrapolar além da população, janela e versão observadas. |

O scorecard registra **quanto se sabe em cada dimensão**, enquanto os cards e relatórios preservam o detalhe de cada teste. Um gate pode requerer evidência específica independentemente de qualquer pontuação agregada.

## Títulos e chaves do conteúdo canônico

Ao preparar o JSON para renderização, mantenha o título legível e informe `section_key`
no campo `data` do bloco correspondente. As três seções obrigatórias do contrato são:

| Título no documento | section_key |
| --- | --- |
| Alinhamento e oportunidade | `alignment_opportunity` |
| Redução de riscos | `risk_reduction` |
| Próximo gate | `next_gate` |

Fontes examinadas, mapa documental e leitura entre fases continuam úteis conforme o
caso; seus títulos não criam novas chaves obrigatórias. Esta tabela documenta o contrato
existente, sem mudar a escala, a rubrica ou criar uma média geral.
