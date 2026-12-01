# Conferir vínculos entre plano e cards

Quando plano de experimentação, Test Cards e Learning Cards estiverem disponíveis em
JSON canônico, confira os vínculos antes de consolidar o conjunto. A conferência não
substitui a validação de cada documento nem julga a qualidade metodológica das evidências.

Na raiz da skill:

```bash
python3 assets/design-system/scripts/check_experiment_bundle.py plano.json test-card.json learning-card.json
```

Informe somente os arquivos realmente disponíveis. O conjunto é aberto por padrão:
referência ausente recebe `incomplete`, exit 0, com ID/versão e arquivo/campo de origem.
Isso significa não verificável no recorte, não que o documento inexiste no projeto.
Use `--closed` somente quando o inventário declarado estiver completo; nesse modo a
mesma referência não resolvida retorna exit 1. Contradições, autorreferência e conflito
de conteúdo para a mesma identidade retornam `invalid`, exit 1. Uso, IO, JSON malformado
ou tipo não suportado retornam exit 2. O comando não grava nem busca outros arquivos.

Cada artefato conserva `metadata.artifact_id` e `metadata.content_version`. A resolução
usa o par exato: `1` não é convertido em `1.0.0`, e versões diferentes do mesmo card
podem coexistir. Cópias com o mesmo conteúdo JSON são deduplicadas; conteúdos diferentes
com o mesmo ID/versão são conflito. Nunca escolha automaticamente a versão mais recente.

Um plano pode declarar prospectivamente:

```json
{"test_card_refs":[{"artifact_id":"TC-01","content_version":"1"}]}
```

Esse campo fica dentro de `metadata`. Sem a lista, o plano antigo continua renderizável,
mas seu vínculo é não verificável na conferência do conjunto. Com `--closed`, esse plano
retorna exit 1 (`refs_not_declared`) mesmo com todos os arquivos presentes: declare
`test_card_refs` para fechar o conjunto, sem tratar o exit como erro do card. Learning Cards mantêm
`metadata.test_card_id` e `metadata.test_card_version` já existentes. Não exija Learning
Card para um Test Card prospectivo nem reprove variação de redação da hipótese.

Entregas isoladas continuam válidas. Validar um Learning Card sozinho não comprova que
o Test Card referenciado está presente. Registre o resultado e os vínculos não resolvidos
na análise, sem apresentar exit 0 de conjunto aberto como certificação de completude.
