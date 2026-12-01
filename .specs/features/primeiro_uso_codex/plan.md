# Verificação de versão no primeiro uso no Codex

**Approved**: 2026-12-01 - user: "aprovado"

## Problem

No piloto com sandbox `workspace-write`, o script recebe a identidade da conversa,
mas falha com `PermissionError` ao reservar uma tentativa em `~/.cache/eric-skills`.
A falha encerra a execução antes da leitura do catálogo, inclusive quando há uma
cópia válida no cache. A rede dos comandos também pode estar indisponível.

No primeiro uso de uma skill no Codex, a pessoa recebe o resultado da consulta
quando há um catálogo válido. Se a consulta falhar, recebe um aviso de que a versão
ficou sem confirmação e pode seguir com a tarefa. A mesma conversa reaproveita a
tentativa enquanto o registro temporário estiver disponível.

## Shape

Reutilizar a CLI, a reserva atômica, o cache de 24 horas e a distribuição
compartilhada. A escolha do diretório e a leitura do catálogo ficam no script
canônico, acessível pelos testes de sessão e de distribuição.

1. A instrução em `_SHARED/atualizacoes.md` (exists) orienta a chamada da skill na primeira tarefa e define o aviso para consulta indisponível.
2. `_DESIGN_SYSTEM/scripts/check_updates.py` (exists) identifica a conversa e a instalação. Para a identidade Codex, consulta um marcador legado válido, se houver, e reserva novas tentativas em um diretório privativo na raiz temporária padrão do sistema. Se essa raiz estiver inacessível, tenta a área temporária disponível ao processo.
3. `_DESIGN_SYSTEM/scripts/check_updates.py` (exists) lê o catálogo em cache dentro do prazo ou tenta a consulta remota permitida pelo ambiente. Atualiza o marcador e emite o resultado da primeira tentativa.
4. `_TOOLS/sync_shared.py`, `_TOOLS/build_catalog.py` e `_TOOLS/build_dist.py` (exists) propagam a correção e o guia para as 14 skills e geram os pacotes correspondentes.

```mermaid
flowchart TD
    A["1. _SHARED/atualizacoes.md (exists)"] --> B["2. check_updates.py identifica e reserva (exists)"]
    B -->|Nova combinação| C["3. check_updates.py consulta e registra (exists)"]
    B -->|Tentativa existente| D["check_updates.py retorna 0 sem mensagem (exists)"]
    C --> E["check_updates.py emite resultado ou aviso (exists)"]
    A --> F["4. sync_shared.py, build_catalog.py e build_dist.py (exists)"]
    C --> F
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | A chave continua sendo a identidade da conversa e o caminho real da instalação, conforme AD-006. |
| stored data | Novos marcadores do Codex recebem outro diretório. O script reconhece marcadores legados válidos por leitura. O catálogo e seu prazo continuam no cache do usuário. |
| readers | O script distribuído seleciona o diretório pelo prefixo da identidade efetiva. Usuários das 14 skills recebem o guia atualizado. |

```mermaid
erDiagram
    CONVERSA ||--o{ TENTATIVA : identifica
    INSTALACAO ||--o{ TENTATIVA : compoe
    TENTATIVA }o--o| CATALOGO : consulta
```

New: diretório interno para os marcadores do Codex. A chave e o formato v1 continuam válidos.

```mermaid
stateDiagram-v2
    [*] --> started : reserva exclusiva
    started --> checked : comparacao concluida
    started --> unavailable : consulta indisponivel
```

## Surface

None - a CLI preserva os argumentos, os padrões e os códigos existentes, incluindo
`--once-per-session`, `--session-id`, `--catalog`, `--refresh` e `--strict`.
Em caso de catálogo indisponível, a primeira tentativa retorna 0 com aviso e a
repetição retorna 0 com saída vazia.

## Landing

None - a localização do marcador é interna e descartável. A compatibilidade de
leitura com o diretório antigo permite a retomada de conversas existentes sem
reescrever os marcadores.

## Criteria

### S1: Primeira consulta no sandbox do Codex (P1)

**Acceptance Criteria**

1. WHEN o Codex iniciar uma combinação nova de conversa e instalação com o cache do usuário somente para leitura e um diretório temporário gravável THEN o script SHALL reservar a tentativa fora da instalação e do cache do catálogo, usando a identidade efetiva `codex:...`.
2. WHEN o Codex encontrar um catálogo válido no cache com idade inferior a 24 horas THEN o script SHALL comparar a skill com esse catálogo sem acesso à rede e registrar `checked`.
   - Catálogo com 23 horas e skill atualizada → comparação confirmada; catálogo que acaba de completar 24 horas → tenta a fonte remota.
3. IF a fonte remota e o cache válido estiverem indisponíveis THEN o script SHALL retornar 0, registrar `unavailable` e informar que a versão ficou sem confirmação.
   - Rede bloqueada e cache ausente → aviso; rede bloqueada e cache expirado → aviso, sem confirmar a partir do cache vencido.
4. WHEN a mesma sessão e instalação forem usadas de novo, inclusive em processos concorrentes ou numa retomada com o mesmo identificador THEN o script SHALL executar no máximo uma consulta e retornar 0 com saída vazia nas repetições.
   - Tentativa anterior `checked`, `unavailable` ou interrompida em `started` → repetição silenciosa; outra conversa ou instalação → nova tentativa.
5. WHEN houver um marcador legado válido da mesma combinação no cache do usuário THEN o script SHALL reconhecer a tentativa e retornar 0 com saída vazia, mesmo com o cache somente para leitura.
6. IF o diretório temporário não puder ser usado com segurança para reservar uma tentativa THEN o script SHALL retornar 0 com aviso de que a versão ficou sem confirmação, sem gravar dentro da instalação.
   - Falta de acesso → aviso; diretório controlado por outro usuário ou redirecionado por link simbólico → recusa, sem gravar no destino.

### S2: Distribuição e compatibilidade (P1)

**Acceptance Criteria**

7. WHEN o Claude Code ou outro host usar uma identidade explícita alheia ao Codex THEN o script SHALL continuar reservando no cache do usuário, inclusive se `CODEX_THREAD_ID` estiver presente no ambiente.
8. WHEN a pessoa executar uma consulta manual THEN o script SHALL ignorar os marcadores de conversa, e `--refresh` SHALL continuar ignorando o cache do catálogo.
9. WHEN o catálogo estiver indisponível no primeiro uso THEN o guia das 14 skills SHALL orientar um aviso ao usuário e a continuação da tarefa, reaproveitando esse resultado na conversa.
10. WHEN os canais de distribuição forem conferidos THEN as verificações de sincronização, fontes, catálogo, canais e pacotes SHALL retornar 0 com o script e o guia atualizados nas 14 skills.

## Out of scope

| Excluded | Why |
| --- | --- |
| Alterar permissões do Codex ou a configuração de rede do usuário | A skill deve operar com as permissões disponíveis, conforme observado no piloto. |
| Pré-carregar automaticamente o catálogo ou instalar atualizações | O cache segue sendo preenchido pela consulta autenticada existente, sob as permissões do ambiente. |
| Recoletar os pilotos completos e retomar o item 6 | A verificação desta correção cobre seu fluxo de primeiro uso. As rodadas anteriores seguem as decisões da AD-009. |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Marcador temporário | Usar a área temporária privativa do usuário, com diretório reutilizável entre processos da mesma conta. | O sandbox observado permite escrita temporária. A deduplicação depende de o sistema conservar o marcador. | n |
| Cache de catálogo | Reutilizar a cópia existente dentro de 24 horas, inclusive com acesso somente para leitura, ou usar HTTPS quando permitido. | Mantém a validade atual sem exigir permissões adicionais para executar a tarefa. | n |
| Prova no host | Exercitar a CLI no sandbox com catálogo local para testar escrita e deduplicação. Provar ausência de rede e validade do cache com testes controlados. | Evita depender da disponibilidade do GitHub para verificar os resultados. | n |
| Versões | Incrementar o patch dos pacotes afetados pela correção compartilhada. | O ajuste preserva o contrato público da CLI. | n |

**Open questions:** none - escolhas técnicas registradas acima para revisão do plano.

## Sources

- `_EVALS/primeiro-uso/resultados.md`, com o resultado e as limitações observadas no Codex.
- `.specs/STATE.md`, AD-006, AD-007 e AD-009.
- `_DESIGN_SYSTEM/scripts/check_updates.py`, `_SHARED/atualizacoes.md` e `_TESTS/test_session_updates.py`.
- [Implementação do sandbox do Codex](https://github.com/openai/codex/blob/main/codex-rs/protocol/src/permissions.rs), para as raízes graváveis temporárias.
