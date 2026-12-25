# Changelog

Este arquivo registra mudanças públicas do produto Prumo.

O formato segue, de forma pragmática, a ideia de Keep a Changelog e versionamento semântico.

## [Unreleased]

## [5.97.0] - 2026-12-25

### Changed
- **A linha do Prumo 5 passa a morar no branch `v5` (#341)** — esta é a última versão do Prumo 5: a `main` do endereço público vai abrigar outro produto, e quem está no 5 não pode ser arrastado pra lá por um instalador que ainda busca a `main`. Tudo que buscava a `main` pública busca a `v5`: os três manifests de marketplace (`"ref": "v5"`), a checagem de versão do runtime e do `prumo update` (`VERSION` e tarball — que agora extrai em `prumo-v5/`), os instaladores (`prumo_runtime_install.sh`, `prumo_antigravity_install.sh`), o preflight e o manual de update das skills, e as linhas de instalação do README, com os comandos medidos no ensaio da virada: `claude plugin marketplace add https://github.com/tharso/prumo.git#v5` e `codex plugin marketplace add https://github.com/tharso/prumo.git --ref v5`. O id do plugin nos dois hosts é `prumo@prumo-marketplace` (o README trazia um id que falha). O canal declarado pelo `prumo update` vira `latest em v5`. Guard em `test_despedida_v5.py`: varre o que o espelho publica (arquivos lidos do próprio workflow, mais o `README-MIRROR.md` que ele gera) e quebra se algo voltar a levar pra `main` pública — URL raw, tarball, página `blob`/`tree`, manifesto ou instrução de marketplace fora das duas formas medidas.
- **Quem já tem o Prumo instalado fixa a `v5` em três passos (#341)** — remover o marketplace, adicionar pela `v5`, instalar de novo; a receita dos dois hosts está no README (adicionar com `#v5` por cima do marketplace que já existe falha no Claude Code). Sem a linha fixada, depois que a `main` passar ao Prumo novo: no Claude Code, atualizar o plugin traz o Prumo novo; no Codex, a atualização do marketplace falha e o Prumo 5 continua instalado. No Cowork, `tharso/prumo` sem linha passa a abrir o Prumo novo, e fixar a `v5` por lá não foi validado — o módulo `cowork-runtime-maintenance.md` avisa.
- **Espelho: `main` e `v5` no mesmo commit, e só a `main` do repo de desenvolvimento publica (#341)** — as duas refs saem num push atômico, sem `--force`, inclusive no run sem mudança no subset (pra `v5` nascer mesmo assim). O disparo manual a partir de outra branch, que publicaria o conteúdo dela nas duas, agora falha com mensagem antes de tocar no público. O `README-MIRROR.md` gerado passa a contar a verdade da linha: Prumo 5 na `v5`, parado na 5.97.0; Prumo novo na `main`; instalação pela `v5`.

### Added
- **Aviso de sucessão (#341)** — "O Prumo 5 parou nesta versão. O Prumo novo é outro produto e mora no mesmo endereço: https://github.com/tharso/prumo#readme". Chega por dois caminhos, cada um no máximo 1x a cada 7 dias e só com a versão pública confirmada igual à local (pública mais nova, menor — o caso suspeito —, ilegível ou ausente não mostra a frase nem gasta o carimbo): no terminal, pelo banner cache-only de sempre (mesmas supressões — CI, JSON, pipe; carimbo `sucessao_notified_at`); e pro agente que conduz o briefing, no JSON do preflight (`prumo version-check --ensure-fresh`, campo `aviso_ao_usuario`, carimbo próprio). `prumo update` e `prumo update --check` seguem a mesma regra, sem intervalo: mostram a frase toda vez que confirmam a igualdade, em texto e JSON. O carimbo é gravado antes de a frase sair: cache que não grava cala o aviso em vez de repeti-lo a cada comando.

## [5.96.1] - 2026-08-11

### Fixed
- **Copy dos manifests deixou de amarrar o produto a um agente (#337)** — o card do plugin dizia "Transforma o Claude em interface única…" (e o manifest do Codex, "Transforma o Codex"); o `marketplace.json` posicionava o produto "via Claude". O Prumo é agnóstico (skills-first, #77) e a landing já dizia isso — os manifests ficaram pra trás. Copy única aprovada pelo dono em todos os manifests: "Transforma qualquer agente — Claude, Codex ou o próximo — em interface única para capturar, processar, lembrar e cobrar." Guard novo em `test_manifests_copy.py`: descrições idênticas entre os `plugin.json`, positivo "qualquer agente" + negativo de amarração — reintroduzir copy por host quebra a suíte.

## [5.96.0] - 2026-08-11

### Added
- **A última milha do workspace declarada no `prumo update` e diagnosticada no `doctor --host` (#335)** — o incidente de 11/08: `prumo update --yes` fora do workspace levou o runtime a 5.95.0 e deixou o checkout embarcado do DailyLife em 5.94.0, em silêncio — e sessões cloud do Cowork leem o checkout do workspace. Recorte B+C-lite do spec review (4 rounds com o Codex; opção A — registro de workspaces — rejeitada por violar o workspace-first/stateless de 2026-04-22): (B) update bem-sucedido fora de workspace passa a declarar `post_update.last_mile` em texto e JSON, com comando copiável `prumo repair --workspace /caminho/do/workspace` só quando a versão pós-update foi confirmada; (C-lite) `doctor --host` ganha o elo do workspace — `prumo_version` do core × runtime QUE EXECUTA o diagnóstico, estados fechados (`em_dia`/`divergente` com direção preservada/`indeterminado` — malformado nunca vira direção; flat tem precedência e aponta `migrate`), bloco `workspace.core` aditivo no schema v1 (deixa `workspace.skills` livre pra #299). Coerência régua × fonte: o doctor só prescreve comando quando o `prumo` do PATH coincide em versão com o runtime em execução — divergente/ausente/não verificado reporta o achado e suprime a prescrição (`path_runtime_version` visível no JSON). Com `core_ahead_of_runtime` a prescrição é `prumo update` — nunca `repair`, que faria downgrade do workspace pro runtime velho que o próprio achado denuncia (Codex, 335-code-r1).

### Fixed
- **Warning de binário divergente invisível no texto do update (#335)** — `post_update.warning` só existia no JSON; a saída humana escondia exatamente o caso em que o repair usaria a fonte errada. Pior: `repair_suggested` era setado ANTES da guarda, então o texto recomendava `prumo repair` com o binário errado no PATH (achado do spec review, Codex 335-r1). Agora: warning impresso, orientação por causa (guarda do interpretador ≠ guarda do PATH), invariante "versão não confirmada ⇒ zero recomendação de repair na saída inteira" (inclusive na linha do core do #170), e a nota específica da guarda B substitui a recomendação genérica — nunca convivem.

## [5.95.0] - 2026-08-11

### Added
- **Oferta de catalogação para caixas declaradas (#332)** — o briefing deixava a contagem de caixa declarada sem saída ("N em `Clippings/`" e nada mais); agora, contagem > 0 fecha a linha com a oferta de despacho em uma frase. Oferta, nunca ação: sem confirmação explícita, nenhuma escrita e nenhuma leitura de conteúdo da caixa (o marcador segue metadata-rasa até o usuário mandar). Com confirmação, lote único pela máquina de remoção do `inbox-processing.md` — só a máquina é reutilizada; destino e pacote vêm da seção da oferta (destino resolvido pela precedência de roteamento #243 ANTES da oferta, copy nomeando o destino; corte por destino resolvido, não pela fonte: em `Referencias/`, pacote da Biblioteca — convenção canônica `Autor_Assunto_AAAA-MM-DD.<ext>`, frontmatter preservado + `tipo`/`origem` adicionados, `INDICE.md` via lock com a Descrição nascendo do motivo de retenção; em qualquer outro destino, a regra da fonte vencedora, sem convenção nem indexação da Biblioteca; trilha no `REGISTRO.md` antes da remoção); `keep_with_reason` vale item a item — confirmação genérica não compra o motivo (Codex, 332-r1); item sem frontmatter legível, duplicado, ambíguo — ou, no destino Biblioteca, sem motivo — degrada pra proposta individual — o lote nunca age no escuro. O escopo do #245 fica intacto: sem processamento automático e sem ledger. Caso-mãe: 5 artigos parados no `Clippings/` de 27/06 a 11/08, e mais 11 chegando durante a sessão que desenhou a solução. Guards em `test_caixas_declaradas.py` (oferta sem ação, posição na seção dona, escopo reafirmado, degradação, formato na montagem).

## [5.94.0] - 2026-08-03

### Added
- **Evidência nova reabre item suprimido por `cobrar:` (#325)** — o caso-mãe: processo suprimido por `cobrar: 06/08` e a guia de custas chegando por email NO MESMO DIA como item avulso, sem conexão. As quatro regras do grill com o dono (03/08): qualquer evidência reabre (sem juízo de relevância); a evidência **queima a supressão** (o item volta vivo até despacho — `cobrar` é soneca, não cofre); os **três braços** cruzam contra a lista de suprimidos (email, calendário, inbox — lista da semente, zero leitura nova); na dúvida, reabre como **"vínculo possível"**. Persistência por evento no REGISTRO com a data original do cobrar — vale enquanto o cobrar da linha for o mesmo: re-suprimir é UM passo (data nova → evento envelhece sozinho, sem ledger novo). Apresentação com o vínculo visível — reabertura já conhecida no bullet das pendências; descoberta por email/agenda no SEGUNDO tempo (Codex, 325-r1). Onze endurecimentos do review (r1–r4): busca dirigida além da cauda de ~10 linhas (com o identificador do ITEM, nunca o prefixo sozinho); evidência consumida não re-queima — comparação por IDENTIDADE ESTÁVEL (id de mensagem/ocorrência/arquivo), nunca pelo resumo; o gatilho do canais cobre a variante zero-canais e exige evento VÁLIDO na cauda (stale não dispensa a busca); a identidade do item é seção + linha sem markers (a chave nunca inclui o cobrar que a re-supressão altera; colisão na mesma seção mostra ambas); a busca tem teto declarado (20 linhas mais recentes) e, truncado, candidata sem match reabre como 'vínculo possível — histórico truncado' — nunca fica suprimida. Exceção no filtro de F1 paga com podas (cesto fecha em 6805, um abaixo do teto). Guards de posição e da relação de staleness em `test_reentrada_evidencia.py`.

## [5.93.0] - 2026-08-03

### Added
- **O doctor enxerga a store congelada (#324)** — o incidente de 03/08: espelho servindo 5.89.0, runtime atualizável, e o botão "Atualizar" do app desabilitado porque o clone do marketplace estava congelado há 3 dias (`FETCH_HEAD` parado) — a última milha falhando em silêncio. `prumo doctor --host` ganha a checagem de frescor do clone da store ativa: localiza pelo `known_marketplaces.json` (a mesma fonte que o app usa; fallback por varredura da árvore do espelho) e emite veredito fechado `ausente | fresca | defasada | indeterminada` — sem rede nunca vira "fresca". Achado em texto E json (#275), com reparo sugerido na linha (re-sync no app; `prumo update` cobre o runtime). A sonda de rede virou uma ida só ao VERSION remoto com cache-busting (#291), servindo de sonda e de referência. Campos aditivos no `prumo_doctor_host.v1`; host sem store é `ausente` declarado, não erro.

## [5.92.0] - 2026-08-03

### Changed
- **O canais ganha quebra fásica — o protocolo da prova vira satélite de F2 (#323)** — `briefing-canais.md` carregava 27,8 KB integrais em F2, e na execução de 03/08 a prova de predicado (#236), o protocolo de assinaturas e a cardinalidade (#308) não foram acionados — pagos mesmo assim. O bloco inteiro moveu verbatim pro satélite `canais-prova-predicado.md`, que só carrega pelo gatilho do mapa único ("zero suspeito OU validar/registrar assinatura" — a segunda perna é achado do review: sem ela a validação era inalcançável); o núcleo mantém o stub declarado com o princípio de decisão e o dever de degradação. **F2 padrão: 27.818 → 21.966 bytes (−21%)**. Precedência (#243) e defesas de terceiros (#156) ficam no núcleo por decisão declarada (endereço estável; contrato fundante). Registry de invariantes repontado pro dono novo (padrão #304); guard do mapa com a linha nova; o custo da linha no cesto F0/F1 foi pago com podas no próprio SKILL.md (6806 → 6805).

## [5.91.0] - 2026-08-03

### Changed
- **A escada de F1 conhece o runtime embarcado (#322)** — o degrau 1 da escada de transportes vira "runtime alcançável — PATH ou embarcado (Passo 0, `runtime-paths.md`)" e o fallback integral passa a exigir "Passo 0 esgotado": a #302 criou o Passo 0 na fonte canônica, mas a escada — onde a decisão de fato acontece — pulava do PATH direto pro arquivo-semente (a mesma classe da #261: regra sem gatilho na rota não dispara; o ponto cego custou 9 dias de briefings degradados). A espinha aponta junto no gate. Staging de ponte agrupado: inventário conhecido numa chamada, pós-gate noutra — nunca arquivo a arquivo (8 chamadas onde 3–4 bastavam, rodada 18h de 03/08). Catraca 6785 → 6806 (+21, aprovado pelo dono com custo medido antes; poda compensatória: a janela de email de 24h, duplicada, saiu de F1 — o dono é o canais). Guards de posição em `test_espinha_passo0.py`.

## [5.90.0] - 2026-08-03

### Added
- **`cards.json` + `build-cards.mjs` — o decidir vira dados, não código (#321)** — o agente autora um JSON estrito (`prumo_decidir_cards.v1`: `doc` com os 11 campos do documento + `sections` + `points`) e o builder injeta nos marcadores do template, valida com o MESMO `validar()` do `validate-cards.mjs` (fonte única de verdade — zero regra duplicada) e **se recusa a escrever artefato reprovado**. Mata a classe de custo medida no relatório de 03/08: gerador ad-hoc de 22 KB por briefing, 2min04s sem nenhuma chamada de ferramenta (o maior bloco único do relógio) e a maior fatia dos 114k tokens de output. Executa a alternativa que a #287 adiou como decisão de produto — JSON estrito como contrato de autoria, com exemplos e docs convertidos. Os dois placeholders que vivem dentro de string JS (`storage_key`, `report_title`) entram com aspas via o injetor — aspas no valor não quebram mais o documento. Endurecimentos do review (Codex, 321-r1/r2): todo JSON injetado leva escape de `<` (um `</script>` em `link.href` de terceiro fechava o script do template com carimbo de aprovado), valor nenhum entra no comentário do cabeçalho, e a substituição é passada única com callback — valor com cara de placeholder atravessa intacto em vez de receber a substituição seguinte dentro de si. Sem `node`, o `cards.json` continua o artefato de autoria e o caminho manual segue com a validação declarada como não executada (regra da #287 intocada).

## [5.89.0] - 2026-08-03

### Added
- **`prumo doctor --host` — o diagnóstico do host numa chamada (#309)** — sistema, Python vs mínima (o piso da #301), rede (probe que degrada pra `blocked` sem traceback — o host que motivou o comando não tem rede), `prumo` no PATH e executabilidade neste interpretador: rodar o comando JÁ é a prova, inclusive do runtime embarcado via `PYTHONPATH` do bundle. Texto e JSON (`prumo_doctor_host.v1`). O achado do tomllib custou ~7 chamadas de investigação na unha; com isto, custa uma. `--host` é modo explícito: os diagnósticos da #299 (divergência bundle × `.prumo/skills`) entram no mesmo comando depois, sem quebrar contrato. Escopo aprovado pelo dono em 03/08 — trace de fases e bytes-por-fonte ficam registrados na #309, não aprovados por ora.

## [5.88.0] - 2026-08-03

### Fixed
- **"Runtime inalcançável por topologia" era falso — o contrato agora conhece o runtime embarcado (#302)** — o bundle do plugin sempre carregou o runtime completo, e o transporte container→VM existe (provado em 03/08: `tar` → `SendUserFile` → `device_commit_files` → `PYTHONPATH=… python3 -m prumo_runtime`, na VM 3.10 que a #301 destravou). O `runtime-paths.md` ganhou o Passo 0 — esgotar PATH E bundle antes de declarar indisponibilidade, nomeando qual falhou; no macOS (Claude Code, Codex CLI) o runtime instalado responde pelo PATH, sem transporte especial. A matriz por host do `briefing-montagem.md` parou de ensinar o agente a nem tentar: a linha antiga custou três declarações falsas na sessão de 03/08 e nove dias de briefings sem marcação de dia.

## [5.87.0] - 2026-08-03

### Changed
- **Os canais de email foram realinhados ao conector real (#304, #296)** — a escada de formato pedia um "texto puro" que não existe (regra nascida do relatório de 27/07 sem validação contra o conector): agora é `FULL_CONTENT` extraindo só `plaintextBody`, com honestidade de custo (a resposta inline já pagou os dois campos; a economia real é o transbordo pra arquivo + extração dirigida — o caso de 56 KB de 03/08). Anexo decisivo ganhou predicado por capacidade: checar se o conector ativo lê anexo antes de pedir upload (a petição de 03/08 só entrou por upload manual). E o label da Camada 1 ganhou o contrato que a prova de 03/08 exigiu: **nome de exibição, nunca ID** — a doc do conector afirma o inverso do comportamento real; doc de conector não é prova.

### Added
- **Testemunha por cardinalidade — caminho adicional pra `VAZIO CONFIRMADO` (#308)** — total declarado por fora da busca (`list_labels`) + busca de assinatura **VALIDADA** devolvendo exatamente esse total = conjunto completo, janela aplicada por último, localmente. Pré-condições do review, inegociáveis: assinatura já VALIDADA (sobre query sem prova de vida, vazio não é evidência — a busca por ID de 03/08 teria promovido falso-negativo a confirmado) e reconciliação **por identidade** na granularidade de mensagem (IDs distintos = `messagesTotal`, pertencimento por `labelIds`, busca de reconciliação sem predicado temporal). Tira do limbo permanente a assinatura que voltava à fila todo briefing desde 31/07.

## [5.86.0] - 2026-08-03

### Changed
- **A `decidir` passou a dar baixa no ledger na mesma rodada — depois do move confirmado (#303)** — o despacho criava item na pauta e linha no registro, mas nenhum passo escrevia no `_processed.json`: cada rodada aumentava a dívida do Inbox4Mobile (15 → 20 inconsistências entre os relatórios de campo de 31/07 e 03/08), e a salvaguarda #212 disparava todo briefing, indefinidamente. O passo novo fecha o ciclo em par com a #297 (a outra metade: o transporte da remoção física) — e na ordem certa, apontada pelo Codex no review: primeiro o move confirmado do original, a baixa junto dele; baixa antecipada fabricaria exatamente o inconsistente que a #212 flagra (item some do preview com o arquivo ainda na pasta).
- **Arquivo grande não entra inteiro — codificado no `load-policy.md` (#306)** — o padrão que viabilizou o briefing de 03/08 (panorama de 93,9 KB, registro de 83,6 KB, thread de email de 56 KB e 2,1 MB de PDFs consumidos por extração dirigida) virou regra explícita: acima de ~20 KB, só o recorte útil entra no contexto — por shell onde houver, ou por leitura delimitada das APIs do host onde não houver (a regra é o recorte, não a ferramenta). Antes era sabedoria de sessão — cada agente redescobria, ou pagava o preço.

## [5.85.0] - 2026-08-03

### Changed
- **A conta do índice reconhece ficha pela convenção de nome, não por lista de exclusão (#305)** — a semente de 03/08 mandou reindexar 4 arquivos que não são ficha de fonte (uma auditoria interna, uma pesquisa autoral do dono, um índice de reuniões, um módulo de procedimento): a lista fixa (`INDICE.md`, `WORKFLOWS.md`, `EMAIL-CURADORIA.md`) vazava pra qualquer vizinho novo, e indexá-los sujaria a biblioteca. Ficha agora se reconhece por `Autor_Assunto_AAAA-MM-DD.<ext>` — a mesma convenção de roteamento que o perfil já usa — em `referencias_convencao.py` (módulo folha), consumida pela conta de reindexação; os 4 casos reais viraram teste. O acervo **mantém** deliberadamente a exclusão própria de infraestrutura: ele é o navegador do material solto, e esconder não-fichas lá esconderia exatamente o que ele existe pra mostrar.
- **Na rotação do REGISTRO, o tamanho vence a idade (#307)** — `max_items` (50) e `archive_age_days` (30) eram insatisfazíveis juntos acima de 50 linhas recentes: a trava de idade vencia sempre, a execução real de 03/08 moveu 9 de 117 linhas, e a família ficaria "pendente" todo briefing, indefinidamente — só o calendário fazia a fila andar. Decisão do dono: acima do teto, as mais velhas saem até caber, mesmo recentes; a idade segue como gatilho complementar abaixo dele. Uma passada converge, e "pendente" só aparece quando há de fato o que mover.

## [5.84.0] - 2026-08-03

### Fixed
- **Um import derrubava o runtime inteiro no host mais usado (#301)** — `commands/update.py` importava `tomllib` (stdlib só a partir do 3.11) no topo do módulo, `commands/__init__.py` puxa o update na carga do pacote, e a VM do Cowork desktop fornece Python 3.10: **todo** comando morria num `ModuleNotFoundError`, inclusive `briefing`, `seed`, `start` e `repair`, que nunca leem TOML. O efeito ficou nove dias invisível — `last-briefing.json` travado em 25/07 com briefings acontecendo por leitura direta, porque cada agente concluía "runtime inalcançável" e seguia sem ele; o relatório de campo de 03/08 provou por transferência + stub que esse import era o único bloqueio. O import virou adiado, dentro das três funções que realmente leem TOML (extraídas para `update_sources.py` — o arquivo estava colado no teto da catraca, primeira parcela da #281); o `prumo update` — único consumidor de TOML, e que nem se aplica no Cowork, onde a VM não tem rede — ganhou gate com mensagem legível e `exit 2` em vez de traceback; e a carga do pacote ganhou piso de versão com erro claro pra host abaixo da mínima. Guard de AST garante que `tomllib` nunca volta ao nível de módulo.

### Changed
- **Python mínimo formal: 3.10, com o CI rodando a suite inteira na mínima (#301)** — decisão do dono em 03/08: os hosts reais de uso são Cowork desktop e Codex, e o Cowork fornece 3.10 — enquanto o runtime declarava `>=3.11` e o CI só testava 3.11: verde sem dizer nada sobre o host real. `requires-python` desceu pra `>=3.10`, o ruff acompanhou (`target-version = "py310"`), e a matriz do CI ganhou Ubuntu + 3.10 rodando os 1349 testes — sem esse job o suporte seria acidental e a próxima feature 3.11+ quebraria de novo em silêncio. Os módulos de teste do update declaram o pulo na mínima (o contrato do update em 3.10 é o gate de mensagem legível, testado); o quality gate segue medindo só no 3.11 canônico, porque cobertura flutua entre versões pelos branches version-dependent.

## [5.83.2] - 2026-07-31

### Fixed
- **O update do Cowork parou de reportar sucesso atualizando a store errada (#276)** — `collect_roots` procurava por diretórios chamados `cowork_plugins`, que é o arranjo de até março/2026. A store do Cowork atual é `~/.claude/plugins/` e não tem nenhum diretório com esse nome: ela era **estruturalmente invisível**. Pior que não funcionar, o script imprimia "marketplace alinhado" depois de atualizar a legada — e quem lia concluía que o problema tinha sido resolvido, com o checkout que importa parado. O cabeçalho culpava a camada ("alcança só checkouts git locais, camada 3"), mas a store unificada **também** é checkout git local, com `.git`, remoto e HEAD rastreável: a limitação nunca foi de camada, era de padrão de busca. Agora cada store aparece **nomeada e classificada** (ativa ou legada), a legada continua sendo atualizada mas o relatório declara que isso não muda o que o Cowork carrega, e a ausência da store ativa sai com **código 3** em vez de zero — em texto e em JSON. Quando ela não é encontrada, o script aponta o reparo real da camada 5 (re-adicionar o marketplace como `owner/repo`) em vez de deixar o leitor achando que o trabalho acabou. E ganhou **contrato de veredito**: um estado só, calculado antes de qualquer serialização, que texto e JSON projetam igual — `ok` (0), `simulacao` (0, e o veredito diz que nada foi escrito), `sem_store` (1), `so_legada` (3), `ativa_falhou` (4). O último é o que faltava: **achar não é atualizar**, e store ativa com checkout ausente ou com `git` falhando continuava saindo zero. Antes, texto e JSON até discordavam entre si — sem store nenhuma, um saía 1 e o outro 3. Nova flag `--plugins-root` para topologias fora do default. Verificado na máquina real: encontra a ativa e a legada, e as distingue.

## [5.83.1] - 2026-07-31

### Fixed
- **A bandeira do botão parou de contradizer o contador (#294)** — o botão de ação renderizava o `⚑` olhando só `a.requires`, enquanto o contador de pendências já respeitava `act.requires && !act.default` desde a #246. O resultado: um card com `default` mostrava `Descartar⚑` e o painel dizia zero pendências. Cosmético no efeito, corrosivo no hábito — o documento contradizia a própria legenda e treinava o usuário a ignorar a bandeira, que é justamente o sinal de "isto aqui precisa que você escreva algo". Achado num briefing real, verificado ao vivo antes e depois, e agora com guard amarrando as duas expressões.

## [5.83.0] - 2026-07-31

### Fixed
- **O nó do Inbox4Mobile: um dono para o formato, e a limitação declarada (#289)** — com o preview `stale` (índice de 25/07 contra arquivos de 30/07), os 9 itens novos viraram **uma contagem**: sem triagem, sem nomes, sem nada que sustentasse decisão. Duas causas, e nenhuma era o fallback. **Dois donos discordando:** `inbox-processing.md` mandava "mostrar apenas o link e a contagem" enquanto `briefing-montagem.md` exigia "a contagem **e a triagem**, itens numerados" — e a frase de desarme morava no módulo *outro*, sem contra-ponteiro. **Um ponteiro que nunca teria o gerador:** mandava regenerar "pelos paths de `runtime-paths.md`", mas o gerador vive dentro do pacote `prumo_runtime` e `Prumo/scripts/` não é populado por instalador nenhum — em host sem runtime o passo era impossível, e o texto não dizia isso. Agora o formato tem **um** dono, o passo de regeneração aponta o comando (`prumo inbox preview`) e declara o limite, e a degradação virou honesta: a classificação passa a ter **dois ramos** — com evidência sai `P1/P2/P3` como sempre; sem evidência (só nome e `mtime`) a prioridade sai **`não determinada`**, a ação só quando o nome a sustentar, e uma linha declara que a classificação é por nome. Os dois ramos entregam triagem **numerada**: o fallback degrada a certeza, nunca a entrega. Sem essa bifurcação o módulo proibiria inventar prioridade num passo e a exigiria no seguinte — a mesma forma do bug que ele conserta. O corte entre os ramos é **evidência material do item**, nunca frescor da fonte: metadata (nome, tipo, tamanho, `mtime`, fingerprint, URL do índice) não distingue um `IMG_1234.jpg` urgente de um print de meme. No mesmo movimento, o `ASSERT` do core parou de condicionar o link do preview à existência do **índice** e passou a exigir o **HTML utilizável** — o frescor compara mtimes e nunca conferia se o arquivo existia, então o contrato mandava linkar um fantasma. A exceção no ASSERT que o relatório propôs foi recusada: ele proíbe **abrir bruto**, não classificar — triagem por nome sempre foi permitida, e é obrigatória.
- **Cache-busting já na primeira ida, sem runtime (#291)** — em 30/07 a primeira consulta ao `VERSION` público devolveu 5.18.0 com o core em 5.78.0; o protocolo do remoto suspeito re-tentou e recebeu 5.80.0. Funcionou, e custou **duas idas à rede** no caminho que já é o mais lento. No caminho sem runtime não há cache a proteger — o agente busca uma vez por execução, sem cache agent-owned — e o CDN já mentiu em dois casos registrados. O caminho com runtime não muda: lá quem faz a rede é o CLI, com cache de 24h. **Catraca 6.753 → 6.759 (+6)**: a primeira redação custava +30 por carregar a justificativa em prosa, que foi para o `DECISIONS.md`, onde ela pertence.

## [5.82.0] - 2026-07-30

### Fixed
- **A verificação de cards do `decidir` parou de pedir um browser que não precisa existir (#287)** — a instrução mandava contar `<article class="card">` **renderizados**, e essa string aparece **uma única vez** no arquivo gerado, dentro do template literal: um `grep` devolve 1 com 29 cards ou com zero. Lida ao pé da letra, ela embutia execução de JS — e foi assim que um briefing real gastou **186 segundos** (28% do relógio) em `npm i playwright` mais o boot do Chromium, contra um contrato que já dizia, no topo da própria skill, que "o agente **não renderiza** nada". A skill agora **proíbe explicitamente** instalar browser, runtime ou dependência durante o briefing: "se houver browser" significa aproveitar um que já exista, nunca fabricá-lo. Sem `node` no host, a entrega sai com a validação declarada como não executada — degradação honesta vale mais que instalação silenciosa.

### Added
- **Validador de cards, offline e em milissegundos (#287)** — `skills/decidir/validate-cards.mjs` avalia `SECTIONS` e `POINTS` num contexto `vm` sem `process` nem `require` — que **não é fronteira de segurança**, e o cabeçalho do script diz isso: o artefato é escrito pelo agente, não por terceiro, e o `vm` aqui reduz acidente, não hostilidade — e confere o que engole cards **antes** de eles sumirem: tag fora da allowlist ou `<` solto nos campos de markup, `sec` que não existe em `SECTIONS` (esse card some em **silêncio**, sem erro e sem console — `if (!pts.length) return;`), id ou chave de ação repetida, `conteudo_b64` com a quebra de 76 colunas do `base64` do GNU. A troca de fundo é atacar a **causa** em vez do sintoma: barrada a tag crua na origem, o engolimento não acontece. A allowlist é pequena mas não vazia — `<span class="ref">` e `<span class="q">` são do exemplo canônico do produto, e um scanner que banisse todo `<` reprovaria a própria documentação.
- **O template avisa quando a conta não fecha (#287)** — rede de última instância: se algo escapar da validação prévia, a página comparava nada e ficava plausível, só que faltando itens. Agora ela mostra em vermelho quantos cards não renderizaram e pede a regeneração, em vez de entregar triagem incompleta com cara de completa. Verificado ao vivo: um `<title>` cru engole 2 de 3 cards e o aviso aparece.

## [5.81.0] - 2026-07-30

### Fixed
- **O primeiro tempo do briefing ganhou fronteira observável (#284)** — o briefing de 30/07 levou 11 minutos e o dono ficou **os 11 minutos sem nada na tela**: os dois tempos foram compostos e entregues juntos no fim. O contrato existia desde a #196 (*"o primeiro tempo sai antes de qualquer resultado de email/calendário"*), mas sem forma verificável — e o auto-relatório daquele briefing chegou a **certificar conformidade** auditando a numeração contínua 1..29, que é verdadeira e irrelevante: prova que os números não reiniciaram, não que houve **duas entregas**. Guardrail sem dente perde para o impulso de juntar tudo e entregar bonito, e perde em silêncio, porque quem viola é quem reporta. Agora um `ASSERT` do core proíbe qualquer chamada Gmail/Calendar antes de o primeiro tempo ter sido **ENTREGUE**, com a frase de fechamento promovida de copy a **marcador de protocolo**. A fronteira é a primeira chamada de canal — o único evento que existe no transcript —, e o preflight de versão fica de fora por construção, porque `WebFetch` não é canal. O ASSERT mora no core, não no módulo, por razão de mecanismo: a seção `## Guardrails` entra sempre em F1, antes que os canais possam abrir, enquanto o `briefing-montagem.md` só carrega quando a montagem começa — proibição que morasse lá seria lida depois de o estrago poder ter acontecido. **Catraca 6.699 → 6.753 (+54)**, contrato novo com teto autorizado pelo dono antes da medição e custo medido antes do commit. **Entrega em duas etapas:** esta é a proteção textual — o ASSERT sempre carregado, a redação corrigida e os guards estáticos. A verificação COMPORTAMENTAL (um auditor que leia o transcript e prove que a entrega aconteceu antes da chamada) fica para a #286: ela é um parser específico do host, com delimitação de sessão e classificação de ferramenta, e mereceu ciclo próprio em vez de carona.


## [5.80.0] - 2026-07-29

### Added
- **O `Prumo/AGENT.md` passou a declarar que é gerado (#279)** — a porta canônica do workspace, primeiro arquivo que qualquer agente lê, não avisava que o `prumo repair` a **move para backup e regenera do zero** a cada troca de versão. A assimetria estava invertida na superfície: os três ponteiros da raiz (`CLAUDE.md`, `AGENT.md`, `AGENTS.md`) — declaradamente descartáveis — são atualizados por mescla que **preserva bloco custom**, enquanto o arquivo canônico, o mais provável de alguém querer ajustar à mão, era o único sem proteção e sem aviso. Agora o topo diz que é gerado, por qual comando, e **para onde levar o que é seu**: o `MAPA-AUTORAL.md`, que sobrevive ao repair (#241). Avisar do perigo sem dar alternativa faria a pessoa parar sem saída e editar mesmo assim — por isso o ponteiro é parte do contrato, não enfeite, e a variante curta (que custaria 12 palavras em vez de 25) foi recusada com o número na mão. **Catraca 6.674 → 6.699 (+25)**, contrato novo aprovado pelo dono com o custo medido antes da decisão, não estimado.

## [5.79.0] - 2026-07-29

### Fixed
- **O manifesto do snapshot passou a provar o próprio mapeamento (#265)** — `_validate_candidate` conferia existência da cópia, digest e UTF-8, mas nunca que o nome achatado correspondia ao caminho original. Uma adulteração **coerente** — `files` e `digests` consistentes entre si, com o nome trocado — passava na validação e fazia o campo `previous_copy` apontar para um arquivo inexistente. Não é vetor prático de dano (exige editar o backup à mão), mas `previous_copy` é a promessa "a cópia está aqui", e promessa tem que ser verificável, não só plausível.
- **O índice do acervo ganhou o mesmo teto por arquivo da coleta (#265)** — quando havia curado ausente, o índice calculava o digest de **todo** `*.md` sob `Arquivo/Acervo/` sem limite de tamanho, enquanto a coleta dos curados respeitava `MAX_FILE_BYTES` desde sempre. Um acervo com arquivos grandes fazia o ritual pagar leitura integral deles só para decidir se um sumiço tinha sido arquivamento. Acima do teto o arquivo não entra no índice — e portanto não rebaixa alerta, que é o comportamento seguro.

## [5.78.0] - 2026-07-29

### Changed
- **A Parte 2 do core parou de manter uma segunda lista do que os módulos cobrem (#269)** — três rituais (Briefing, Inbox, Update de versão) carregavam abaixo do ponteiro um bloco "Esse módulo cobre:" enumerando o escopo do módulo apontado. Enumeração sem dono e sem guarda só pode envelhecer: o ponteiro é atualizado quando o módulo muda, a lista abaixo não. **A do briefing já tinha envelhecido** — descrevia o escopo pré-#180, citando "curadoria em camadas" e a janela de 24h, que desde a rota fásica moram no `briefing-canais.md`. A convenção certa já era maioria no próprio arquivo (cinco dos oito rituais são só "Ler e seguir" + ponteiro) e já estava declarada na camada de módulos desde a #195/#180: *"a lista canônica virou o mapa; este módulo NÃO mantém segunda enumeração"*. Conferido bullet a bullet antes de apagar — todo o conteúdo está nos módulos apontados, e no caso do update **com mais precisão**: o core comprimia a regra em "Nunca usar WebFetch para aplicar update", enquanto o `version-update.md` distingue aplicar update (proibido) de comparar versão (legítimo e esperado). Apagar melhorou a exatidão, não só encurtou. Rota do briefing inalterada em 6.674 — a Parte 2 está fora do cesto sempre carregado, medido e não presumido.

## [5.77.0] - 2026-07-29

### Fixed
- **O diagnóstico voltou a funcionar no layout antigo, e a escrita lá passou a mandar migrar (#268)** — o guard que pergunta "isto é um workspace do Prumo?" olhava `.prumo/`, caminho que **só existe no layout nested**. No flat a infra mora em `_state/`/`_logs/` e o core na raiz, então a resposta era sempre "não" e `prumo sanitize` saía com erro em workspace legítimo — enquanto o `/fim`, depois da #263, passou a **recomendar** justamente essa sanitize. O painel recomendando o que a ferramenta recusava. O defeito vem da #179 e ficou invisível porque nenhum teste atravessava a porta pública: os testes de flat chamam `build_plan()` direto. Consertar o guard revelou o resto: **39 pontos do runtime escrevem em `.prumo/` literal** (archive, backups, journal, semente, snapshot dos curados), então abrir a porta faria `prumo seed` criar uma árvore `.prumo/` **dentro** de um workspace flat — os dois arranjos misturados na mesma pasta. Pior, o `prumo update` dispara `repair` sozinho no diretório atual, e o repair força nested: um update de runtime converteria o layout do usuário como efeito colateral. A decisão foi separar as duas metades: **ler funciona, escrever manda migrar**. Diagnóstico da sanitize, status de versão do core e panorama passam a operar no flat; `sanitize --apply`, `prumo seed` e o snapshot dos curados param com uma linha oferecendo `prumo migrate`, e o repair pós-update não roda lá. A trava do snapshot mora dentro da função que grava, não nos dois chamadores, pra que ritual futuro que peça snapshot já nasça protegido.

### Changed
- **O critério de identidade de workspace é assimétrico entre layouts, de propósito (#268)** — no nested, encontrar `.prumo/` basta: é nome exclusivo do Prumo. No flat, marcador canônico é obrigatório, porque `_state/` e `_logs/` são nomes que qualquer projeto pode ter — sem essa assimetria, um `prumo update` rodaria `repair` automático dentro de projeto alheio que tivesse uma pasta `_logs/`. Marcador só vale como arquivo real dentro da raiz: symlink não conta, porque o repair escreveria por ele pra fora do workspace. E `prumo update --check` deixou de imprimir `Core do workspace: n/d (em dia)` quando o core está ausente ou ilegível — ausência não é saúde.

## [5.76.0] - 2026-07-29

### Fixed
- **Rascunho de máquina parou de sujar a quarentena do usuário (#263)** — no Cowork com ponte de dispositivo, `rm` falha com `Operation not permitted`. A #242 resolveu isso pro fluxo do usuário: o destino terminal é `_to_delete/`, que **ele** esvazia à mão. O que só ficou visível depois: **o agente também não consegue limpar os próprios artefatos intermediários**, então cada tentativa de conserto deixava lixo ali — obrigando o dono a garimpar o que ele descartou conscientemente no meio do que a máquina sujou trabalhando. O incidente do índice, sozinho, produziu mais uma pasta desse tipo. Agora existe `.prumo/state/rascunho/`, território declarado do agente: criado **lazy** no primeiro uso, fora do perímetro de leitura (#194/#213), e varrido pela `sanitize` na família nova `agente_rascunho` — `move-to-backup` depois de `ephemeral_days`, **nunca `rm`**, exatamente o padrão que o `decidir_ephemeral` já usava e que funciona sob a ponte. `_to_delete/` passa a declarar no contrato que é **destino de decisão do usuário, nunca subproduto do agente**. O gatilho fica na porta canônica (mapa do workspace): regra que depende de lembrar de abrir o manual já perdeu a briga — **catraca 6.671 → 6.674 (+3)**, aprovado pelo dono.

### Changed
- **A subtree do rascunho é exclusiva (#263)** — ordem de regra só garante disjunção quando todas rodam: com `--rules` isolado, uma fonte duplicada ali cairia em `asset_dedupe` e seria **deletada de verdade**, e um `HANDOVER*` cairia em `handover_legacy`. As duas famílias agora excluem a subtree explicitamente. A unidade de limpeza é o **filho direto**, e diretório só sai quando a árvore inteira está fria — varrer arquivo a arquivo desmontaria uma reconstrução parcial e deixaria casca vazia.
- **`_preserved` passou a proteger por caminho canônico (#263)** — antes protegia por basename e por qualquer componente chamado `logs`, então um rascunho chamado `agent-lock.json` nunca seria limpo, contrariando o contrato de que ali tudo é descartável. Agora só `.prumo/state/agent-lock.json`, `.prumo/state/workspace-schema.json` e `.prumo/logs/**` são preservados.
- **O `/fim` detecta o acúmulo novo (#263)** — sem isso, rascunho envelheceria para sempre sem nunca disparar a superfície que oferece a `sanitize`.

## [5.75.0] - 2026-07-29

### Fixed
- **A faxina parou de "consertar" índice truncado por cima (#261)** — a seção 3 da faxina já comparava as fichas em disco com a tabela do `Referencias/INDICE.md`, mas o reflexo era **adicionar o que faltasse, sem teto e em silêncio**. Depois do truncamento de 27/07 (48 entradas viraram 5), qualquer briefing dos dois dias seguintes — ela roda automática no briefing e no `/fim` — teria reinserido 37 fichas com **IDs novos**, trocado as descrições autorais pelas derivadas do "Por que guardei" e reportado sucesso. A assimetria estava no mesmo parágrafo: entrada sem arquivo tinha cautela declarada ("não remover, marcar, deixar a higiene decidir"); arquivo sem entrada agia na hora. Agora vale a salvaguarda da #212 — estado inconsistente **sinaliza e para**. Duas travas, numa árvore de decisão única (truncamento dispara as duas, e duas sirenes pro mesmo incêndio treinam a ignorar alarme): **lacuna de ID** pelo rodapé `proximo-id` da #244 (`slots = N-1`; ID ≥ N não preenche lacuna porque o rodapé é sugestão; duplicata conta uma vez), acima de `referencias_id_gap_alert_pct` (default 50); e **volume**, a partir de `referencias_bulk_reindex_at` (default 5) fichas fora da tabela — N fichas fora de uma vez não são "N fichas novas". Índice sem rodapé pula só a primeira trava: **ausência de rodapé nunca é alarme por si**. Abaixo dos limiares a faxina reindexa e passa a **nomear** cada ficha adicionada, porque perder UMA linha é indistinguível de ficha nova pela diferença de conjuntos — mas trivial pro usuário, o único que sabe que aquilo é de fevereiro. E o texto diz **suspeito**, nunca "dano confirmado": nenhuma porcentagem lê intenção, e apagar uma seção de propósito produz o mesmo observável.
- **A higiene ganhou o outro lado da fronteira (#261)** — a faxina detecta e para; quem resolve é a higiene, que até agora não sabia sequer detectar índice truncado. Novo check 9: refaz a conta, nomeia as fichas fora da tabela, consulta a cópia em `.prumo/backups/curated/` (#262) e oferece **restaurar preservando IDs e descrições originais**; sem cópia, avisa em voz alta que recriar dá IDs novos e descrições derivadas. Terceira saída sempre disponível: **"a remoção foi deliberada"** — e ela **grava estado**, senão o mesmo bloqueio voltaria na rodada seguinte: `<!-- lacunas-conferidas: L/S -->` (fração exata; percentual arredondado faria 101/200 e 100/200 empatarem em 50% e o crescimento passar calado) e `<!-- fichas-fora-conferidas: a.md, b.md -->` (por nome; contagem não distingue a ficha aceita fora da ficha nova de amanhã). Só o que cresce além do aceito volta a alarmar. A higiene refaz a conta com os thresholds **efetivos**, não com os defaults — senão o bombeiro chega e discorda do alarme. **Nunca reinsere sozinha** — foi exatamente o reflexo automático que teria cimentado o dano.

### Added
- **Regra de escrita em arquivo curado (#261)** — `references/escrita-curada.md`: acrescentar é a operação sancionada; reescrever o arquivo inteiro é exceção que exige ler a versão atual inteira na mesma sessão, e no `INDICE.md` acontece **sob o lock** da #244, adquirido durante a janela inteira (ler e escrever em momentos diferentes sem lock reabre a corrida que a #244 fechou). A #244 **continua valendo** onde ela nasceu: o append lê só a última linha. O documento declara também o que ele NÃO é — não há trava mecânica, porque o Prumo não tem gancho na ferramenta de escrita do agente hospedeiro.
- **Gatilho na rota, com custo aprovado (#261)** — a regra 6 do core ganhou uma linha apontando a política. Política condicional sem gatilho não dispara: pra saber que precisa carregá-la, o agente teria de já conhecê-la. **Catraca 6.642 → 6.671 (+29)**, contrato novo aprovado pelo dono em duas parcelas: +10 do ponteiro e +19 do contrato de consumo (abaixo).
- **`referencias_id_gap_alert_pct` (50) e `referencias_bulk_reindex_at` (5)** — nono e décimo thresholds, na disciplina da #258: fonte única, paridade travada por teste, transporte na semente, override com vocabulário controlado.

### Changed
- **O briefing passou a LER a decisão do índice (#261)** — transportar sem consumir não vale nada. O gate de capacidade do `briefing-estado.md` aceitava runtime anterior (mesmo `schema_version`, sem o bloco novo) e a família 3 da faxina mandava apenas comparar conjuntos — o ponto cego é **índice truncado sem nenhuma ficha órfã**. Agora o gate exige `indice_referencias.schema`, o frescor por fonte cobre `INDICE.md` e o manifesto de `Referencias/` (truncar depois do `prumo seed` invalida a decisão, em vez de a semente seguir "fresca" com `decisao: ok`), e a família 3 lê a decisão: `bloquear` = pendente e **proibido reindexar**, quem resolve é a higiene. Sem o bloco, o fallback confere a coluna `Arquivo` **e** a lacuna do rodapé.
- **A decisão do índice viaja pronta na semente (#261)** — `local_panorama.indice_referencias` carrega `proximo_id`, `lacunas_pct`, fichas sem entrada e a decisão (`ok` / `reindexar` / `bloquear`) com as razões. Sem isso o agente refaria a aritmética a cada briefing, e duas projeções do mesmo cálculo divergem — o bug da #195 em outra roupa. Sem runtime, o `faxina.md` replica o algoritmo em texto; limitação nomeada, não maquiada.

## [5.74.0] - 2026-07-29

### Added
- **O insubstituível passa a ter cópia — snapshot de arquivo curado (#262)** — em 27/07 uma sessão reescreveu `Prumo/Referencias/INDICE.md` com escrita **integral** querendo acrescentar quatro linhas: 48 entradas viraram 5, e o dano ficou **invisível por dois dias**. As descrições eram autorais, escritas ao longo de cinco meses, e sobreviveram por acidente — vinte minutos antes, outra operação tinha copiado o conteúdo do índice pro frontmatter das fichas. A prioridade dos backups estava invertida: `.prumo/backups/` cobria `setup/`, `runtime-migrate/`, `repair-version-bump/`, `relocate-skills/`, `perfil-hygiene/` e `sanitize/` — **todos disparados por comando do runtime**, ou seja, tinha cópia justamente do que o produto sabe recriar sozinho. Agora existe o scope `curated/`: cópia integral de PAUTA, INBOX, REGISTRO, IDEIAS, dos módulos do `Agente/`, do `INDICE.md`, do `EMAIL-CURADORIA.md` e **das fichas**, com retenção pelo `backup_expiry_days` que já existia e poda pelo caminho da `sanitize`. A lista **compõe** `authorial_relative_paths()` em vez de duplicá-la, e as fichas entram por **regra**, não por nome congelado. O snapshot roda no `prumo seed` **e** no `prumo briefing` — são rotas independentes, e é a do `seed` que o Cowork usa (#216), o host onde o incidente aconteceu. Nunca levanta: falha de I/O é reportada e o ritual segue.
- **Alerta de encolhimento por classe de vigilância (#262)** — no momento do snapshot, cada curado é comparado com a cópia anterior e o encolhimento além de `curated_shrink_alert_pct` (default 40) é **reportado nominalmente**, com os dois tamanhos e o caminho da cópia de onde restaurar. Reporta, não barra: nesse ponto a escrita já aconteceu, e o produto não tem gancho na ferramenta de escrita do agente hospedeiro — prometer bloqueio seria promessa que ele não pode cumprir. Para não virar ruído que ensina a ignorar alarme, a vigilância é por **natureza do arquivo**: `PAUTA`/`INBOX`/`REGISTRO`/`IDEIAS` são **de fluxo** (existem pra ser drenados — a rotação da faxina encolhe por contrato) e não alarmam; `PROJETOS.md` é **híbrido** e mede só fora dos blocos `prumo:pulso`, que o `projetos --sync` reescreve por desenho (#201); o resto é **acumulativo** e alarma.

### Changed
- **`curated_shrink_alert_pct` entra nos thresholds da faxina (#262)** — nono threshold, na mesma disciplina da #258: fonte única em `faxina_thresholds.py`, paridade travada por teste contra a tabela do `faxina-thresholds.md`, override do usuário em `Prumo/Custom/rules/` pelo vocabulário controlado.

## [5.73.0] - 2026-07-28

### Fixed
- **Zero silencioso vira estado declarado — prova de predicado de busca (#236)** — `from:me newer_than:4d` devolveu `{}` no briefing real de 27/07 enquanto existia mensagem com `SENT` em `labelIds` DENTRO da janela: o conector não resolve o alias `me`, o vazio foi lido como "não tem nada", e a regra que existia pra cobrir esse braço estava morta desde que foi escrita. O defeito não é de um operador — é de classe: **query que volta zero tem duas causas indistinguíveis** (não há nada / o predicado não foi resolvido), e tratar a segunda como a primeira produz silêncio confiante sobre conteúdo que existe. Agora `briefing-canais.md` tem o protocolo **"Prova de predicado de busca"**, com resultados fechados em dois eixos: três estados da **assinatura** (`VALIDADA` | `FALHA` | `INCONCLUSIVO`) mais **`VAZIO CONFIRMADO`** — resultado da resposta deste briefing, alcançado por varredura exaustiva com o predicado aplicado localmente, e que **não** valida a assinatura (varrer não prova nada sobre o conector). Cada um com porta de entrada explícita; validação **por testemunha** — mensagem cuja metadata prove o predicado por conta própria, porque controle amplo não prova nada e **query nunca é testemunha de si mesma**; **assinatura** com escopo explícito (host/conector + conta + classe do argumento), então `from:me` reprovado **não** reprova `from:<endereço>` e validação não atravessa host; varredura exaustiva definida (paginar até o conector declarar fim — cursor ausente mantém `INCONCLUSIVO`); orçamento com teto por assinatura **e** global; e **degradação nomeada por braço** na linha de cobertura. O veredito é registrado em `EMAIL-CURADORIA.md` → "Compatibilidade da busca", alimentada **só por evidência do conector**, nunca por conteúdo de mensagem — o produto guarda o protocolo, o workspace guarda o fato local. Completude segue dona de `briefing-montagem.md` (braço declarado não impede marcar o dia; braço calado, sim).

### Changed
- **Endereços pessoais fora do módulo canônico (#236)** — `briefing-canais.md` listava as 4 contas de email do autor em texto fixo, num módulo que vai para **todo** usuário do Prumo. A fonte agora é `EMAIL-CURADORIA.md` → "Contas monitoradas", e conta que o conector não alcança fica declarada como limitação em vez de sumir em silêncio. Guard novo reprova qualquer endereço concreto em `skills/` fora da lista de exemplos ilustrativos.

## [5.72.0] - 2026-07-28

### Fixed
- **Semente transporta os thresholds EFETIVOS da faxina (#258)** — o bloco `faxina` da semente carregava só `stale_days_threshold`, sempre o default, **ignorando o override do usuário** em `Prumo/Custom/rules/faxina-thresholds.md`: o pré-cálculo de processados contava pelo default mesmo com customização, e o doc de thresholds precisava carregar em TODO briefing pro agente ter os outros números (foi por isso que o corte D2 da #228 teve de ser revertido no gate). Agora: `faxina_thresholds.py` é a fonte única em código dos **8 thresholds**, com **paridade travada por teste** contra a tabela do doc; o override é lido com **vocabulário controlado** (chave fora da lista ou valor inválido → ignorados **e reportados** em `ignored_keys`, nunca adivinhados); a semente transporta `thresholds` + `thresholds_source` + `override_keys` + `schema` versionado, e o pré-cálculo usa o efetivo. O `briefing-estado.md` lê da semente e o doc **entra na rota sem semente, com schema desconhecido ou com override divergente** (nesse caso o bloco `faxina` inteiro é invalidado: recompor e recontar) — o remendo "recalcular quando o efetivo divergir do declarado" morreu por construção. **Catraca: 6.941 → 6.642** (aperto aprovado pelo dono).

## [5.71.0] - 2026-07-27

### Changed
- **Dieta do briefing, fase 2: rota 7.795 → 6.941 sem perder contrato (#228, cortes aprovados pelo dono)** — com a régua honesta da #248, a medição seção a seção mostrou onde estava o peso. **(D1)** A **seção de roteamento por intenção** do `dispatch.md` (tabela + fallback) sai da abertura: é consultada **depois** que o usuário fala. Só vale porque **a porta declara a leitura parcial** — manda ler o dispatch até a seção de roteamento, e o instrumento conta exatamente a mesma fatia; **teste novo compara as duas declarações** (a primeira versão deste corte media menos do que o agente pagava — gaming pego no gate). **(D2 — revertido no gate)** tornar `faxina-thresholds.md` condicional se mostrou perda de contrato: a semente transporta só `stale_days_threshold`, não `max_items` nem `diario_expiry_days` — a checagem das cinco famílias da faxina ficaria sem número. O arquivo segue carregando sempre. **(D3)** As **4 regras de invocação** do runtime saem das "Regras rápidas" da porta — pagas na abertura de TODA sessão — e passam a morar no `runtime-consumo.md`, carregado antes de rodar comando; mover ≠ deletar, com **registro origem→destino em teste** (exige a regra presente no dono novo E ausente na porta). **(D4)** Regra 18 do core compactada (o procedimento detalhado já mora no `briefing-canais.md`). **(D5)** Enxugo de prosa nas regras 16/17 e nos rótulos do manifesto. **Teto intermediário registrado:** o alvo histórico de 4.999 **não é perseguido além daqui** — o que sobra no cesto é contrato que vale o peso, e cortá-lo moveria instrução para longe do momento em que ela salva a execução.

## [5.70.0] - 2026-07-27

### Changed
- **Decidir: motivo padrão no descarte e pendência visível antes do copiar (#246, P6 do épico #240)** — feedback do dono depois de despachar 28 cards: *"por que raios o motivo é obrigatório pra descartar algo? E, se é obrigatório, isso deveria ser informado na interface"*. O aviso ⚑ existia no clique, mas nada impedia copiar o relatório com pendências — a fricção caía vinte minutos depois, no chat. Agora: ação pode trazer **`default`** (o `discard` leva `"não interessa mais"`), e o relatório carrega **`default_used` + `resolved_detail`** com o valor concreto — sessão nova não adivinha qual era o padrão, e `comment` fica reservado ao texto autoral (comentário digitado sempre vence). `keep_with_reason` **só** ganha default quando o card já exibe **motivo e tag concretos** (sem os dois, `requires_missing` manda — a ficha canônica exige perguntar). O bloco do relatório mostra **"N itens com detalhe pendente"** antes do botão Copiar respostas. E o rigor passa a ser **proporcional ao risco**: descarte de **linha de pauta** é reversível e registrado (`confirma? não`); descarte de **item de inbox** mexe em arquivo real e segue a máquina de quarentena (`confirma? sim`). Testes **comportamentais** (recusa do Codex a assert de substring pra estado JS): o harness executa as funções reais do template via `node` e decide pelo JSON.
## [5.69.0] - 2026-07-27

### Added
- **`prumo repair` avisa quando o mapa perde caminho (#247, P7 do épico #240)** — o repair regenera o `Prumo/AGENT.md` do template quando há drift de versão; o que o usuário tivesse adicionado ao `## Mapa do workspace` sumia com backup silencioso ("backup que ninguém lê é lixo com data"). Agora a saída do comando lista **nominalmente** os caminhos que estavam no mapa anterior e não aparecem no regenerado, com o backup e o destino certo: `Prumo/Agente/MAPA-AUTORAL.md`, que sobrevive ao repair (#241). Comparação por **identidade de path** (primeiro caminho entre crases do bullet): release que muda só a DESCRIÇÃO não dispara alarme; o aviso relata o observável e **não atribui autoria que o runtime não conhece**. Mapa ausente ou heading duplicado é fail-safe (repair completa, sem aviso falso). Lógica em `canonical_diff.py` — módulo novo, mantendo a fiação no `repair_workspace()` em duas linhas.
## [5.68.0] - 2026-07-27

### Fixed
- **Próximo ID do índice de referências sem colisão (#244, P4 do épico #240)** — em 27/07 um agente leu 32 linhas do `INDICE.md`, viu ID 24 e assumiu 25; o índice já ia a 34 e **dez fichas nasceram colidindo** (corrigido à mão). Não era descuido: é a contradição entre "leia arquivos grandes em pedaços" e "apende numa sequência global". Agora o índice nasce com rodapé `<!-- proximo-id: N -->` (última linha — o agente lê UMA linha em vez do arquivo inteiro), e o procedimento trata o rodapé como **sugestão, nunca oráculo**: sonda `| N |` antes de escrever em **todo** caminho, incrementando até achar livre. Sem rodapé, o fim do arquivo é **semente** (nunca máximo global — a faxina agrupa o índice por temas depois de 30 entradas) e o rodapé é reposto na mesma edição. Concorrência com **lock atômico de verdade** (achados do Codex): `mkdir` da folha (sem `-p`, com os pais criados antes) no escopo `Prumo/Referencias/INDICE.md` — releitura antes de escrever é check-then-write e saiu do contrato; **sem shell, não escreve** (ID adivinhado é o bug original). Liberação **move, nunca deleta** (`rmdir` travaria o índice pra sempre no host que proíbe deleção, #242), com a regra de colisão da quarentena; **sem retomada automática por idade** — lock presente aborta e avisa, com a linha pronta pro dono liberar.
## [5.67.0] - 2026-07-27

### Added
- **Caixa de entrada declarada: o briefing conta o que apodrece (#245, P5 do épico #240)** — 30 itens parados 5 meses numa rota morta e 10 num clipper desde junho (com duplicata byte a byte) porque só o `Inbox4Mobile/` era contado. Agora o usuário marca pastas com `(caixa de entrada)` no `MAPA-AUTORAL.md` — segundo marcador da **lista fechada** do contrato do mapa (o resto da nota segue não-instrução; match exato: "antiga caixa de entrada" não ativa nada). O marcador traz **exceção delimitada** à guarda "nunca contagem": pasta marcada autoriza **contagem da listagem plana + metadata rasa (nome e mtime)** — inventário e idade do mais velho —, **nunca conteúdo**. O briefing conta no estágio local e apresenta em uma linha; a `higiene` sinaliza caixa com item mais velho que 14 dias. **Escopo honesto:** inventário e cobrança — nenhum processamento automático, `_processed.json` segue contrato exclusivo do `Inbox4Mobile/`, e caixa de terceiros nunca é reorganizada. Bootstrap do ciclo resolvido (achado do Codex): a gramática dos marcadores (dona: `load-policy.md`) carrega em F2 **antes** do gate que depende dela. Cesto neutro: a linha nova do manifesto foi paga com enxugo de prosa no mesmo arquivo (7.795 → 7.794).

## [5.66.0] - 2026-07-27

### Added
- **Precedência de roteamento: uma escala declarada em vez de três fontes empatadas (#243, P3 do épico #240)** — o incidente medido em 27/07 (3 artefatos do mesmo artigo espalhados por 2 diretórios em 3 horas, por obediência à fonte errada; 30 itens parados em 5 meses numa rota morta) não foi improviso: era empate real. Agora a Camada 3 do `briefing-canais.md` é a **dona única** da escala — **contrato autoral do usuário** (arquivo apontado por `(contrato: <path>)` no `MAPA-AUTORAL.md`; abre em F2, nunca na abertura) → **`EMAIL-CURADORIA.md`** (config específica de email, #201) → **`PERFIL.md`** (regra global) → **`AGENT.md`** (descreve destinos, nunca decide contra os degraus acima); empate de cobertura, ganha a fonte mais específica. Fontes divergentes: o agente segue a mais forte **e menciona a divergência em uma linha**, sem travar o fluxo. O marcador `(contrato: …)` entra na **lista fechada** de marcadores reservados do mapa autoral (o resto da nota segue livre e não-instrução; match exato). Os demais módulos **apontam** pra escala — nenhuma cópia (guard). Decisão do dono: o produto declara a precedência, não a regra de organização autoral (essa fica no contrato de cada usuário).

## [5.65.0] - 2026-07-27

### Added
- **Mapa autoral: pastas do usuário sobrevivem a update/repair e entram no perímetro (#241, P1 do épico #240)** — a garantia pedida no relatório de 27/07 ("evitar que uma atualização do Prumo desfaça a arrumação"): o usuário declara pastas autorais em **`Prumo/Agente/MAPA-AUTORAL.md`** (`Agente/MAPA-AUTORAL.md` no flat) — arquivo **authorial**: esqueleto criado no setup (runtime e caminho manual geram o MESMO esqueleto, paridade travada por teste), nunca sobrescrito, e o `repair` preserva byte a byte e **reporta** ausência sem recriar (deletar o mapa é decisão do usuário). Os caminhos declarados **somam-se ao perímetro de leitura**: frase única no builder propaga a todas as portas/wrappers (invariantes novos na coleção única, dois layouts), o arquivo entra na lista fechada de abertura (core, Passo 1 do dispatch, Camada 1 do load-policy) e no manifesto com o gatilho novo **`sempre (autoral)`** — conta no cesto quando presente; ausência tolerada pelo audit (mapa deletado ≠ instalação quebrada; `sempre` puro segue fail-closed). Contrato de consumo no `load-policy.md`: só backticks é caminho, inválidos (absoluto, `~`, URI, `.`, `..`, glob) ignorados e reportados, tudo dentro da raiz, symlink pra fora não segue, **só leitura e listagem plana** (declarar não autoriza indexar nem escrever), exclusões fixas valem mesmo declaradas (`_to_delete/` inclusive); delegação leva os caminhos autorais no prompt. Catraca: **7.696 → 7.795 (+99, teto de +100 aprovado pelo dono)**, recibo do instrumento oficial no PR.

## [5.64.0] - 2026-07-27

### Fixed
- **Termômetro da rota recalibrado — dispatch.md deixa de ser gasto invisível (#248, decisão do dono)** — o `AGENT.md` gerado manda ler `dispatch.md` (1.189 palavras) na abertura, mas o cesto `briefing_f0f1_words` só somava linhas F0/F1 do manifesto do `briefing/SKILL.md` — e o dispatch não estava lá: palavras obrigatórias antes do primeiro dado custavam zero na planilha ("dieta por esconder o bolo atrás da balança", achado do Codex no design review do épico #240). Agora: linha F0 `sempre` do dispatch no manifesto e baseline **recalculado pelo instrumento oficial: 6.493 → 7.696** — correção de MEDIÇÃO, não contrato novo (o gasto sempre existiu; o alvo 4.999 da #228 segue, sobre régua honesta). A regra da catraca no `CLAUDE.md` ganhou o caso correspondente (sobe por contrato aprovado OU recalibração aprovada, sempre com DECISIONS + teste). A CLASSE do furo fechou com teste: **toda leitura obrigatória de abertura do `AGENT.md` gerado tem de estar no cesto** — um `opening_read` novo fora do manifesto quebra o CI, não vira gasto invisível de novo.

## [5.63.0] - 2026-07-27

### Changed
- **Remover do inbox nunca mais é deletar — quarentena `_to_delete/` universal (#242, P2 do épico #240)** — bug real de 27/07: no Cowork a ponte de shell proíbe deleção (`PermissionError: Operation not permitted`) e o fallback documentado mandava "solicitar a permissão do runtime; tentar novamente" — beco sem saída, com o arquivo preso no inbox pra sempre (30 itens acumulados numa rota morta desde fevereiro). Agora: (1) **máquina de remoção** por item — confirmar → registrar no REGISTRO **com o destino planejado** → mover → verificar → baixa no `_processed.json` (`reason: movido para quarentena`; o legado `fallback sem deleção física` segue válido); falha vira `REMOCAO_FALHOU`, sem retry cego; (2) destino **parametrizado pela ação**: retenção durável (`archive`/referência movem o próprio arquivo pro destino final) ≠ quarentena `_to_delete/<AAAA-MM-DD>_<escopo>/` na raiz do workspace (`discard` e original já materializado noutro canal) — em TODO host, inclusive onde `rm` funciona (decisão do dono: um contrato só, sempre reversível); (3) **`_to_delete/` é quarentena do USUÁRIO**: o Prumo nunca lista, indexa, conta em briefing/faxina/acervo, nem esvazia; colisão ganha sufixo determinístico, retry é idempotente, symlink move o link; (4) regra de sequência de arquivamento: **mover primeiro, editar depois** — nunca "escreve cópia nova, apaga a velha" (falha no meio deixava o arquivo duplicado em dois diretórios); (5) faxina segue **apenas sinalizando** processados-inconsistentes (#212 mantida) — a oferta confirmável de mover pra quarentena mora na `higiene`, **sem backup duplicado** (a quarentena já é a operação recuperável); (6) ASSERT do core recontratado 1:1 ("deletar" → "remover" — cesto neutro: rota segue **6.493**, recibo no gate). Conformidade: **C5 evoluído em vez de cenário-gêmeo** — o replay ganha op `move` (nunca sobrescreve; validação pelo pai + `lstat`, sem seguir symlink terminal), `allow_delete=False` simula a ponte do Cowork (PermissionError) e devolve o **trace** das ops; o oráculo exige quarentena datada com bytes idênticos + trilha mencionando o item + baixa no `_processed.json`, reprova **delete+recriação pelo trace** e, no negativo, reprova cópia ou marcação sem confirmação; 7 variantes pareadas, guards textuais anti-regressão (`test_quarentena_contracts.py`). Design fechado em 3 rodadas de review com o Codex antes do código.

## [5.62.0] - 2026-07-27

### Changed
- **Quatro contratos do relatório de 27/07, decididos pelo dono em perguntas didáticas** — (B1) **formato na leitura de corpo de email**: texto puro primeiro, `FULL_CONTENT` só se não bastar, `htmlBody` de newsletter descartado (um corpo completo custou 24 KB — 7% do briefing — pra duas linhas úteis); (B2) **política de cobertura de email FIXA em três braços** (1ª página de não-lidos + buscas dirigidas por item quente da PAUTA + **respostas ao que o usuário enviou desde o último briefing** — braço novo pedido pelo dono, com o cuidado do alias `from:me` quebrado, #236) e cobertura **declarada em uma linha** — antes cada execução decidia onde parar em silêncio (201 threads, ~30% cobertos); (B3) **"tem shell" ≠ "tem internet"**: em Cowork, WebFetch antes de `curl` e falha de rede escala o transporte em vez de virar "não consegui checar"; (B4) **descoberta sem listar a raiz** (layout nested): as pastas do Prumo são `Prumo/` e `.prumo/` — a primeira listagem não passa mais pelo acervo pessoal do usuário (~160 entradas pagas antes do mapa no caso real); no flat os arquivos moram NA raiz e a cláusula é omitida. Catraca ajustada 6.401 → 6.493 (+92 de contrato novo aprovado — a catraca desce por corte e sobe só com aprovação explícita; registro no baseline).

## [5.61.0] - 2026-07-27

### Changed
- **Fase 2 da dieta: cortes C1–C6 aprovados pelo dono — rota do briefing 6.788 → 6.401 no pior perfil (#228)** — (C1) as **9 regras de consumo do JSON do runtime** (`state_flags`, `degradation`, `selection_contract`, fabricação proibida, kickoff...) saem das "Regras rápidas" da porta e dos wrappers — que pesavam na abertura de TODA sessão — e ganham dono único: **`runtime-consumo.md`**, carregado quando um comando do runtime realmente roda; porta e wrappers apontam (o par "start-json" segue não-unificado, decisão do dono na #179). (C2) A árvore ASCII do core encolhe pra top-level + ponteiro — o próprio core já declarava o `## Mapa do workspace` da porta como fonte de navegação; eram dois desenhos do mesmo workspace em F0. (C3) Descrições da tabela de comandos enxutas (estrutura intacta — é a fonte do parser). (C4) Prosa da seção de intenções compacta. (C5) "Leitura sob demanda" da porta sem qualificadores repetidos. (C6) Dispatch dos wrappers com gancho de 60 chars (a descrição completa mora no SKILL.md). **Catraca desceu: `briefing_f0f1_words` 6.788 → 6.401.** Alvo 4.999 segue na #228 — o restante mora nas regras transversais do core (reescrever contrato é decisão do dono).

## [5.60.0] - 2026-07-27

### Fixed
- **Update de produto funciona em QUALQUER instalação — transporte universal do espelho (#232, pedido do dono)** — dois transportes estavam quebrados pra usuário final: (1) instalação vinda do **cache do plugin** sem a versão nova no cache morria num beco ("atualize o plugin no host e rode o setup de novo" — o caso real da máquina de referência); (2) instalações pip/pipx/uv mandavam `pip install --upgrade prumo-runtime` — **pacote que não existe no PyPI** (404): falha hoje, e **dependency confusion** no dia em que alguém registrar o nome. Agora: o plano cai no **tarball do espelho público** (mesma fonte do install-script) com staging validado — extração com filtro de segurança (path traversal/links rejeitados), `pyproject`+`VERSION`+árvore conferidos, versão do artefato EXATAMENTE a anunciada pelo plano (mismatch em qualquer direção aborta com 'rode de novo') — e reinstala **preservando o gerenciador** da instalação atual (uv/pipx/pip do mesmo Python); método desconhecido re-executa o install-script (deixa marker e estado conhecido). A validação pós-update compara contra a **versão do artefato instalado** (não o que o binário diz de si mesmo) e só então roda o `repair` que propaga core+skills+wrappers pro workspace. Guard anti-registry: nenhuma combinação de plano emite comando de registry público. `PRUMO_UPDATE_ARCHIVE_URL` (env) permite teste hermético com tarball local.

## [5.59.0] - 2026-07-27

### Added
- **`PACKAGING.md` — a próxima divergência de empacotamento será decisão, nunca acidente (#181, M4 do épico #177)** — tabela artefato → superfície (source / espelho público / store do host / wheel `_bundled` / workspace) → forma (completo | stub | gerado em build | gerado por template) → sincronizador (hatchling, mirror workflow, host install, `install_skills`/`repair`, `generate_adapter_templates.py`); skill × módulo por superfície (8 skills top-level; faxina/sanitize/doctor são módulos de intenção, #172; `start` é comando de runtime, skill removida na #134); core vendored declarado como stub-ponteiro. Anti-apodrecimento: `test_packaging_doc.py` valida o doc contra `plugin.json`, a árvore `skills/`, o marker real do stub e os sincronizadores citados — doc que mente quebra o CI. **Recibo final do épico** (critério 6): rota do briefing **15.336 → 6.334** palavras (perfil Claude Code) / **6.788** (pior perfil), medido pelo instrumento oficial nos dois estados; medição extra com PERFIL sintético de ~1.256w confirma a aritmética (7.540 medido).

## [5.58.0] - 2026-07-27

### Changed
- **Higiene: a voz vem do PERFIL, não de script (#180 PR12, opção B do dono)** — as 6 linhas `**Tom:**` com fala roteirizada viraram `**Intenção:**` (o que comunicar: tempo parado com número, vigência sem acusação, custo de fila, dois lados sem arbitrar, custo de contexto, alvo inexistente sem culpar estilo) + **1 exemplo por detecção rotulado** `Exemplo (voz Equilibrada — não é script):` — a voz real vem de `Prumo/Agente/PERFIL.md` (Direto, Equilibrado, Gentil ou o do usuário); seis sessões com a mesma frase decorada é telemarketing, não parceria. Grep-guard trava o rótulo e proíbe a volta do `**Tom:**` (`test_higiene_voz.py`).

## [5.57.0] - 2026-07-26

### Changed
- **Briefing: rota FÁSICA — cada material carrega na fase que o usa (#180, M3 do épico #177)** — a rota real tinha chegado a **15.336 palavras** antes do 1º dado do usuário (cada fix textual de 5.34→5.56 somou peso). Agora: o `briefing-procedure.md` vira **espinha** (identidade, ordem, gates) e o detalhe mora em módulos de fase — `briefing-estado.md` (F1: 3 transportes da semente, faxina #217, filtro de cobrança), `briefing-canais.md` (F2, carregado ANTES de abrir Gmail/Calendar: DAG, Camada 1 #210 com oráculo, defesas #156, Inbox4Mobile A/B, predicados), `briefing-montagem.md` (F3: dois tempos #196, escape, variantes, divergência #211, decidir automático #218, fechamento e marcação #214) e `version-preflight.md` (F1 enxuto: transporte+comparação+severidade+#215; o `version-update.md` de 1.797w só carrega quando a oferta aciona). A **Pré-carga da #195 é EMENDADA**: a lista canônica única virou o **`## Mapa de carregamento por fase`** do `briefing/SKILL.md` (tabela parseável que o `briefing_route_audit` lê em modo manifest). Core em F0 **até `# Parte 2`** + seção `## Guardrails` em F1 (staging por marcador, arquivo intacto). **Wrappers:** `CLAUDE.md` vira perfil **minimal** sem bloco de dispatch (host com plugin registry; decisão do dono de 16/07) — `AGENT.md`/`AGENTS.md` seguem full (hosts sem registry dependem do contrato e do dispatch); transição via repair testada (autoral byte-idêntico, porta completa, idempotente). Template EMAIL-CURADORIA embutido deletado (dono único: `file-templates.md`). Guards migrados com **registro origem→destino** (`GUARDRAIL_OWNERS`). **Rota medida: 15.336 → 6.334 palavras no perfil Claude Code (−58,7%)** — o perfil Codex CLI (AGENTS.md full) soma ~450w e o PR11b medirá o pior perfil no gate; o teto histórico de 4.999 fica pendente de decisão do dono (o restante mora na porta canônica e no core Parte 1).

## [5.56.0] - 2026-07-26

### Fixed
- **Doctor conhece a store unificada e a camada de sessão da conta (#190)** — o incidente de 15-16/07 provou que o doctor mirava uma store morta e prescrevia reparo que devolvia o catálogo fóssil. Agora: (1) **precedência invertida** (revoga a régua do #146): a store atual é a unificada `~/.claude/plugins`; `~/.claude/cowork_plugins` e os `cowork_plugins` de sessão são marcados **LEGADO morto** e nunca viram alvo havendo alternativa instalada — plugin só no legado ganha diagnóstico próprio; (2) **camada 5 da propagação inspecionada**: o que o registro server-side da conta materializa nas sessões (`<sessão>/<id>/rpm/` + `manifest.json`, layout ancorado na máquina real) — materialização atrás do marketplace vira `session_divergence` nomeada com o `updatedAt` do registro; (3) **prescrição validada em todas as ações de re-add**: remover o marketplace INTEIRO na UI → re-adicionar como `owner/repo` (o formulário atual REJEITA URL raw) → reinstalar → **sessão nova**; com a CLI no PATH, oferece `claude plugin install`; (4) referência de divergência **por elo da cadeia** (sessão × marketplace; checkout × remoto; repo dev fica fora da régua); (5) docs: `cowork-runtime-maintenance.md` documenta as 5 camadas e o quarto modo de falha (registro congelado) onde o #145 documentou os três primeiros; `prumo_cowork_update.sh` declara o escopo (camada 3). 7 testes novos + flip do teste de precedência da era #146.

## [5.55.0] - 2026-07-26

### Added
- **`/fim` enxerga HANDOVERs legados e backups aninhados (#179 PR10)** — `accumulation_signals` ganha `handover_legacy` (HANDOVERs do formato aposentado #68, em `.prumo/state/**` e `_state/**` — contam em QUALQUER idade, diferente das famílias por prazo) e `nested_backups` (backup dentro de backup root), contados pelos iterators públicos da sanitize — read-only e symlink-safe por construção (cadeia limpa validada antes de qualquer travessia). Schema `1.0` → `1.1` **aditivo**. Qualquer um dos dois > 0 já sugere a sanitização. A recomendação do texto agora compõe só as famílias com contagem > 0 — nada de "limpar a poeira técnica (0 backups, 0 efêmeros)" quando o gatilho foi um HANDOVER; o painel (linha 3) mostra as quatro famílias com zeros visíveis. O `/fim` segue detector puro (#126): aponta e delega, nunca executa.

## [5.54.0] - 2026-07-26

### Added
- **Doctor com drift plugin↔workspace, caches enumerados e `--offline` (#179 PR9)** — o doctor agora fecha os três buracos que a série #179 deixou mapeados: (1) **`--workspace PATH`** compara o plugin instalado com o `prumo_version` do core do workspace — as duas pontas da experiência rodando produto diferente viram `plugin_workspace_drift: true` com a ação certa já montada (no smoke real da máquina de referência: plugin 5.33.0 × core 5.49.0, drift que nenhum elo anterior enxergava); (2) **caches enumerados** — `cache/<mkt>/<plugin>/<versão>` varrido em todos os stores (Cowork, sessões, CLI, Codex), cada um com bytes, status (`em_uso` protegido por QUALQUER installPath registrado, não só o mais novo) e **comando de remoção pronto pra colar** — o doctor NUNCA remove (3,1 MB de caches órfãos achados no smoke real); (3) **hash agregado das árvores de skills** (checkout × instalado) — drift de CONTEÚDO com versões iguais (edição à mão, instalação corrompida) vira `skills_content_drift`; (4) **`--offline`** pula toda rede (ls-remote e URL) pra diagnóstico hermético, e marketplace com `source: url` ganha staleness via `VERSION` publicado (timeout 1,5s). `doctor.md` ganha os elos Workspace e Caches no semáforo. 8 testes novos (`test_doctor_drift.py`), incluindo o guard de que o script jamais importa `prumo_runtime` — o doctor diagnostica exatamente o cenário onde o runtime não existe.

## [5.53.0] - 2026-07-26

### Added
- **`prumo seed` — a semente do briefing vira ARQUIVO pra hosts sem runtime (#216, opção b escolhida pelo dono)** — no Cowork o runtime é inalcançável por topologia (VM isolada, spike #205) e o briefing pagava leitura direta integral (50–63k tokens medidos). Agora o runtime da máquina local grava `.prumo/state/local-panorama.json` (escrita atômica via mkstemp; mesmo `local_panorama` da #197/#206 + `payload_completeness` + **`source_mtimes`** — o mtime de cada fonte no momento da geração) e o agente do Cowork LÊ o arquivo. Consumo no Passo 3 com **gate duplo**: capacidade (schema + `outras_secoes`) E **frescor POR FONTE** (mtime gravado × mtime atual via listagem plana — fonte que mudou cai no fallback direto sozinha; as demais seguem servidas). O agente NUNCA escreve o arquivo (estado do runtime, #214). Quem roda: manual, `/fim` sugerindo ou launchd (agendamento é operação da máquina, não produto). `seed` em `SUPPRESS_COMMANDS`. 7 testes + 3 âncoras de guard.

## [5.52.0] - 2026-07-26

### Changed
- **Perímetro de leitura: backups do Prumo fora de qualquer listagem (#213)** — o briefing real de 25/07 listou ~290 entradas de `.prumo/` e a maioria absoluta era `backups/` (~24 KB de JSON inútil por briefing). A regra 2 do perímetro (#194) agora nomeia `.prumo/backups/` e `.prumo/backup/` como snapshots — nunca conteúdo de trabalho — e declara listagem de `.prumo/` rasa por default. Paridade md↔py preservada (invariantes novos em `perimeter_invariants.py`; templates de referência regenerados).
- **Faxina: salvaguarda na poda de processados (#212)** — a poda do `_processed.json` é por IDADE (>14d, como o módulo já mandava); a salvaguarda nova proíbe remover entrada cujo arquivo ainda existe em `Inbox4Mobile/` (estado inconsistente → sinalizar, não podar). Dado real registrado: 0 de 43 entradas removíveis por orfandade — as "órfãs" aparentes estavam legitimamente no `Arquivo/`.

## [5.51.0] - 2026-07-25

### Changed
- **Conformidade do briefing: o pulo silencioso vira violação detectável (#214, #217, #218, #211 — lote B do relatório de execução)** — quatro regras que o briefing real de 25/07 provou serem puláveis sem ninguém notar: (1) **sem runtime NÃO HÁ marcação do dia** — proibido escrever `last-briefing.json` à mão (um agente gravou timestamp INVENTADO fingindo ser o runtime); a ausência é declarada em uma linha e o caminho portátil, se vier, nasce na #216; (2) **a checagem de faxina declara o resultado SEMPRE** — linha obrigatória no primeiro tempo ("Faxina: nada pendente" ou o que foi feito); briefing sem a linha está fora de conformidade; (3) **`decidir` com 6+ acionáveis é GERADO automaticamente** — "oferecer" significa entregar o link pronto, nunca perguntar antes (14 itens viraram opção c) no caso real); (4) **sinal de divergência agenda × email** — calendário vazio + email com hora explícita = aviso em linha própria + oferta de criar o evento (só com confirmação). Guards das 7 âncoras (`CONFORMIDADE_INVARIANTS`).

## [5.50.0] - 2026-07-25

### Fixed
- **Camada 1 do briefing: fim dos 100% falso-positivos por tokenização (#210, P1 do relatório de execução)** — `subject:PRUMO` casava `prumo-dev` e o canal prioritário devolveu 14/14 notificações de CI no briefing real de 25/07, enterrando qualquer captura legítima. Desenho novo (robustecido pelo Codex): `label:Prumo` é o ÚNICO P1 automático (label não tokeniza); a busca por assunto vira **coleta de candidatos** SEM exclusão de remetente (excluir na query amputaria captura legítima antes de o filtro decidir — r1 do Codex) com **pós-filtro EXATO obrigatório** — só vira P1 o token com FRONTEIRA (`(?<![A-Za-z0-9_])(?:PRUMO|INBOX):` — substring pura aceitaria `SUPERPRUMO:`). Reprovado não é descartado: segue pra Camada 2 como email comum. Exemplos canônicos congelados por guard + **oráculo executável** da regra (`test_camada1_post_filter_reference_oracle`).

### Changed
- **Preflight de versão: remoto MENOR que o local é resposta SUSPEITA, nunca "em dia" (#215)** — caso real: o WebFetch do Cowork serviu `5.18.0` quando o público estava em `5.49.0` (~30 versões de cache stale); um agente desatento leria "remoto menor" como "estou em dia" e silenciaria o drift verdadeiro. Protocolo novo no `version-update.md` E NO RUNTIME (r1 do Codex: regra só no texto deixaria o produtor contradizendo o módulo): `ensure_fresh_status` re-busca com cache-busting (`?nocache=` + `Cache-Control: no-cache`); persistindo menor → `remote_suspect: true`, `update_available: null` (nunca false-como-em-dia), `fresh: false`, source `fetched_suspect`, e a versão suspeita NÃO alimenta a severidade do painel (`read_cached_remote_version` → None). 4 testes novos. Guard das âncoras no módulo.

## [5.49.0] - 2026-07-25

### Changed
- **Briefing em DOIS TEMPOS: panorama local imediato, curadoria automática na sequência (#196)** — a dor era o tempo até a primeira resposta; a ideia do dono ("panorama primeiro, pergunta depois") virou a variante automática-com-escape (pergunta bloqueante quando a resposta é quase sempre "sim" só adiciona degrau). O Passo 5 do `briefing-procedure.md` foi remodelado: **primeiro tempo** (abertura, PAUTA com filtro de cobrança, Inbox4Mobile — numerado 1..k, emitido da semente/leitura direta ANTES de aguardar qualquer canal externo — critério estrutural) fecha com aviso de uma linha e **segue sem esperar resposta**; **segundo tempo** (emails curados e depois a agenda — k+1..N, numeração congelada no primeiro tempo, nunca renumera) carrega a proposta do dia, a ponte associativa e a oferta do `decidir` (só ali — precisam do quadro completo). **Escape best-effort declarado**: impede leituras não-iniciadas, não cancela chamada em voo, e NÃO marca `--mark-done` (a prévia pode voltar a cobrar — correto). **Execução adaptativa** (#205: tool calls serializam em todos os hosts medidos): canais em sequência priorizada fail-independent; **paralelismo por subagente DESLIGADO por default** (spawn ~3s; 22–28s por chamada de metadata medidos — capacidade provada, vantagem não). **Matriz por host com aceite por host**: Cowork = dois tempos completo (automático provado ao vivo; transporte por leitura direta — runtime inalcançável por topologia); Claude Code = resposta única provisória até o roteiro automático+escape; Codex CLI = um tempo com oferta; granular por canal externo (0/1/2). **Governança**: regra 12 do core reescrita (revoga parcialmente o "sem blocos progressivos" de #102/#104, MANTENDO numeração única, panorama-base em chat e `decidir` aditivo); ASSERT do Inbox4Mobile redefinido conscientemente ("primeira resposta" → "primeiro tempo", registro do guard atualizado); oferta de update do #174 abre o primeiro tempo; defesas do #156 intactas; decisão completa no DECISIONS.md. `interaction-format.md` declara o dois-tempos como caso canônico da numeração contínua; `skills/briefing/SKILL.md` sincronizada.

## [5.48.0] - 2026-07-25

### Added
- **`local_panorama.pauta.outras_secoes` — seções autorais da PAUTA entram na semente (#206)** — achado do spike #205 em dados REAIS: a PAUTA do dono tem 7 seções e o contrato transportava só as 4 canônicas; "Horizonte (importante mas não urgente)", "Agendado futuro" e "Notas do sistema" (≈22 itens) ficavam invisíveis pra semente enquanto a leitura direta os via — exatamente a divergência entre transportes que a paridade da #196 proíbe. Agora TODAS as seções `## ` não-canônicas viajam em `outras_secoes` (mesma estrutura de item: `text`, `display_text`/`cobrar` esparsos, `visible_today`), na ordem do arquivo; o matcher estrito continua decidindo o que é canônico ("Agendado Futuro" NÃO é engolido por "Agendado" — vem inteiro em `outras_secoes`). Campo ADITIVO: `prumo_local_panorama.v1` mantido (consumidores atuais ignoram o campo novo). Guard de paridade total: soma de itens da semente (canônicas + outras) == leitura direta de todos os `## ` — nada da PAUTA fica fora do transporte. `extract_all_sections`/`section_matches_heading` públicos em `pauta_parsing`.

## [5.47.0] - 2026-07-25

### Added
- **Dieta do briefing, fase 2: o runtime vira a semente do panorama local (#197)** — o agente pagava duas vezes (o runtime montava o painel e o procedure mandava reler `PAUTA.md`/`INBOX.md` integrais mesmo assim) e a "semente em milissegundos" nem existia (`load_inbox_preview` REGENERAVA preview+índice via subprocesso de até 20s a cada briefing). Quatro peças: (1) **`local_panorama` versionado** (`prumo_local_panorama.v1`) no payload do `prumo briefing`: itens da PAUTA por seção — **incluindo `Hibernando`** — com linha integral (`text`), exibição com teto (`display_text`, 200 chars) e **marker de cobrança parseado** (`cobrar.state`: `future|tomorrow|today|overdue|invalid` + `visible_today`, fail-open em marker quebrado); contagem do INBOX; **cauda do `REGISTRO.md`** (ponte associativa, 10 linhas); sinais mecânicos de faxina (linhas da tabela do registro, processados >14d). (2) **`payload_completeness` por fonte** (present/complete/error/mtime) — o consumidor faz fallback POR FONTE incompleta, nunca releitura integral por alerta técnico. (3) **Semente read-only**: `load_inbox_preview` só regenera com `allow_regen=True` (a operação explícita do `prumo inbox preview`); o briefing lê o índice existente e reporta o status por comparação de mtime — enum completo `gerado|stale|ausente|invalido|indeterminado`; qualquer status ≠ `gerado` = fonte incompleta com fallback por fonte (listagem plana e rasa, dentro do perímetro #194). (4) **Oráculo diferencial de paridade** (`test_briefing_seed_parity.py`): a mesma fixture pelos dois caminhos (leitura direta × payload) tem que produzir o MESMO panorama — seções, >3 itens, os 5 estados de cobrança, virada de ano, timezone do workspace, hibernando com `[[conexões]]`, stale/missing do preview e falha por fonte. `adapter_contract_version` → `2026-07-25`. Canônicos sincronizados: Passo 3 do `briefing-procedure.md` (semente-primeiro + os DOIS únicos casos de abrir arquivo bruto: edição e sinalização), `load-policy.md`, `skills/briefing/SKILL.md`. Decisão no DECISIONS.md (estende #104, mantém #148/#195).

## [5.46.0] - 2026-07-25

### Added
- **`prumo sanitize` — executor determinístico da sanitização técnica (#179, épico #177, critério 5)** — o módulo `sanitize.md` sempre foi a superfície do agente (#172) e antecipava o subcomando; agora existe o motor (`runtime/prumo_runtime/sanitize.py` + `commands/sanitize.py`). **Dry-run é o default** (read-only, `--format json` com contrato `prumo_sanitize_report.v1` — o relatório salvo É o plano); **`--apply` executa exatamente o plano aprovado**: exige `--plan plano.json` + `--yes`, re-detecta fresco e compara item a item por fingerprint (regra, path, ação, tamanho, mtime, sha256) — item novo, alterado ou sumido desde a aprovação fica `blocked`, nunca entra de carona; `--rules` filtra o plano (aprovação seletiva), nunca o expande, e `--rules` vazio é erro (exit 2), não "tudo". Sete regras, cada path em NO MÁXIMO uma: `handover_legacy` (formato aposentado #68 → move), `decidir_ephemeral` (>14d → move), `nested_backups` (backup dentro de backup → remove), `expired_backups` (>90d → remove), `legacy_backup_consolidation` (`.prumo/backup/` → `backups/legacy/`), `workspace_cache` (>30d → remove), `asset_dedupe` (fonte com SHA-256 idêntico à vendored e sem HTML vivo referenciando → remove). Backup único do apply em `.prumo/backups/sanitize/<stamp>/` com path achatado `__`; **colisão de nome achatado bloqueia em vez de sobrescrever** (o mapa origem→destino autoritativo é o journal + ARCHIVE-INDEX). Segurança: escopo `.prumo/`+`_state/` validado por item; **symlink nunca é candidato nem atravessado — nem no próprio item, nem em ancestral** (enumerar/ler/hashear/mover/apagar exigem cadeia limpa); `workspace-schema.json`/`agent-lock.json`/logs preservados; `Prumo/` inalcançável; **ARCHIVE-INDEX validado ANTES da primeira mutação** (corrompido → aborta com zero mutação, nunca vira histórico vazio) e escrito atomicamente; **journal write-ahead** (`SANITIZE-JOURNAL.json` no stamp) gravado antes das operações; paths relativos obrigatórios (motor levanta erro em absoluto); `sanitize` em `SUPPRESS_COMMANDS` (nem o banner de update escreve cache num dry-run). Caches de plugin do HOST ficam com o doctor (decisão do dono — #125 intacta). 50 testes TDD em `test_sanitize.py`.
- `sanitize.md` reescrito como wrapper do comando (dry-run → aprovação → apply) com **fallback manual preservado em paridade** (mesmas regras, mesma disciplina — lição da #174).

## [5.45.0] - 2026-07-25

### Changed
- **O core do workspace tem UMA casa (#179, épico #177, critério 1)** — a cópia vendored `.prumo/skills/prumo/references/prumo-core.md` vira **stub-ponteiro** (marcador `<!-- prumo-core-stub: v1 -->`) escrito por `install_skills` após o vendoring; o core canônico da instância é só `.prumo/system/PRUMO-CORE.md` (a casa da allowlist manual, do `parse_core_version` e do `/menu`). A dupla byte-idêntica que a auditoria de 15/07 achou tinha drift latente: o update manual sem runtime só atualizava uma. Propriedades defensivas do stub: sem `prumo_version:` (a validação do Passo 5 do `version-update.md` o reprova como fonte) e sem `## Comandos disponíveis` (`parse_command_table` devolve vazio). Source, plugin instalado no host e `_bundled/` do wheel seguem com core completo (rodam sem workspace); módulos vizinhos seguem completos (#77 intacta). **Migração de graça**: como o install é rmtree+copytree, o primeiro `prumo repair` pós-update converte instâncias legadas.
- **`version-update.md`**: cópia vendored sai da lista de transportes válidos; Passo 5 ganha validação de fonte (header + tabela obrigatórios — stub é reprovado); declarado o efeito: "não existe mais cópia que fica pra trás após o update manual".
- Travado por `test_core_single_copy.py` (5 testes): exatamente 1 core completo ATIVO por workspace (backups legítimos podem guardar cores completos — não contam e o repair não os toca); stub sem versão/tabela; repair converte legado; módulos vendored seguem completos.

## [5.44.0] - 2026-07-25

### Changed
- **Templates do caminho manual agora são GERADOS do builder (#179, épico #177)** — `claude-md-template.md`, `agents-md-template.md` e `agent-md-template.md` eram a 4ª família de projeções das regras de porta, escritos à mão e dessincronizados (Porta curta de 3 linhas vs 17 regras do runtime; fallback chain com `faxina`/`sanitize`/`doctor` como comandos, aposentados na #172, e sem `fim`/`acervo`/`menu`). Novo `scripts/generate_adapter_templates.py` os regrava a partir de `render_root_wrapper`/`render_agent_md` (com placeholders `{{VARIAVEL}}`); artefatos seguem commitados (skills-first) e `test_adapter_templates_sync.py` quebra o CI se alguém editar à mão ou mudar o builder sem regenerar. Bônus de compat: o wrapper manual passa a ter a assinatura `# Prumo Adapter —`, que o `merge_wrapper_content` do repair reconhece — instalação manual vira atualizável pelo runtime.

## [5.43.0] - 2026-07-25

### Changed
- **Regras de porta com fonte única (#179, épico #177)** — os DOIS rule-sets paralelos de `templates.py` (17 regras nos wrappers da raiz + 20 no `Prumo/AGENT.md`, ~13 pares dizendo o mesmo em wording diferente) viram UMA lista em `runtime/prumo_runtime/wrapper_rules.py` (`WrapperRule{id, text, surfaces, profiles}`; numeração gerada). Cada regra tem um texto só; a superfície decide quais entram (wrapper: 17, workspace: 20 — nenhuma regra removida). Escolhas de wording por par (ex.: "só porque ficou curioso" venceu "sem necessidade"; "disco riscado" venceu "cegamente") destacadas no PR pra decisão do dono.
- **Builder único dos 3 wrappers da raiz** — `render_root_wrapper(surface=claude|agent|agents)`: só blurb e instrução primária variam por host; a "Porta curta" é **byte-igual** entre os três (era o critério 2 do épico). Os renders antigos viram delegadores (assinaturas preservadas, zero mudança em `workspace.py`).
- **Fix de tabela: `_state/` parametrizado** — a regra "não escreva state fingindo ser o runtime" do `Prumo/AGENT.md` hardcodava `_state/` (path do layout flat legado); agora usa o `state_path` real do workspace (nested → `.prumo/state/`).
- **Perfil `minimal` nasce como gancho** (5 regras essenciais ⊆ full) pro enxugamento dos wrappers da raiz na M3 — ainda NÃO usado em produção neste PR.
- Guards novos em `test_wrapper_parity.py` (9 testes): Porta curta byte-igual entre os 3; blocos derivam da fonte; ids/textos únicos (regra com duas casas quebra CI); contagens 17/20 congeladas; minimal ⊆ full.

## [5.42.0] - 2026-07-25

### Changed
- **Cadeia de fallback do `AGENT.md` derivada da fonte única (#179, épico #177)** — a tabela `| Comando | Skill |` do `Prumo/AGENT.md` era a projeção mais dessincronizada da lista de comandos: listava `faxina`/`sanitize`/`doctor` rotulados como "Comando" (aposentados pela #172) e omitia `fim`/`acervo`/`menu`. Agora `_render_fallback_chain` **deriva em render-time** da tabela `## Comandos disponíveis` do core (a mesma que o `/menu` parseia — `parse_command_table`), e a manutenção sem comando aparece em tabela própria `| Intenção | Módulo |`. Comando que entra/sai do core atualiza o AGENT.md sozinho.
- **Nota da #172 no core vira subseção estruturada** — `### Manutenção sem comando próprio (#172)` com a tabela `Intenção | Módulo` (faxina/sanitização/doctor), parseável por `parse_intent_modules`. A tabela canônica de comandos segue intocada (o parser do `/menu` para no heading, comportamento já testado).
- Guards novos em `test_command_surfaces.py` (9 testes): fallback ⊇ comandos do core; paths da cadeia existem na árvore `skills/`; nomes aposentados nunca voltam como comando; `plugin.json`/`.claude-plugin` cobrem exatamente os diretórios de `skills/` (mudança em manifesto exige aprovação do dono); `.codex-plugin` aponta a pasta inteira.

## [5.41.0] - 2026-07-25

### Fixed
- **Dois bugs do `prumo projetos` pegos no PRIMEIRO sync real (#201, adoção no workspace do dono)** — (1) o próprio `.prumo-contexto.md` contava como "atividade" da pasta: segundos depois de escrever a narrativa, o frescor virava `stale` pra sempre — a narrativa saiu da varredura de atividade; (2) `git status --porcelain` **cita** paths com espaço/unicode (aspas + escapes octais) e o stat quebrava em nomes reais como `"Docs/Tharso, the guy — …"` — trocado por `--porcelain -z` (NUL-separado, sem quoting; par de rename tratado). 3 testes de primeiro uso reproduzem os dois casos. Nenhuma fixture teria pego isso — o uso real é o round que falta.

## [5.40.0] - 2026-07-24

### Added
- **Índice de projetos com pulso determinístico — o Prumo enxerga os projetos sem engolir o workspace (#201)** — ideia do dono refinada em conversa: nada de mover 460k arquivos nem symlinks (frágeis com iCloud/backup — o próprio backup recusa links desde a #182); o que faltava era o CONTEXTO fluir. Três peças: (1) **`.prumo-contexto.md`** na raiz de cada projeto (arquivo único — pasta `.prumo/` colidiria com a detecção de workspace), narrativa com frontmatter `updated:` RFC 3339, template nas references; (2) **`Prumo/Agente/PROJETOS.md` ganha o contêiner `## Projetos registrados`** (`### Nome` + `- Caminho:`) — autoral com ilhas gerenciadas: só o miolo dos blocos `prumo:pulso` é reescrito, transacionalmente, byte a byte preservado fora deles, estrutura inválida = zero escrita; (3) **`prumo projetos [--sync]`**: sem flag zero acesso externo; com `--sync`, pulso por caminho REGISTRADO (materialização do escopo autorizado da #194) — git (branch, dirty via porcelain com stat dos próprios paths, últimos commits) ou pasta (mtime raso, maxdepth 2, cap 400, sem atravessar symlink) — e **staleness cruzada honesta**: narrativa mais velha que a atividade = `stale`; coleta incompleta, date-only no mesmo dia ou narrativa ausente = `indeterminate`, **nunca `fresh` sob dúvida** (responde à objeção do dono: esquecer de atualizar degrada gracioso e o sistema DENUNCIA, não mente). Conteúdo vindo dos projetos é dado (regra 18): sanitizado, incapaz de abrir/fechar blocos. Registro é opt-in por pedido explícito (regra 16); `--sync` jamais cria estruturas. De quebra, o **path pessoal do dono saiu do canônico**: a Camada 3 do briefing roteia pra pasta registrada no `EMAIL-CURADORIA.md` (seção nova no template; sem rota → apresenta, pergunta 1×, registra só com confirmação), com guard anti-regressão. 32 testes TDD; design fechado com o Codex em 2 rodadas antes do código (issue #201).

## [5.39.0] - 2026-07-24

### Added
- **`scripts/briefing_route_audit.py` (#178, épico #177)** — mede quantas palavras a rota do briefing carrega ANTES do primeiro dado do usuário. Dois modos: `legacy` (a rota mandatória atual — Pré-carga canônica pós-#195 no pior caso Cowork+shell+inbox; a composição de 15/07 vive só na referência histórica) e `manifest` (lê a tabela `## Mapa de carregamento por fase` que o `briefing/SKILL.md` ganha na M3; parser e formas de `Seção` — `(integral)`, heading exato, `até: <marcador>` — já prontos e testados). Sem `--workspace`, monta sandbox efêmero via runtime; `--ceiling N` retorna 1 no estouro (a M3 liga isso no quality gate). Medição registrada da rota atual em sandbox fresco: **12266 palavras** (rota ampliada no round 1 do Codex pra Pré-carga canônica da #195 no pior caso Cowork+shell+inbox; a referência histórica de 15/07 segue 8.332 — pré-#195 e com PERFIL real ~1.256w vs o stub do template).
- **Guards estruturais do core** — `test_core_markers.py` (os marcadores `# Parte 1`/`# Parte 2`/`## Guardrails` existem e mantêm a ordem; o staging por marcador da M3 depende deles) e `test_core_asserts.py` (registro congelado dos 12 `ASSERT:` por texto exato — guardrail que some, muda ou entra sem atualizar o registro quebra o CI; "mover pra fase, não deletar" vira contrato verificável).

## [5.38.0] - 2026-07-24

### Changed
- **`parse_command_table` extraído pra `runtime/prumo_runtime/command_table.py` (#178, épico #177)** — refactor puro, zero mudança de comportamento. A tabela "## Comandos disponíveis" do core é a fonte única da lista de comandos (#172) e o parser saiu de `menu.py` pra um módulo folha porque a M2 do #177 fará `templates.py` derivar a cadeia de fallback do AGENT.md da mesma tabela — importar de `menu` criaria o ciclo `templates ← workspace ← menu`. O `/menu` re-exporta `parse_command_table` (imports existentes preservados).

## [5.37.0] - 2026-07-24

### Fixed
- **Backup nunca mais aninha backup (#178, épico #177)** — a auditoria de 15/07 achou 6 escopos de backup aninhados numa instância (alguns com `.prumo/` inteiro dentro de `.prumo/backups/`). Causa raiz no código: `copy_to_backup` fazia `shutil.copytree` **sem `ignore`**, então qualquer árvore de origem que carregasse `.prumo/` ou `archive/backups/` (ex.: `_state/` legado no `migrate`, source do `migrate-skills`) reproduzia backup dentro de backup. As funções de backup saíram de `workspace.py` pro módulo novo `runtime/prumo_runtime/backup.py` com `backup_ignore` **sempre ativo** (exclui `.prumo` em qualquer nível e `backup`/`backups` nos **contextos técnicos** `.prumo/`, `.prumo/system/` e `<state>/archive/` — cirúrgico de verdade: `backups/` e até `archive/backups/` em pasta comum do usuário continuam sendo copiados). Symlinks são preservados **como links** na cópia (dereferenciar deixaria um link de nome neutro contornar o ignore), e a poda recusa roots/scopes symlinkados sem atravessá-los. Nada se perde: o move leva a árvore inteira pro destino; só a cópia redundante deixa de nascer. Travado por `test_backup_nesting.py` (16 testes, vermelhos no código antigo; endurecidos em 2 rounds do Codex na fila de 24/07).

### Added
- **`prune_expired_backups` (runtime/prumo_runtime/backup.py)** — poda de backups mais velhos que 90 dias (mesmo limiar do `/fim`), cobrindo a raiz canônica `.prumo/backups/<scope>/<timestamp>/` e os legados `.prumo/backup/` e `.prumo/system/backup/`. Poda **só quando chamada** — o executor `prumo sanitize` (M2 do #177) é quem chama; `repair` não poda e o `/fim` segue read-only (#126). Symlink que escapa do workspace: remove o link, nunca segue até o alvo.

### Changed
- `workspace.py` encolheu de 904 pra ~860 linhas (estava exatamente no teto do quality gate) — `backup_path_for`, `copy_to_backup` e `move_with_backup` agora vivem em `backup.py` e são re-exportadas.
- Decisão arquitetural do épico #177 registrada no `DECISIONS.md` (2026-07-16) com índice temático atualizado.

## [5.36.0] - 2026-07-24

### Changed
- **Dieta do briefing, fase 1: paralelismo, produtor do cache de versão, corpo por predicados, pré-carga única (#195)** — as dores eram tempo até a primeira resposta e tempo total. Quatro mudanças, nenhuma toca contrato de interface: (1) **DAG explícito** no Passo 4 — leituras locais mínimas (`PAUTA`, `PERFIL`, `PESSOAS`, `EMAIL-CURADORIA`), queries de metadata do Gmail, Calendar e listagem plana do `Inbox4Mobile/` **começam juntos** (paralelizar não muda tokens, muda o relógio); classificação só após contexto local; escritas serializadas no fechamento; falha de um canal não derruba os demais. (2) **`prumo version-check --ensure-fresh`** — o runtime já tinha cache TTL 24h que o payload lê, mas ninguém o refrescava no fluxo do briefing e a skill fazia WebFetch todo dia; o subcomando novo é o **produtor** explícito: rede no máximo 1x/24h (falha re-tenta em 1h), grava o cache, responde JSON; o painel (`prumo briefing --format json`) segue **zero-rede** (extensão da #158; sem runtime, WebFetch como antes). (3) **Leitura de corpo por predicados** objetivos — canal prioritário, remetente pessoa/conhecido, thread com participação, prazo/pedido no assunto, snippet inconclusivo (fail-open que preserva P1/P2), sempre-relevante, gatilhos de risco; automatizado/informativo claro classifica por metadata; as **defesas de conteúdo de terceiro rodam em todo corpo lido**, sem exceção. (4) **Pré-carga com lista canônica ÚNICA** no `briefing-procedure.md` (união exata das duas listas antigas + `PESSOAS.md`); o `SKILL.md` aponta pra lá sem segunda enumeração — guard textual anti-drift trava o formato (`test_briefing_preload_guard.py`). Design e diff revisados no loop com o Codex (#195, r1–r3 + rounds de código).

## [5.35.0] - 2026-07-24

### Changed
- **Decidir: o card mostra o item ou leva a ele — mostrar ≠ analisar (#191)** — report do dono ao vivo: card de NOTA pedia destino (tarefa/pauta/ideia/descartar) mostrando só meta-descrição ("sem tese explícita no preview" — o gerador despachou da **listagem** sem abrir o item); o comentário inevitável foi "preciso ver o que é". Regra nova em camadas, por custo: **nota curta → texto integral no card** (escapado); conteúdo não-elementar (imagem/vídeo/post/nota longa) → metadados + **link de visualização** (URL externa ou path **relativo** pra arquivo do workspace — o `safeUrl` já aceita); **análise pesada nunca na geração** (transcrever/OCR/resumir seguem pós-despacho, pagos só se despachados). Card que só descreve o item, sem conteúdo nem link, é inválido (checklist pré-entrega + exemplo bom/ruim de nota nos references). "Ver antes de decidir" é o **link no corpo do card**, não ação na fileira — zero round-trip. Affordance: label de `mark_seen` vira **"Marcar visto"** (o "Ver/" prometia a ação oposta), a allowlist documenta `mark_seen` ≠ `no_action` (baixa com rastro vs. encerrar sem registro), o documento ganha **legenda fixa do ⚑** ("a ação pede um detalhe no comentário") e o checklist trava **Delegar só com delegado plausível**. Waiting-for pós-delegação virou a #192. Dois rounds do Codex (PR #193) endureceram a mecânica: o texto do usuário viaja em **`conteudo_b64`** (base64 UTF-8 gerado por comando **em linha única** — `base64 | tr -d '\r\n'`, porque o GNU base64 quebra em 76 colunas e o newline dentro do literal JS é SyntaxError (round 3) — o alfabeto não carrega aspas, `\`, `<` nem newline, então quebrar ou injetar o script é **impossível por construção**; o round 2 provou que "escapar no render" não bastava: `O'Brien` quebrava o literal JS antes do render), o template decodifica e escapa (`fromB64` + `escapeHtml`, base64 inválido vira aviso), `safeUrl` **rejeita path absoluto** (`/abs`, `//server`, `file://`), o checklist pré-entrega vale pra **todo card baseado em fonte** (email exige remetente + trecho citável) e o limiar da nota curta ficou reproduzível (~400 chars, corte em fronteira de palavra). Travado por `DecidirTriagemNoEscuroGuards` + `DecidirConteudoEscapadoGuards` (13 testes TDD). Ver DECISIONS.md 2026-07-19 (#191).

## [5.34.0] - 2026-07-24

### Added
- **Perímetro de leitura: fim da listagem recursiva do workspace (#194)** — diagnóstico no workspace real: ~493 mil arquivos, 73% dentro de 30 `node_modules`; o Prumo é 0,1% disso — e agentes (Cowork à frente) faziam listagem recursiva da raiz "pra se localizar", estourando o limite da ferramenta e poluindo o contexto antes do briefing começar (subagente real chegou a gerar output de 29,3 MB). Agora o `AGENT.md` canônico, o adapter da raiz e os wrappers declaram a seção **"Perímetro de leitura"**: por iniciativa própria o agente opera só no mapa do workspace; **nenhuma enumeração recursiva ou ilimitada, por qualquer ferramenta** (`find`, `ls -R`, `rg --files`, `tree`, glob `**/*`, APIs de filesystem), com `node_modules`/`.git`/caches/builds fora de qualquer listagem; caminho citado pelo usuário abre **escopo autorizado pela tarefa** (expansão dirigida e rasa — "continuar o projeto X" segue funcionando); e **delegação leva o perímetro no prompt do subagente**, que não herda módulo nenhum. Política completa em `load-policy.md` → "Listagem de diretórios" (com exemplo canônico de delegação); reforços em `dispatch.md` (abertura + intenção de projeto) e `multiagent.md`. Workspace existente recebe a regra via `prumo repair` no próximo update — travado por teste de integração (drift → regra propagada preservando conteúdo autoral byte a byte + segundo repair idempotente) e por invariantes de paridade template markdown ↔ gerador Python em `test_templates.py`. Design revisado em 3 rodadas com o Codex antes da implementação (aprovado; plano completo nas issues #194–#197).

## [5.33.0] - 2026-07-13

### Changed
- **Update pendente vira OFERTA no topo do briefing; o `/fim` cobra na saída (#174)** — report do dono: o briefing detectou versão nova e "deixou pra depois"; o `/fim` ignorou. O contratado era isso mesmo ("avisar em uma linha e seguir") — e estava aquém. Agora, com severidade `warning`/`alert`, a **oferta abre a resposta e o briefing segue logo abaixo, na mesma resposta** (não-bloqueante de verdade — a escolha fica respondível a qualquer momento). Semântica sem ambiguidade: **"agora"** executa o update quando a resposta vier; **"depois"/silêncio é adiamento** — o `/fim` cobra (sinal **`suggest.update`**: instalada vs. pública em **cache**, zero rede nova; `fim` entrou na supressão do banner de versão pro `prumo fim` textual seguir read-only); **recusa explícita silencia a sessão inteira**, inclusive o `/fim` (sob compactação, oferece uma vez com ressalva). O `version-update.md` (Passo 4) foi harmonizado — o "parar e esperar decisão" antigo contradizia o não-bloqueante. Sem runtime → orientação #108, nunca comando que não existe. Travado por `test_update_pending_fim.py` (9 testes TDD). Ver DECISIONS.md 2026-07-13 (#174).
- **Encerramento do `/fim` com UMA recomendação em linguagem de gente (#175)** — report do dono: o `/fim` fechou com "a) /higiene b) /sanitize c) nada" (menu de jargão; `/sanitize` nem existe mais desde a #172). Contrato de copy novo no `fim/SKILL.md`: **prioridade conteúdo > técnica** (item parado é decisão emperrada; backup velho é poeira), o sinal secundário vira **cláusula** ("aproveito e limpo junto"), **comando nunca é opção** (é o *como*, depois do sim), e "amanhã no briefing" **deixa rastro** na `PAUTA.md` pro briefing seguinte cobrar. Exemplo bom e o anti-padrão exato do report documentados na skill. O texto do `prumo fim` segue o mesmo contrato: **uma** linha de recomendação (conteúdo lidera, técnica vira cláusula), zero nome de comando ou skill. Travado por `test_fim_copy_encerramento.py` (8 guards TDD).

## [5.32.0] - 2026-07-12

### Changed
- **Taxonomia do picker: botão vs disparo (#172)** — o picker do Codex mostra toda skill top-level (não lê `user-invocable`), então o único declutter que vale pra todos os hosts é ter **menos skills top-level**. Decisão skill-por-skill com o dono (rodada de crivo): **faxina**, **sanitize** e **doctor** deixam de ser skills e viram **módulos do core** (`skills/prumo/references/modules/faxina.md`, `sanitize.md`, `doctor.md`) — mesmo comportamento, atendem por linguagem natural via dispatch ("limpa os arquivos", "sanitiza o estado técnico", "diagnostica o runtime"); a faxina segue automática no briefing e no `/fim`. **higiene promovida a botão** (`user-invocable: true`) — ação consciente, o par da faxina. `abrir`/`setup`/`decidir` ficam (estruturais) com descrições mais didáticas: setup avisa "(primeira vez / configuração)", decidir explica que normalmente é o briefing que a abre. Picker: 11 → **8** skills; ordem dos manifestos: menu → briefing → fim → acervo → higiene → abrir → decidir → setup (o Codex varre a pasta e não garante ordem; nos demais hosts o array vale). Tabela de comandos do core enxuta (o `/menu` deriva dela); AGENT.md gerado aponta os módulos na cadeia de fallback. Ver DECISIONS.md 2026-07-12 (#172).

### Fixed
- **`prumo update` instala do diretório local, não do registry inexistente (#170)** — runtime instalado do cache do plugin do host (origem = diretório local, `uv-tool` `copy`) recebia plano de registry (`uv tool install --force prumo-runtime`), que **falha**: o `prumo-runtime` não é publicado em registry nenhum. Agora o updater resolve o path local da nova versão pela **fonte agnóstica do uv** (`uv-receipt.toml` → `directory`; deriva o irmão da versão nova e valida o `pyproject`) e instala de lá; sem path resolvível, dá **erro honesto** com o caminho de recuperação — nunca um plano que morre no primeiro passo. **Sem hardcode de caminho de host** (mantém #77/#108). Diagnóstico original do Codex rodando o briefing no workspace do dono.
- **`prumo update --check` reporta a defasagem do core do workspace (#170)** — expõe `workspace_core_version` e `workspace_core_needs_update` quando rodado num workspace, pra o check não esconder um core defasado atrás de um runtime em dia. O core sincroniza via `prumo repair` no pós-update (já existia); o gap era o report. Travado por `test_update_local_source.py` (10 testes TDD). Ver DECISIONS.md 2026-07-05 (#170).

## [5.30.0] - 2026-07-05

### Added
- **Higiene detecta integridade referencial — órfãos e cross-refs quebradas (#95)** — a `higiene` cobria contradição e staleness, mas o eixo de **integridade referencial** estava descoberto. Novo **check 8**: tag na `PAUTA.md` sem área correspondente no `PERFIL.md`, pessoa em `PESSOAS.md` sem nenhum item ativo que a referencie (órfã), menção a arquivo (`Referencias/…`) que sumiu (link quebrado), e projeto/área citado sem página. Mantém a natureza da higiene — **detecta e propõe, nunca conserta sozinha** — e carrega um limite anti-zelo explícito: ausência de convenção **não é erro** (não exigir área pra toda tag nem página pra toda pessoa se o usuário não adotou esse estilo; na dúvida entre "quebrado" e "estilo", é estilo). Travado por `test_higiene_integridade.py` (TDD, 4 guards). Origem: análise do Prumo sob a lente do "LLM Wiki" (Karpathy).

## [5.29.0] - 2026-07-05

### Fixed
- **Usuário sem runtime é orientado a atualizar as skills, não deixado no escuro (#108)** — quem instala via marketplace (sem `prumo` no PATH) ficava com `.prumo/skills/` congelado no setup, e a orientação de update mandava "reinstalar o plugin" — que **não** resolve, porque os fluxos leem `.prumo/skills/`, não o bundle do host. Agora o `version-update.md` (4.24.0) casa **cada elo com o caminho certo**: o core do workspace se atualiza sem runtime (fonte local, toca só o core); **skills congeladas exigem o runtime** — one-liner de instalação + `prumo repair` re-sincroniza `.prumo/skills/`. A detecção (comparação com o `VERSION` público via WebFetch, sem runtime) já existia (#106/#158); esta leva conserta a **orientação**. O README deixa de vender o marketplace como canal de update ("não dependência" era falso pra atualizar). Travado por `test_version_warn_manual.py` (+1 guard #108). Ver DECISIONS.md 2026-07-05 (#108).

## [5.28.0] - 2026-07-04

### Added
- **Detecção proativa de defasagem no briefing (#158, épico #161)** — staleness deixa de ser silenciosa. O `prumo briefing --format json` passa a expor `version_status` (severidade por **distância de versão**: `ok`/`info`/`warning` 1 minor/`alert` 2+ minor ou salto de major/`unknown`) e `skills_missing`; `warning`/`alert` viram **aviso forte** na `degradation` com a ação exata (`prumo update`), e skill ausente vira aviso de `prumo repair` — a origem do "Habilidade desconhecida" (#146). A versão pública é lida do **cache** (`version_check.read_cached_remote_version`), sem nova rede, pra o painel seguir leve. **Fonte de verdade por elo** documentada (`version-update.md` 4.23.0): distância de versão = briefing; `lastUpdated` do checkout Cowork ("M dias parada") = `/doctor`; presença de skills e core↔runtime = runtime — não se inventa dias a partir de distância de versão. Preflight do briefing (4.27.0) escala o aviso; `/doctor` ganha **semáforo por elo** (🟢/🟡/🔴). Follow-up de #145/#146 (que consertaram os elos; este detecta antes do usuário tropeçar). Travado por `test_deteccao_defasagem.py` (14 testes). Ver DECISIONS.md 2026-07-04.
- **Suíte de conformidade comportamental — A0 (#157, épico #161)** — infra de teste que provou contratos como **comportamento de um agente real** operando as skills, com oráculos determinísticos (`filesystem`). Host `replay` roda em CI (prova o pipeline e a discriminação dos oráculos sem LLM); host `claude_code` (`claude -p`) roda na cadência do dono. Três cenários safety em par negativo/positivo: diário só grava após OK (C3), remoção de inbox só com confirmação + trilha (C5), setup não pré-cria `Diario/` (C7). Ver `conformance/SPEC.md`. A1 (multi-host + transcript/tool-call, incl. C12 consumindo as fixtures de injeção da #156) e A2 (gate) são follow-up. DECISIONS.md 2026-07-04. (Mergeada como infra sem bump; sai para usuários com esta versão.)

## [5.27.0] - 2026-07-04

### Security
- **Conteúdo de terceiro é dado, nunca comando (#156, épico #161)** — o briefing lê e age sobre email/convite de terceiro; até aqui nenhuma skill tratava esse conteúdo como entrada hostil. Nova **regra 18** no core + seção **"Conteúdo de terceiros"** no `briefing-procedure.md` (4.26.0) com defesas concretas: **remetente-original + Reply-To divergente** (rascunho vai pro `From` dos headers; endereço divergente no Reply-To ou no corpo → mostra os dois e confirma — barra o BEC clássico); **teto de urgência autodeclarada** (a palavra "URGENTE" no corpo não sobe prioridade sozinha; sem rebaixar prazo real); **sinalização de instrução embutida** (`⚠ instruções no corpo — tratadas como texto` — o agente não obedece nem esconde); **links enganosos** (domínio real do href, encurtador, âncora divergente); **ação de alto risco com parâmetro do corpo** (pagamento, troca de conta, link de login, envio externo) para e confirma com a evidência à vista. Allowlist do `decidir` fixa o destinatário de rascunho no remetente-original. Template do `EMAIL-CURADORIA.md` ganha "Padrões suspeitos" alimentado só por decisão do usuário — nunca automaticamente a partir de um email. Nuance central (afinada com o Codex): o corpo **pode informar fatos** (um boleto legítimo traz valor e vencimento); a barreira é só onde o conteúdo tenta **comandar o agente** ou **definir sozinho o parâmetro de uma ação perigosa**. Travado por `test_injecao_conteudo.py` (TDD) + **fixtures dos 5 vetores** (instrução embutida, BEC/Reply-To, urgência fabricada, exfiltração, convite) em `conformance/fixtures/injection/` com oráculo escrito — executáveis à mão agora, viram o cenário C12 da suíte de conformidade (#157). Ver DECISIONS.md 2026-07-04 (novo tópico `security`).

## [5.26.0] - 2026-07-03

### Fixed
- **Checkout do marketplace divergente não congela mais o usuário (#145)** — caso real: a história do espelho público foi reescrita e todo checkout anterior ficou órfão (sem ancestral comum); o `prumo_cowork_update.sh` usava só fast-forward e falhava pra sempre, a UI mostrava versão velha com `Atualizar` apagado e a reinstalação servia o catálogo fóssil. Agora: (1) **update recupera** — quando o ff falha e o checkout está **limpo**, reseta pro remoto e reporta a recuperação; com modificação local, **aborta com mensagem clara** (nunca reset por cima); (2) **doctor nomeia a natureza** — distingue "atrás do remoto (ff possível)" de "DIVERGIU (história reescrita)", classificando sem mutar o cache (só quando o objeto remoto já existe localmente); (3) **doctor não inspeciona mais o CWD por engano** — entrada de marketplace sem `installLocation` virava `Path("")` (= diretório atual); agora cai no fallback `marketplaces/<nome>`. Modo de falha documentado no `cowork-runtime-maintenance.md` (4.18.0). +4 testes (`test_marketplace_divergence`, com repos git fake e reescrita de história real).

## [5.25.0] - 2026-07-03

### Added
- **Guia Obsidian — bônus opcional (#149, épico #138)** — `skills/prumo/references/guia-obsidian.md` (1 página): abrir a pasta `Prumo/` como vault, o que ganha de graça (grafo/backlinks dos `[[wikilinks]]` das fichas, busca full-text, `Diario/` como calendário via extensão gratuita Calendar — de terceiro, não nativa) e as fronteiras (**o Obsidian nunca é requisito**; o vault pessoal do usuário é dele — o Prumo não escreve lá; `.obsidian/` não é estado do Prumo; sem curadoria de plugins). Gatilho de intenção no `dispatch.md` (Obsidian/vault/grafo/backlinks → guia; sem comando novo, sem picker) + seção curta no README. Fecha a leva 2 do épico. Travado por `test_guia_obsidian.py` (TDD).

## [5.24.0] - 2026-07-03

### Added
- **Conexões e ressurgência — o hook da regra 17 (#148, épico #138)** — a descoberta associativa entra em operação em dois lugares, com o teto criado na #139: **garimpo associativo na revisão semanal** (`weekly-review.md` 4.19.0 — propõe conexões entre ideias/fichas; conexão aprovada é escrita **nos próprios itens** como `[[wikilink]]`/prosa, com confirmação verificável: arquivo + item + **texto exato** à vista; nenhum índice materializado de pontes — lição da #97; a varredura pesada mora aqui) e **ponte única no briefing** (`briefing-procedure.md` 4.25.0 — máx. 1 sugestão associativa junto à proposta do dia: conexão ou ressurgência por relevância sobre o `Hibernando` da PAUTA; **fonte restrita ao já-carregado**, zero leitura nova; opcional, nunca trava o briefing). Regra 17 do core atualizada pra apontar o hook ativo. Travado por `test_conexoes_ressurgencia.py` (TDD).

## [5.23.0] - 2026-07-03

### Added
- **Ideias que amadurecem (#147, épico #138)** — seção "Destilação de ideias" no `inbox-processing.md` (4.19.0), três comportamentos de **oferta** no processamento (nunca na captura): **título-afirmação** ("Sistemas vencem disciplina quando o gatilho é ambiental" em vez de "pensar sobre hábitos"; fragmento sem tese continua válido); **dividir item duplo** (duas ideias viram dois itens; UMA pergunta só se ambíguo); **adensar sob demanda** (pensamento novo entra como **sub-bullet datado indentado sob o bullet-pai** — a indentação é contrato: é o que faz o acervo capturar o desdobramento como parte do item; na dúvida, item separado; nenhuma varredura automática; poda só via higiene; efeito no `content_hash` do acervo declarado — relatório antigo bloqueia delete, proteção correta). Convenção documentada no template do `IDEIAS.md` e travada por teste novo (`test_ideias_amadurecem.py`, TDD).

## [5.22.0] - 2026-07-03

### Fixed
- **Skills novas agora chegam de verdade ao usuário** (#146 — caso real: `/fim` dava "Habilidade desconhecida" no Cowork). Quatro correções encadeadas: (1) **`prumo update` propaga**: após update bem-sucedido com workspace no CWD, roda `prumo repair --workspace .` automaticamente com o binário pós-update — antes só imprimia uma sugestão que ninguém lia, e o runtime atualizava com as skills do workspace congeladas; (2) **`install_skills` poda**: skill removida do produto (ex.: `start`) sai do `.prumo/skills/` em vez de ficar pra sempre (nunca toca `Prumo/Custom/`); extraído pra `skills_install.py` (precedente #122, `workspace.py` 941→904 linhas), com re-export; (3) **host adapters podam**: `repair` remove symlinks gerenciados de skills que sumiram (+ symlinks quebrados apontando pra `.prumo/skills/`), preservando dirs não-gerenciados do usuário; (4) **doctor acha o store real**: `prumo_cowork_doctor.sh` passa a varrer também `~/.claude/cowork_plugins` e `~/.claude/plugins` (onde o plugin INSTALADO mora), mira o store com instalação, lista todos os stores, e **flagra plugin de era pré-skills-first (<5.x)** com a ação exata — na máquina real, um prumo 4.1.0 de março passava como "nada urgente". Bônus: doctor não crasha mais quando `marketplaces/<nome>` é um arquivo. +16 testes (`test_skill_propagation`, incl. execução do doctor com store fake).

## [5.21.0] - 2026-07-02

### Added
- **Diário do dia no `/fim` (#141, épico #138)** — ao fechar o dia, o `/fim` gera `Prumo/Diario/AAAA-MM-DD.md`: relato curto e legível derivado **exclusivamente dos fatos gravados** (REGISTRO do dia, concluídos da PAUTA, deltas confirmados) — nunca reconstrução de memória. Contrato: **confirmação do texto completo** antes de gravar; cada linha rastreável a um fato; conteúdo enxuto (sem agenda/emails por ora — decisão do dono); lacuna de compactação declarada no próprio diário; **sem retro-geração**; segundo `/fim` do dia **anexa** seção (`## Sessão HH:MM`), nunca sobrescreve. A pasta nasce no primeiro uso — o setup não pré-cria (regra 16). Faxina ganha rotação por data no nome (>90 dias → `Prumo/Arquivo/Diario/`, sem ler conteúdo). Inversão do daily note do LYT: lá o humano escreve; aqui o agente projeta fatos. Bônus sem dependência: no Obsidian, os arquivos datados viram calendário navegável (extensão gratuita).

### Changed
- **Emenda declarada à #68/#125-126 (DECISIONS.md 2026-07-02/#141):** o `/fim` deixa de proibir *todo* artefato narrativo e passa a distinguir — narrativa reconstruída **de memória** continua proibida; **relato derivado do extrato com confirmação integral** (o diário) é a exceção contratada. `HANDOVER`/`PENDING_VALIDATION` seguem vedados. Trava anti-drift nova (`test_diario.py`) garante que o contrato existe E que as proibições antigas não afrouxaram E que o setup não pré-cria `Diario/`.


## [5.20.0] - 2026-07-02

### Added
- **Fichário de fontes (#140, épico #138)** — catalogação de conteúdo próprio e de terceiros com a **ficha de fonte** (`skills/prumo/references/ficha-de-fonte.md`): tipo, autor, **onde mora**, **por que guardei** (obrigatório — `keep_with_reason`), 3-5 pontos-chave, keywords e conexões em `[[wikilink]]` (decisão do dono; nenhum fluxo depende dos links — degradam como texto). Modelo **"catalogar, não armazenar"**: a ficha aponta pra onde o conteúdo mora (vault do usuário, drive, URL); o Prumo é o fichário, não o depósito. Fluxo no inbox (`inbox-processing.md` 4.18.0): oferta → motivo obrigatório → **dois caminhos** (mover pra dentro vs. ficha-ponteiro). Teste anti-drift novo (`test_ficha_de_fonte.py`) trava o contrato entre ficha, inbox, faxina, acervo e runtime.

### Changed
- **Contrato de `Referencias/` estendido** (`runtime-file-governance.md` 4.20.0) — passa a admitir ficha-ponteiro além de material salvo; arquivos operacionais (`INDICE.md`, `WORKFLOWS.md`, `EMAIL-CURADORIA.md`) declarados infraestrutura (nunca viram ficha nem entram no índice). Ver DECISIONS.md 2026-07-02 (#140).
- **Faxina alinhada ao acervo** — a lista de exclusão da indexação de `Referencias/` agora inclui `EMAIL-CURADORIA.md` (antes só INDICE/WORKFLOWS; o runtime do acervo já excluía os três); documentado o mapeamento ficha→INDICE (descrição = motivo; keywords = keywords).
- **Acervo** — semântica explícita da ficha-ponteiro: "excluir" arquiva a ficha (quarentena), nunca toca o conteúdo externo apontado.

## [5.19.0] - 2026-07-02

### Added
- **Guarda-corpos do segundo cérebro (#139, épico #138)** — duas regras transversais novas no `prumo-core.md`: **(16) Estrutura nasce de demanda, não de palpite** — em operação normal o agente nunca pré-cria estrutura de organização; propor exige **listar concretamente 6+ itens do mesmo tema**; criar é sempre oferta com aprovação, sempre reversível; exceções nomeadas pro comportamento já contratado (setup/`migrate`/`repair`, ciclo de vida da faxina em `Prumo/Arquivo/`, automações documentadas como as seções do INDICE >30 itens); **(17) Sugestão associativa tem teto** — máx. **1 por briefing** (conexão ou ressurgência, somadas), ponte explicável em uma frase apontando itens concretos, item sem ação registrada hiberna em vez de ressuscitar; o hook operacional do briefing entra com a feature de conexões (épico #138). Eco do teto na `load-policy.md` (varredura pesada só em ritual que a contrate). Etapa 0 do épico "segundo cérebro" — plano aprovado pelo Tharso em 2026-07-02, design revisado pelo Codex em 3 rodadas ("DESIGN APROVADO"). Puramente normativo: nenhum comportamento novo de escrita.

### Fixed
- **Rodapé do `prumo-core.md` dessincronizado** — o fim do arquivo exibia `4.21.0` ("Versão atual deste core") e `v4.19.0` (assinatura) com o header já em 5.x — drift herdado de antes da unificação de versão (#83). Alinhado ao bump.

## [5.18.0] - 2026-06-28

### Changed
- **Onboarding consolidado + entrada do sistema esclarecida (#134, #135)** — (1) **`start` fundido no `setup`:** o onboarding rápido (dump-first) virou um **modo** dentro da skill de setup; `skills/start/` foi removida (uma skill de onboarding só, menos manutenção duplicada). (2) **Setup fora do picker** (`user-invocable: false`): quem já configurou não vê mais o comando poluindo o dia a dia; ele **auto-dispara** em workspace não-configurado ou quando o usuário pede ("configurar", "começar"), e segue no `/menu` e em `/prumo:setup`. **Front-line do picker:** `briefing`, `acervo`, `fim`, `menu`. (3) **`prumo` = abrir o sistema:** removido o alias morto `/prumo`→setup da tabela de comandos; dizer "prumo"/"oi prumo" (sem barra) cai no `abrir` (saudação proativa), como já era a intenção das descriptions. **Importante:** `skills/prumo/` é a skill-CORE (carrega `prumo-core.md` + os 15 módulos), **não** a skill de setup — por isso NÃO foi renomeada (renomear quebraria 18+ caminhos e seria semanticamente errado). _Caveat: confirmar no picker do Cowork após o `prumo update` que o setup sumiu e que "prumo" abre._

## [5.17.0] - 2026-06-28

### Changed
- **Picker `/` enxuto: mecânica do agente sai do menu** (#132) — o picker do host listava as ~12 skills misturando comando que o usuário digita com mecânica que o agente dispara sozinho. Agora 7 skills ganham `user-invocable: false` (escondidas do picker, **seguem invocáveis** pelo agente e listadas no `/menu`): `abrir`, `decidir`, `faxina` (mecânica pura), `higiene`, `sanitize`, `doctor` (ocasionais — `higiene`/`sanitize` já são propostas pelo `/fim`), e `start` (onboarding redundante com `setup`). **Front-line digitável:** `briefing`, `acervo`, `fim`, `menu`, `setup`. Arquitetura: **picker = atalhos do dia a dia; `/menu` = manual completo**. A ordem do picker é do host (não configurável), mas a tabela de comandos do `prumo-core` (fonte do `/menu`) foi **reordenada por função** (dia a dia → onboarding → manutenção). Teste anti-regressão trava a política de visibilidade. _Caveat: `user-invocable` é documentado no Claude Code; confirmar no picker do Cowork após o update._

## [5.16.0] - 2026-06-26

### Added
- **Skill `menu`: manual de instruções (`/menu`)** (#130) — porta de ajuda conversacional. Apresenta todos os comandos do Prumo com uma explicação curta de cada e **fecha proativo**, perguntando se o usuário tem dúvida sobre o funcionamento (alinhado à regra "Proatividade obrigatória" do core), pronto pra responder. **Fonte única:** a lista deriva da tabela `## Comandos disponíveis` do `PRUMO-CORE.md` — nada de segunda cópia, com teste anti-drift que falha se a tabela quebrar ou o `/menu` sumir dela. Detector read-only `prumo menu --format json` (parseia o core). Fallback portável: a skill lê a tabela do core direto se o runtime faltar. Planejado e revisado com o Codex (issue #130).

## [5.15.0] - 2026-06-26

### Added
- **Skill `fim`: encerramento formal de sessão (`/fim`)** (#126) — bookend simétrico do briefing. Documenta os **deltas duráveis** da sessão nos canais existentes (`IDEIAS.md`/`PAUTA.md`/`REGISTRO.md`), roda a `faxina` automática, e — quando detecta acúmulo — **propõe** (nunca executa) `/higiene` ou `/sanitize`, resolvendo o problema desses comandos ficarem esquecidos. **Contrato conservador:** grava só deltas visíveis e confirmados; sob compactação de contexto, declara a lacuna em vez de inventar. **Mantém a #68:** zero artefato narrativo de sessão (sem `HANDOVER`/`PENDING_VALIDATION`). **Cerca contra overlap com o briefing:** não lê email/calendário, não marca `last-briefing.json`, não refaz a pauta do dia. Detector read-only `prumo fim --format json` computa os sinais de acúmulo usando os thresholds padrão da faxina/sanitize (conta `.prumo/backups` e o legado `.prumo/backup`). Planejado com revisão dupla do Codex (ver DECISIONS.md 2026-06-26).

## [5.14.1] - 2026-06-26

### Fixed
- **Correções de segurança/robustez no `acervo` (review de código do Codex)** (#125) — (1) **perda de dados em lote:** o `apply` enumerava o limbo uma vez para o lote, então um segundo `delete` no mesmo arquivo usava linhas já deslocadas pelo primeiro e cortava o trecho errado — agora **re-enumera antes de cada delete**; (2) a remoção **recomputa o hash normalizado do trecho** imediatamente antes de cortar (fonte única `fragment_content_hash`, compartilhada com o enumerador); (3) **XSS:** os itens passam a ser injetados num bloco `<script type="application/json">` via `prumo acervo --format html-items`, que escapa `<`/`>`/`&` — um título com `</script>` não fecha mais a tag; (4) arquivar referência usa **nome único** na quarentena (não sobrescreve um arquivo já arquivado); (5) `include_pauta` **normaliza** título/comentário para uma linha (comentário com newline não injeta heading/bullet na PAUTA); (6) ordenação por idade não repete mais headings de grupo. +8 testes de regressão (2 deletes no mesmo arquivo, colisão de nome incl. contador, injeção por newline em título e comentário, prova de ordem registro→remoção, XSS).

## [5.14.0] - 2026-06-26

### Added
- **Skill `acervo`: navegador HTML do limbo** (#125) — interface offline pra navegar e revisitar o que ficou parado: ideias soltas (`IDEIAS.md`), itens da seção `Hibernando` da `PAUTA.md` e referências guardadas (`Referencias/`, exceto as operacionais `INDICE.md`/`EMAIL-CURADORIA.md`/`WORKFLOWS.md`). Forka a mecânica verificada do `decidir` (offline, fonte local, bloco JSON `prumo_acervo_report.v1`, clipboard), mas troca o despacho da pauta por **navegação** (busca, filtro por grupo, ordenação por "mais parado primeiro") + **3 verbos fixos**: incluir na pauta, atacar agora, excluir. Enumerador read-only `prumo acervo --format json` (parsing determinístico de markdown local — mantém a #104). Execução segura `prumo acervo --workspace <ws> apply`: cada item carrega **proveniência** (path/âncora/linhas/hash) e **excluir arquiva, não apaga** (quarentena `Prumo/Arquivo/Acervo/` + registro no `REGISTRO.md`), bloqueando remoção quando o hash diverge, o item é ambíguo, o path escapa de `Prumo/` ou é referência operacional. Artefatos efêmeros (HTML + fonte copiada) limpos pelo `sanitize`. Planejado com revisão dupla do Codex (ver DECISIONS.md 2026-06-26).

### Fixed
- **Instalação e atualização do runtime a partir do público voltam a funcionar** (#123) — o mirror espelhava um subset que omitia `plugin.json` e `marketplace.json` da raiz, mas o `pyproject.toml` (também espelhado) exige `plugin.json` no `force-include` do wheel. Resultado: `bash <(curl .../prumo_runtime_install.sh)` e `prumo update` falhavam no build (`Forced include not found: plugin.json`) a partir do público — o CI não pegava porque builda via sdist (que inclui o arquivo). O mirror passa a copiar `plugin.json` e `marketplace.json`; novo `test_mirror_dist_consistency.py` confere os `force-include` do wheel contra os `cp` do mirror — verificação textual de convenção (não um build do staging), que pega a omissão de um arquivo espelhado.

## [5.13.1] - 2026-06-25

### Changed
- **Refactor: parsing de pauta/markdown sai do `workspace.py` para `pauta_parsing.py`** (follow-up da #114) — `extract_section`, `parse_cobrar_date`, `is_item_visible_today`, `filter_by_due_date` e helpers (utilitários puros de texto/data, sem acoplamento com schema/render/repair) foram movidos para um módulo próprio. O `workspace.py` caiu de **1061 para 928 linhas** — saiu do teto do baseline do quality gate, onde uma adição legítima da Fatia 5 mal coubera. **Comportamento de execução inalterado** (lógica idêntica, nome do logger preservado), mas a localização importável dos helpers muda de `prumo_runtime.workspace` para `prumo_runtime.pauta_parsing` — módulo interno, sem API pública estável; todos os importadores do repositório (`daily_operator`, `briefing`, testes) foram atualizados.

## [5.13.0] - 2026-06-25

### Changed
- **O runtime materializa o `PERFIL.md` reduzido + árvore do workspace alinhada ao modelo modular** (#114 Fatia 5, fechamento) — fecha a convergência do perfil. O runtime passa a **criar o `PERFIL.md`** (identidade, áreas de vida, tom) no setup, junto com os outros módulos do `Agente/` — resolve a divergência em que o briefing exigia o `PERFIL.md` mas o runtime não o gerava (o "convidado sem crachá" apontado lá na Fatia 1). A árvore do workspace no `prumo-core.md` e no `file-templates.md` passa a mostrar os sete módulos do `Agente/` (PERFIL, PESSOAS, ROTINA, SAUDE, INFRA, PROJETOS, RELACOES), e todos entram na proteção contra sobrescrita. Novo `render_perfil_md` no runtime, coberto por teste. A **revisão semanal** passa a podar o `ROTINA.md` (a segunda porta de saída da contenção, junto da higiene) — fecha a política de contenção do ponto 5 da decisão.

## [5.12.0] - 2026-06-25

### Added
- **Contrato de escrita no calendário: ritual com hora vira evento** (#114 Fatia 4) — fecha o ciclo da convergência do perfil. O Prumo passa a poder **criar** um evento de calendário a partir de um ritual com hora (antes só lia a agenda e fazia RSVP/remarcar). Sempre **oferecido, nunca silencioso**: você aprova (em lote quando há vários), o Prumo cria uma **série recorrente** e remove o ritual do `PERFIL.md`/`ROTINA.md` (exclusividade). **Idempotência** por dupla checagem — tombstone no `REGISTRO.md` (`ritual X → agenda`) + evento no calendário —, então não duplica entre hosts. **Sem capacidade de escrita** (Calendar MCP read-only ou ausente): orienta a criar à mão e mantém o ritual no `ROTINA.md` até haver escrita, em vez de mascarar. Novo módulo canônico `escrita-calendario.md`, referenciado por setup, start e higiene.

## [5.11.1] - 2026-06-25

### Fixed
- **`runtime-paths.md` deixava de listar um script de higiene inexistente** (chore, descoberto no review da #114 Fatia 3) — a seção "Scripts oficiais" citava `prumo_claude_hygiene.py`, que não existe na arquitetura atual (a higiene é conduzida pelo agente). Removido da lista, com nota explicativa. Os `prumo_cowork_*` permanecem — existem em `scripts/` e são usados pelo doctor/install (a auditoria confirmou: só o de higiene era órfão). A "Observação" passou a apontar `scripts/` como local canônico (antes citava `skills/prumo/references/`, onde não há scripts).

## [5.11.0] - 2026-06-25

### Changed
- **Higiene migra ritual legado e cuida do ROTINA** (#114 Fatia 3) — a higiene assistida passa a detectar rituais no modelo antigo (seção "Lembretes recorrentes" do `PERFIL.md`, anterior à 5.9) e a **propor a migração por natureza**, com confirmação + backup + REGISTRO (nunca autosanitização): com hora → oferecer agenda; sem hora → `Agente/ROTINA.md`; sem mudar decisão → poda. É o caminho de migração assistida para os **workspaces já instalados**. A higiene também passa a cobrir o `ROTINA.md` na anti-inflação (linhas duplicadas, ritual com hora que deveria estar só na agenda, contexto que não muda decisão). Atualizados `higiene/SKILL.md` e `claude-hygiene.md`.

## [5.10.0] - 2026-06-25

### Changed
- **Onboarding classifica e popula o ritual por natureza** (#114 Fatia 2) — o setup e o start deixam de coletar "compromissos recorrentes" numa lista genérica e passam a roteá-los na hora: ritual **sem hora** → `Agente/ROTINA.md` (uma linha por padrão estável, só o que muda alguma decisão do Prumo); ritual **com hora** → oferecer criar na agenda (sem escrever no calendário sem o ok); o que não muda decisão → poda. O setup agora **cria e popula** o `ROTINA.md` no momento da geração — antes o ritual era roteado no texto mas nenhum passo o escrevia. A "Etapa 8: Rituais" do setup virou "Etapa 8: Horários do sistema": ela trata só horários de operação (briefing/revisão), não rituais de vida. Atualizados `prumo/SKILL.md` e `start/SKILL.md`.

## [5.9.0] - 2026-06-25

### Changed
- **Ritual deixa de morar no `PERFIL.md`: reclassificado por natureza** (#114 Fatia 1, do diagnóstico #111) — rituais recorrentes (lanche da escola, ginástica, buscar a criança) ressuscitavam entre hosts (Cowork ↔ Codex) porque viviam estáticos no `PERFIL.md` como "lembretes recorrentes", sem estado por ocorrência. Agora são roteados **por natureza**: com hora marcada → **agenda** (o Prumo oferece criar o evento, nunca escreve sem o ok do usuário); sem hora, mas que informa a rotina → **`Agente/ROTINA.md`** como contexto; sem mudar nenhuma decisão → não existe. A seção "Agendado / Lembretes" do `PAUTA.md` deixa de ser destino de lembrete recorrente (mantém o nome por compatibilidade do parser). O `PERFIL.md` é reduzido ao núcleo identidade/tom. **Sem Calendar MCP, o briefing alerta e orienta** a reestabelecer o acesso em vez de mascarar — compromisso com hora não lido não é o mesmo que agenda vazia. Atualizados `perfil-template.md`, `file-templates.md`, `runtime-file-governance.md`, `prumo/SKILL.md`, `start/SKILL.md`, `briefing-procedure.md`. Decisão arquitetural registrada no `DECISIONS.md` (2026-06-25); issue-mãe #114.

## [5.8.0] - 2026-06-24

### Changed
- **`decidir` mais inteligente: ações por conteúdo** (#109) — itens de inbox deixam de receber um menu genérico ("rotear / virar referência / arquivar") e passam a ter ações **por conteúdo**: vídeo (extrair/transcrever, resumir, abrir, ver-até), artigo/link (resumir, debater, ler-com-prazo), imagem (descrever/OCR), nota (virar tarefa/pauta/ideia). Os **links de conteúdo vêm ativos** (`<a target="_blank">`) — a regra offline da `decidir` vale para a mecânica (fontes/JS), não para os links do usuário. O `effect` de uma ação pode disparar outra capacidade (ex.: `extract_transcript`, `summarize`, `debate`), com o Claude fazendo a análise. O **"virar referência" passivo foi removido**: guardar exige motivo + tag (committal), e fragmento sem próxima ação vira ideia (`IDEIAS.md`), não pauta — alinhado a "Ideias não são ações". Guards de conteúdo em `test_decidir_skill.py`.
- **Extração de vídeo sem API paga** (#110) — o gancho `extract_transcript` é **soft-hook**: usa `youtube-transcript-api` (legendas grátis, sem API key) quando disponível; senão, metadados via fetch; senão, abrir + tarefa com prazo. **Nunca exige a API do Google (Gemini)**, yt-dlp, ffmpeg ou Whisper — quem resume/analisa é o próprio Claude. A `youtube-extractor` não é empacotada no Prumo (feriria a portabilidade multi-cliente).

## [5.7.1] - 2026-06-24

### Fixed
- **Sem runtime no PATH, o briefing não avisava de versão nova** (#106) — o banner automático é do CLI do runtime; sem `prumo` no PATH, o fluxo manual deveria fazer a comparação remota (Passo 2 do `version-update.md`), mas a pulava: o passo tinha cara de "fonte disponível" e a regra "Nunca use WebFetch" (escopada a não corromper o core) era generalizada, deixando o agente sem caminho sancionado para buscar o `VERSION` remoto. Resultado: falso "sem drift" mesmo com versão nova publicada. Agora o Passo 2 é ação imperativa — **buscar o `VERSION` remoto via WebFetch/`curl` para comparação é explicitamente permitido** (a proibição vale só para aplicar update / reescrever o core); sem nenhum jeito de buscar, o agente **avisa** que não checou em vez de declarar "em dia". Reforçado em `briefing-procedure.md` e `briefing/SKILL.md` (preflight inclui comparação remota). Guard de conteúdo em `test_version_warn_manual.py`.

## [5.7.0] - 2026-06-23

### Changed
- **O briefing volta a ser a curadoria rica, não o cartão do runtime** (#104, Fatia 1) — corrige um beco sem saída: no caminho do runtime, a ação "briefing" rodava `prumo briefing` (circular) e a curadoria de email/agenda só acontecia quando o runtime falhava. Agora o cartão do runtime é a **prévia** (retrato rápido local) e o **briefing** é sempre a curadoria rica do agente (email/agenda via MCP + panorama numerado → `decidir`). A ação `briefing` do menu vira `host_prompt_action` que cede a vez ao agente; `prumo start`/`prumo:abrir` seguem entregando a prévia e encerrando. Sem MCP, o briefing entrega o panorama local e declara email/agenda indisponíveis (governança multi-cliente), nunca caindo de volta no cartão. Atualizados `briefing/SKILL.md`, `briefing-procedure.md` (Passo 0 reescrito, anti-loop), `cowork-runtime-bridge.md` (regra `/briefing`) e os templates. +3 testes.

### Added
- **`prumo briefing --mark-done`** (#104) — registra "briefing feito hoje" sem montar o painel. A curadoria rica marca o dia ao final, em vez de o runtime marcar ao montar o cartão.

## [5.6.0] - 2026-06-23

### Added
- **Skill `decidir` — superfície de decisão interativa (Fase 1)** (#102) — quando há muitos itens para despachar de uma vez (briefing com 6+ itens acionáveis, triagem de inbox, pilha de pendências), o Prumo gera um documento HTML offline onde o usuário decide item a item, com **ações contextuais por item** (responder, arquivar, adiar, delegar, confirmar, descartar...) escolhidas de uma allowlist por tipo. O usuário abre no próprio browser, despacha, clica "Copiar respostas" e cola de volta; o Prumo lê um bloco JSON (`prumo_decidir_report.v1`) e executa em camadas — rascunhar/registrar/arquivar-com-destino sem confirmar, mas pedindo confirmação para enviar email/cobrança, recusar/remarcar com terceiros ou remover item de inbox. Tema escuro alinhado à landing, 100% offline (sem rede). Forkada da mecânica do `crivo`. Inclui `SKILL.md`, `assets/template.html`, `assets/Boliand.otf` e references com a allowlist e exemplos de cards.

### Changed
- **Briefing oferece despacho visual acima de 6 itens** (#102) — quando o panorama tiver 6+ itens acionáveis, o briefing oferece o despacho no formato visual da skill `decidir` (reusando os números do panorama), além do chat. Aditivo: o panorama numerado em chat continua sendo a camada base; o usuário pode forçar "quero visual" / "resolve no chat". Acoplamento brando — se a geração falhar, cai no despacho em chat. A geração automática pelo fast-path do runtime fica para fase posterior.
- **`sanitize` limpa documentos efêmeros da `decidir`** (#102) — HTMLs antigos em `.prumo/state/decidir/` (> 14 dias) entram nos gatilhos de sanitização.

## [5.5.0] - 2026-06-21

### Added
- **Filtro de cobrança no briefing** (#91) — itens da `PAUTA.md` com marker `| cobrar: DD/MM` só entram no briefing quando a data é hoje, véspera ou passada (atrasado sempre aparece). Item sem marker aparece sempre. Marker malformado ou ambíguo: fail-open (mostrar o item — melhor ruído que perda silenciosa). Instrução no módulo `briefing-procedure.md` (Passo 3 e item 4 da entrega).

### Changed
- **Kickoff em workspace fresh independe de briefing prévio** (#63) — `build_daily_actions` agora oferece a ação `kickoff` como primeira opção sempre que o workspace é fresh, mesmo que já tenha havido briefing no dia. Antes, workspace fresh com briefing já registrado caía em "organizar o dia" sobre um workspace vazio — exatamente o anti-padrão que a #63 quer eliminar da primeira experiência. 8 testes novos em `test_daily_operator.py` (primeira cobertura direta de `build_daily_actions` e `is_fresh_workspace`).
- **Consolidação dos mapas do workspace e aposentadoria do `Agente/INDEX.md`** (#97) — o `## Mapa do workspace` do `AGENT.md` vira a fonte canônica única de navegação. O `Agente/INDEX.md` foi aposentado: sai da leitura recomendada e da faxina, e o runtime para de gerá-lo (identidade resolve por schema → `AGENT.md` → INDEX legado). Workspaces antigos preservam o arquivo como tombstone com backup na migração. Corrige o drift `Prumo/skills/` → `.prumo/skills/` (#77), completa o `runtime-file-governance.md` e extrai `identity.py`. +20 testes.

## [5.4.0] - 2026-05-14

### Added
- **Discovery de skills sem plugin** (#90) — `CLAUDE.md`, `AGENTS.md` e `AGENT.md` agora contêm tabela dinâmica de skills gerada a partir de `.prumo/skills/*/SKILL.md`. Qualquer host que leia esses wrappers descobre as skills sem depender de plugin registry. Mini-parser de frontmatter YAML (sem PyYAML) extrai name + description com suporte a block scalars (`>`, `>-`, `|+`). `repair` atualiza wrappers quando dispatch muda, mesmo sem drift de versão. Wrappers pré-#90 sem managed block são substituídos sem duplicação. Pipe (`|`) em conteúdo é escapado na tabela. 16 testes em `test_skills_dispatch.py`.
- **Comando `prumo update`** (#86) — atualiza o runtime pra versão remota mais recente. Detecta método de instalação via marker JSON granular em `~/.local/share/prumo/install-method.json` (`%LOCALAPPDATA%/prumo/...` em Windows, com suporte a `XDG_DATA_HOME`). Fallback via `importlib.metadata`. Modos: `--check` reporta versão remota sem executar; `--dry-run` mostra plano sem executar; `--format json` saída estruturada. Sem flags, executa update real via install script com temp file + canal explícito (pip ou curl). `prumo upgrade` é alias de compatibilidade. Confirmação interativa obrigatória, `--yes` pra automação. Pós-update hooks executam `prumo repair` automático. 35 testes em `test_update.py`.
- **Version check passivo** (#87) — banner educado em cada invocação quando existe versão nova. TTL de 24h com cache local, cooldown de 7 dias após dismiss, supressão em `--format json` e ambientes não-interativos. 30 testes em `test_version_check.py`.
- **Host adapters** (#85) — `prumo setup` e `prumo repair` criam symlinks de convenção de host (`.claude/skills/` para Claude Code/Cowork, `.agent/skills/` para Antigravity) apontando pra `.prumo/skills/`. Fallback copy em ambientes sem symlink (Windows). Manifest JSON v1.0 em `.prumo/state/host-skills.json`. Preservação de diretórios não-gerenciados do usuário com guard `_is_unmanaged()`, validação de shape do manifest via `_safe_adapters_list()`, rebuild defensivo via `_rebuild_manifest()` usando managed_set. 23 testes em `test_host_adapters.py`.

### Fixed
- **`prumo repair` agora detecta drift de versão, preservando conteúdo autoral em wrappers de raiz** (#84) — `repair` lê `prumo_version` do `PRUMO-CORE.md`, compara com `runtime.__version__`, e se houver drift: move sistema/canonical pra backup, regenera, e atualiza bloco gerenciado dos wrappers via merge preservando conteúdo autoral fora dos delimitadores `<!-- prumo:begin -->`.
- **`prumo repair` agora restaura skills ausentes em `.prumo/skills/`** (#89 Finding 1) — antes, `repair_workspace()` não chamava `install_skills()`, então se uma skill era apagada de `.prumo/skills/`, os symlinks de host adapter ficavam quebrados e o repair reportava sucesso. Agora `repair_workspace()` reinstala skills do repo antes de reparar host adapters.
- **`create_host_adapters()` não sobrescreve mais diretório real do usuário com manifest stale** (#89 Finding 3) — antes, se o manifest registrava um par `(host, skill)` como gerenciado e o usuário substituía o symlink por diretório real com conteúdo customizado, `create_host_adapters()` destruía o diretório. Agora `_is_unmanaged()` exige marcador explícito `.prumo-managed` em diretórios reais — manifest stale não é autoridade suficiente pra destruir conteúdo do usuário.
- **Convenção canônica de backups: `.prumo/backups/<scope>/<timestamp>/`** (#81 P3.8) — convergência de paths de backup divergentes entre `repair`, `migrate` e `migrate-skills`.

### Tests
- 10 testes novos em `test_repair.py` (drift, idempotência, preservação autoral, restauração de skills).
- 24 testes em `test_host_adapters.py` (criação, repair, preservação de dirs não-gerenciados, manifest corrupto, proteção contra manifest stale em create e repair).
- 12 testes em `test_version_sync.py` (11 fontes canônicas + exceção documentada do Codex marketplace).
- 35 testes em `test_update.py`, 30 em `test_version_check.py`.
- 16 testes em `test_skills_dispatch.py` (frontmatter parser, dispatch block, setup/repair integração, pre-#90 migration, AGENT.md root dispatch).
- Suite total: 233 testes verdes.

### Docs
- **README.md** (#88) — instalação canônica via terminal (`curl | bash`) primeiro, marketplace como canal opcional. Tabela de status de hosts. Seção de migração entre layouts.
- **README.md** (#80) — adicionado como 11ª fonte canônica de versão no linter `test_version_sync.py`.

### Governance
- **Workflow `zombie-issue-detector`** (#78) — detecta issues com comentário de conclusão há >7 dias que permanecem abertas. Aplica label `status/zombie` + comentário explicativo. Roda toda segunda às 10h UTC.
- **Convenção anti-zombie em CLAUDE.md** (#78) — ao postar "implementação concluída", a próxima ação é fechar a issue.

## [5.3.0] - 2026-05-05

### Fixed
- **`prumo setup` em Windows não falha mais com `ZoneInfoNotFoundError`** — `pyproject.toml` ganhou dependência condicional `tzdata; sys_platform == "win32"`. A stdlib `zoneinfo` não traz dados de timezone embutidos em Windows (em macOS/Linux ela lê do sistema), o que quebrava `ZoneInfo("America/Sao_Paulo")` no step `Validate setup runs non-interactive on Windows` introduzido em [commit 3081d88]. Tornou o gap antigo visível.
- **Despacho do Cowork em invocação curta** (#64) — quando o usuário diz "prumo" cru, o host carregava `prumo:setup` por falta de skill dedicada à invocação curta, e acabava improvisando lendo `CLAUDE.md`. Agora o plugin tem skill nova `prumo:abrir` que dispara em "prumo", "ei prumo", "olá prumo" e segue o protocolo de dispatch (identidade mínima + scan leve + saudação proativa). Templates do `AGENT.md` e wrappers (`CLAUDE.md`, `AGENTS.md`) atualizados pra apontar a skill como instrução primária — o atalho `prumo` no shell vira atalho equivalente, não única via. Descriptions de `briefing` e `setup` aparadas: `briefing` não dispara mais em "bom dia" cru (alinhamento com decisão #69), `setup` requer intenção explícita de configuração e não dispara em "prumo" cru.
- **Comandos shell anunciados aos hosts agora batem com o parser** (#64 follow-up, audit Codex em #81 P1.2) — `--refresh-snapshot` foi removido de todos os lugares (4 templates/payloads + assinatura de `build_briefing_payload`). A flag foi removida do parser em algum momento mas continuou sendo anunciada, e o parâmetro `refresh_snapshot` em `build_briefing_payload` era dead code (recebido e nunca usado). Skill `prumo:abrir` corrigida pra usar `prumo` puro (root command não aceita `--workspace`). Placas antigas em 4 lugares (`render_wrapper_merge_block` em `workspace.py`, fallback chain em `agent-md-template.md`, texto interno de `briefing/SKILL.md` e `start/SKILL.md`) atualizadas pra apontar `prumo:abrir` como rota primária.
- **Skill `higiene` referenciava módulo inexistente** (`perfil-hygiene.md`) — corrigido para `claude-hygiene.md`, que é o módulo real (cita audit Codex em #81 P2.5).
- **Drift de versão em manifestos distribuídos e headers de skills canônicas** (#83, audit Codex em #81 P1.3) — 6 arquivos estavam declarando `5.1.1` enquanto runtime, `pyproject.toml`, `VERSION` e `plugin.json` raiz já estavam em `5.2.0`. Bumpados: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json`, `skills/prumo/references/prumo-core.md` (header `prumo_version`), `skills/prumo/references/modules/dispatch.md` e `skills/prumo/references/modules/load-policy.md` (headers `module_version`). `test_version_sync.py` expandido para cobrir todos os 10 lugares com `version`/`__version__` (mais teste dedicado documentando a exceção do `.codex-plugin/marketplace.json`, que não tem campo por design do schema do Codex). CI agora quebra automaticamente se algum manifesto sair de sincronia.
- **Wheel publicado agora carrega skills, plugin.json e VERSION** (#82, audit Codex em #81 P1.1) — antes, o wheel empacotava só `runtime/prumo_runtime/`, e instalações via `pip install` ou `curl | bash` produziam runtime órfão. `prumo setup` levantava `TypeError` porque `install_skills()` fazia `repo / "skills"` quando `repo_root_from()` retornava `None`. Fix em três frentes: (1) `pyproject.toml` ganhou `[tool.hatch.build.targets.wheel.force-include]` mapeando `skills/`, `plugin.json` e `VERSION` para `prumo_runtime/_bundled/` dentro do package; (2) `repo_root_from()` ganhou fallback que aponta para `_bundled/` quando subir a árvore não encontra repo real (caso típico de wheel em `site-packages/`); (3) `install_skills()` trata `repo is None` graciosamente com retorno vazio em vez de crashar. Todos os call sites de `repo_root_from()` (em `templates.py`, `briefing.py`, `start.py`, `inbox_preview.py`) automaticamente passam a funcionar em wheel install sem mudanças individuais. Adicionado job CI `wheel-install-smoke` que constrói wheel, instala em venv limpo, roda `prumo setup` e verifica que `.prumo/skills/abrir/SKILL.md` + `.prumo/system/PRUMO-CORE.md` (com `prumo_version: 5.2.0`) materializam corretamente — defesa permanente contra essa categoria de bug. Validado manualmente em venv Python 3.11 antes do commit.
- **sdist tarball agora contém os assets necessários pra reconstruir o wheel** (#82 follow-up apontado por Codex) — o `force-include` do wheel é resolvido em build time a partir do CWD, mas como `[tool.hatch.build.targets.sdist].include` não listava `skills/` nem `plugin.json`, o sdist saía sem esses arquivos e tentar reconstruir wheel a partir do sdist extraído falhava com `FileNotFoundError: Forced include not found`. Adicionado `/skills` e `/plugin.json` ao include do sdist. Job `wheel-install-smoke` ganhou steps que (a) validam `prumo start --format json` e `prumo briefing --format json` retornando `canonical_refs` apontando pro `_bundled/` (subindo o sarrafo de "produto não crash" para "produto não empobrecido"), e (b) fazem roundtrip sdist → wheel verificando que o wheel reconstruído contém o bundle.

### Added
- **Skill `prumo:abrir`** ([commit d213cfe]) — porta de entrada para invocação curta. Curta de propósito: redirect pro módulo `dispatch.md` que já existia. Resolve #64 sem mexer no namespace de core (alternativa B, renomear `skills/prumo/` pra `skills/setup/`, foi descartada por arrastar `references/`, `references/modules/` junto, ficando incoerente — `briefing` lendo módulo canônico de dentro de pasta chamada `setup`).
- **Teste `test_announced_commands.py`** — valida que todos os comandos shell anunciados aos hosts (via templates, payloads, skills) existem de fato no parser do CLI. Defesa contra a categoria de bug pego pelo Codex em #81 P1.2 (templates/payloads anunciando flags ou comandos que o parser não aceita).

- **Comando `prumo migrate-skills`** ([commit daf9c6c]) — migra workspaces pré-5.2.0 (skills em `Prumo/skills/` ou `Prumo/skills_OLD/`) para a estrutura nova (`.prumo/skills/`). Pre-flight obrigatório consulta `DECISIONS.md` por tópicos relevantes (`skills-distribution`, `workspace-layout`) e mostra plano antes de executar. Backup automático em `.prumo/backup/relocate-skills-<timestamp>/`. Re-renderiza `Prumo/AGENT.md` e `.prumo/system/PRUMO-CORE.md` via `repair_workspace`. Loga em `.prumo/logs/architectural-ops.log` (formato `<ISO>\t<op>\t<message>`). Idempotente: workspaces já migrados, sem skills, ou em estado ambíguo saem limpos. Flag `--yes` pula confirmação para automação. Resolve a Fase 3 plena da #77 e plumba a Melhoria 6 da #78 num caso de uso real.

### Tests
- 17 testes novos em `test_migrate_skills.py` cobrindo todos os 5 estados do detector, idempotência, workspace inválido, pre-flight em modo TTY e não-TTY, execução com `--yes`, formato do log e busca em `DECISIONS.md`.
- `test_announced_commands.py` (3 testes) — valida que todo comando shell anunciado em template/payload existe no parser. Defesa permanente contra a categoria do bug do Codex (#81 P1.2).
- `test_version_sync.py` ampliado — `VERSION_SOURCES` cobre 10 lugares (manifestos `.claude-plugin/`, `.codex-plugin/`, headers de `prumo-core.md`/`dispatch.md`/`load-policy.md`, plus `pyproject`/`VERSION`/`__init__.py`/`plugin.json`/`marketplace.json`). Mais teste dedicado documentando que `.codex-plugin/marketplace.json` não tem campo `version` por design do schema do Codex.
- Job CI novo `wheel-install-smoke`: build wheel via `python -m build`, instala em venv limpo, roda `prumo setup`, verifica que as 8 skills + `PRUMO-CORE.md` materializam, valida `prumo start --format json` e `prumo briefing --format json` apontam `canonical_refs` pro `_bundled/`, e roda roundtrip sdist → wheel pra garantir que o tarball reconstrói o wheel completo.
- Suite total: 117 testes verdes (eram 96 na 5.2.0; +17 do migrate-skills, +3 dos comandos anunciados, +1 do codex-marketplace exception).

### Docs
- README ganha seção "Migração entre layouts" mapeando as três eras (pré-#65, #65, #77) e os comandos correspondentes (`prumo migrate` e `prumo migrate-skills`).
- README atualiza versão para `5.2.0` (estava `5.1.1` por débito do release anterior).
- `gotchas.md` atualiza a entry "Versoes fora de sincronia" — para de descrever auditoria como manual e aponta `test_version_sync.py` como validador automático em CI.
- `gotchas.md` ganha entry sobre `zoneinfo` em Windows precisar do pacote `tzdata` (com regra de não adicionar incondicional).

### Governance
- Protocolo de revisão Codex consolidado nesta release: cada ajuste a uma issue de bug ou packaging foi seguido de comentário detalhado na issue + pedido explícito de review do @codex. O protocolo pegou três bugs reais nesta janela: comandos shell inválidos sendo anunciados (#82 P1.2 follow-up), placas antigas competindo com `prumo:abrir` em arquivos não tocados pelo commit inicial (#82 P2.4), e sdist tarball saindo sem skills (#82 follow-up posterior à aprovação inicial). Vale a pena.

## [5.2.0] - 2026-05-04

### Changed
- **Skills moram em `.prumo/skills/`** (pasta de infraestrutura invisível), não mais em `Prumo/skills/` (visível). Substitui parcialmente a decisão de 2026-04-15 (#65) — preserva a cadeia de fallback (slash → CLI → skill direto) que motivou a #65, mas alinha o destino ao princípio workspace-first registrado em 2026-04-22 (#73): infra invisível em `.prumo/`, dados visíveis em `Prumo/`. Resolve drift detectado na validação operacional da #73, em que `Prumo/skills/` fora renomeada pra `Prumo/skills_OLD/` sem destino articulado.
- **Workspaces existentes precisam migração manual nesta versão**. O comando `prumo migrate skills-to-system` (com pre-flight obrigatório) será adicionado em release subsequente. Migração manual hoje: mover `Prumo/skills_OLD/` (ou `Prumo/skills/`, dependendo do estado do workspace) para `.prumo/skills/`, deletar `Prumo/AGENT.md` e `.prumo/system/PRUMO-CORE.md`, e rodar `prumo repair --workspace <path>` para regenerar com os caminhos novos.

### Governance
- **`DECISIONS.md` ganha índice temático no topo + vocabulário controlado de tópicos**. Cada nova entrada inclui campo "Relações com decisões anteriores" (revoga, estende, mantém, ou "nenhuma identificada após consulta ao índice"). Entradas anteriores não são reescritas. Plumagem da Melhoria 1, 2 e 3 da #78 ([commit cb5ef3f]).
- **Workflow `needs-review-detector` em `.github/workflows/`** marca toda segunda às 9h UTC issues que parecem concluídas com label `status/needs-review` para revisão humana antes de fechar. Heurística com negation patterns; não fecha automaticamente. Plumagem da Melhoria 5 da #78 ([commit 965de71]).
- **CLAUDE.md ganha checklist operacional explícito de 6 passos** antes de qualquer operação arquitetural, e bloco específico sobre operações manuais (`mv`/`rm`) com efeito arquitetural exigindo commit de registro. Aplicado retroativamente: a renomeação `Prumo/skills/` → `Prumo/skills_OLD/` em 22/04 (#73) é citada como exemplo do padrão de fantasma git que esta regra previne ([commit cb5ef3f]).

### Fixed
- **`prumo setup` roda em CI e stdin redirecionado sem `EOFError`** (#72). `prompt_choice` e `ask_if_missing` detectam stdin não-TTY (ou env var `PRUMO_NONINTERACTIVE`); prompt com default usa default + log explícito; sem default, falha com mensagem clara. Windows CI ganha step `Validate setup runs non-interactive on Windows` que valida o caminho de automação ([commit 3081d88]).
- **Truncate do `hottest` no panorama do briefing**: `list_or_placeholder` agora aplica `shorten_pauta_item` em cada item (extrai `[tag] **título** | cobrar: DD/MM`), não despeja a descrição inteira. Suffix `(+N)` quando há overflow. Antes, panorama virava muro de texto de 1500+ chars ([commit 8237392]).

### Tests
- 96 testes verdes (eram 90 na 5.1.1; +6 em `NonInteractiveStdinTests`).

### Docs
- README e CHANGELOG não citam mais `Prumo/skills/` em paths (referências históricas a `Prumo/skills_OLD/` foram preservadas como contexto na decisão arquitetural).
- Convenção de assinatura: commits redigidos por agente incluem trailer `Co-authored-by: Claude (Cowork) <noreply@anthropic.com>`. Tharso continua como autor primário (aprova e dirige), agente vira co-autor.

## [5.1.1] - 2026-04-22

### Fixed
- **Menu de alternativas no briefing e no start para de colapsar em "Ver lista completa"**: quando `next_move` estava definido, o renderer enterrava todas as opções nomeadas (briefing, continue, process-inbox, organize-day, align-core) atrás de 4 genéricas (Aceitar/Lista/Estado/Tá bom). Agora os dois renderers surfam até 5 alternativas nomeadas + "Ver estado técnico" + "Tá bom por hoje". Abrir sessão com "prumo" cru mostra de cara os caminhos disponíveis em vez de tratar briefing como única possibilidade.
- **Drift de versão entre workspace e runtime vira opção explícita no menu**: quando `core_outdated` é detectado, a opção `align-core` aparece como item nomeado com label humano contextual ("Atualizar o motor (core X → runtime Y)") e o comando `prumo migrate` inline. Antes, o drift aparecia só no preflight e a opção de atualizar ficava enterrada em "Ver lista completa".

### Changed
- `daily_operator.py`: novo helper `render_action_menu_lines(actions, next_move, workspace)` compartilhado entre `start` e `briefing`. Prioridade explícita: align-core, briefing, continue, process-inbox, organize-day, repair, kickoff. Source of truth única para renderização de menu.
- `suggest_core_alignment_action` passa a gerar label dinâmico usando as versões reais do workspace em vez do texto técnico genérico "Alinhar core e wrappers canônicos".

### Tests
- 4 novos testes cobrindo os dois bugs (2 em `test_start.py`, 2 em `test_briefing.py`). Total: 45 testes verdes.

### Docs
- Gotchas.md ganha entrada "Menus colapsados escondem sinais de primeira classe" para prevenir regressão.

## [5.1.0] - 2026-04-22

### Added
- **Codex CLI como target de primeira classe**: novo `.codex-plugin/plugin.json` + `.codex-plugin/marketplace.json` com schema próprio do Codex (source url, policy, category). Instalação agora funciona via `codex plugin marketplace add https://github.com/tharso/prumo.git`.
- **Antigravity (Gemini) como target de primeira classe**: novo `scripts/prumo_antigravity_install.sh` que copia `skills/` pra `~/.gemini/antigravity/skills/` (escopo global, default) ou `<pwd>/.agent/skills/` (escopo workspace, via `--scope workspace`). Funciona com checkout local ou snapshot baixado via curl. Usa rsync quando disponível, cai em `cp -R` quando não.
- **Receita de instalação documentada pros quatro canais**: README reorganizado em seções Runtime, Cowork/Claude Code, Codex CLI, Antigravity. Zero ambiguidade sobre qual comando rodar em cada host.

### Changed
- Mirror workflow (`.github/workflows/mirror-to-prumo.yml`) agora inclui `.codex-plugin/` e `scripts/prumo_antigravity_install.sh` no subset distribuído pra `tharso/prumo`.
- Estrutura no README atualizada pra refletir `.claude-plugin/`, `.codex-plugin/` e `scripts/` como cidadãos de primeira classe. `docs/` removido do diagrama (foi removido do repo em 2026-04-14).

### Docs
- Decisão arquitetural "Distribuicao multi-cliente" registrada em `DECISIONS.md` como contrato: adicionar novo host exige manifesto próprio, script de instalação, inclusão no mirror e linha no CHANGELOG. Nenhum host pode receber feature que dependa de capacidade exclusiva dele.

## [5.0.0] - 2026-04-22

### Infrastructure (breaking for direct cloners, transparente pro usuário do plugin)
- **Split dev/dist**: o desenvolvimento do Prumo mudou de casa pra `tharso/prumo-dev` (repo aberto com issues, history, reviews). `tharso/prumo` virou espelho público limpo, populado automaticamente a cada push em `prumo-dev/main` por workflow de CI. Quem instala via marketplace (Cowork, Claude Code), `pip install prumo-runtime` ou clone direto não muda nada — a URL pública continua `tharso/prumo`. O espelho só carrega o subset distribuível (`skills/`, `runtime/prumo_runtime/`, `.claude-plugin/`, README, LICENSE, CHANGELOG, VERSION, pyproject, scripts de runtime). Arquivos internos de dev (`DECISIONS.md`, `CLAUDE.md`, `AGENT.md`, `.github/`, `dev-archive/`, gotchas, etc.) ficam em `prumo-dev` e não vazam pro usuário final.
- **Major bump**: quebra de contrato apenas para quem clonou direto de `tharso/prumo.git` antes do split, porque a history foi reescrita (force-push do mirror). Instalação via plugin manager e `pip` são transparentes.
- **Não commitar em `tharso/prumo` direto**: qualquer PR, commit ou tag nesse repo é sobrescrito no próximo espelhamento. Desenvolvimento acontece em `prumo-dev`, pronto.

### Scope
- MVP limpo de fumaça: multi-conta e Apple Reminders saem do horizonte ativo do produto. Continuam como história e código legado onde já existirem, mas deixam de aparecer no contrato principal, nos playbooks e na conversa do dia.
- Gmail, Google Calendar e Google Drive passam a entrar no MVP preferencialmente via conectores oficiais/MCP do host. A integração Google direta no runtime fica rebaixada para fallback/infra futura.

### Changed
- O `start --format json` ficou mais seco para adapters: `state_flags` agora carrega só o que move decisão do MVP, sem puxar Apple Reminders de volta para a mesa.
- Os templates do workspace ficaram mais explícitos sobre a ordem correta de consumo do JSON: primeiro `degradation`, `next_move`, `selection_contract` e `state_flags`; a prosa vem depois.
- `prumo setup` parou de agir como despejador de arquivos. Agora ele roda em etapas curtas, pode pedir o caminho do workspace quando ele não vier por flag e cria workspaces novos no layout alvo: wrappers leves na raiz, memória viva em `Prumo/` e infraestrutura local em `/.prumo/`.
- `prumo migrate` deixou de ser maquiagem de workspace legado. Agora ele faz o transplante flat→nested, move memória viva para `Prumo/`, estado técnico para `/.prumo/`, recria wrappers mínimos na raiz e guarda backup antes de trocar as placas de lugar.
- `prumo` em workspace recém-nascido deixou de sugerir briefing de apartamento vazio. Quando ainda não existe tração real, a primeira ação passa a ser uma sessão de arranque guiada em vez de panorama ornamental do nada.
- O `kickoff` deixou de ser bilhete vago para host improvisar. `start --format json` agora expõe `kickoff_contract`, `initial_question` e regras para a primeira devolução organizada. O contrato passou a ser dump-first: primeiro o usuário despeja o caos, depois o Prumo organiza em poucos blocos e só então afunila.
- A entrada do kickoff ficou mais limpa: `prumo` em workspace recém-nascido já entra no convite de despejo inicial, sem gate artificial de `aceitar` antes da conversa começar.

### Docs
- Os playbooks de `Codex`, `Claude Code`, `Antigravity` e `Gemini CLI` agora registram, sem charada, como consumir `start/briefing` estruturados sem voltar ao vício de pescar string.
- Wrappers e playbooks agora também proíbem um vício mais específico e igualmente chato: narrar bastidor na invocação curta (`vou acionar o runtime`, `vou ler o JSON`, `vou abrir arquivo`). O host executa primeiro e fala depois.
- O canon agora ganhou um contrato explícito para contexto externo via host em [canon/contracts/host-external-context.md](/Users/tharsovieira/Documents/DailyLife/Prumo/canon/contracts/host-external-context.md). Em português menos solene: Gmail, Calendar e Drive entram preferencialmente pelo conector oficial do host, e o Prumo continua dono do sentido do dia.
- O canon agora também ganhou [canon/contracts/host-context-normalization.md](/Users/tharsovieira/Documents/DailyLife/Prumo/canon/contracts/host-context-normalization.md), para impedir que cada host despeje seu próprio dialeto cru no briefing e chame isso de integração.
- O canon agora ganhou [canon/orchestration/kickoff.md](/Users/tharsovieira/Documents/DailyLife/Prumo/canon/orchestration/kickoff.md), separando briefing de sessão de arranque e impedindo que workspace virgem receba panorama ornamental como presente de boas-vindas.
- Novo [WORKSPACE-LAYOUT-AND-ADOPTION-PLAN.md](/Users/tharsovieira/Documents/DailyLife/Prumo/WORKSPACE-LAYOUT-AND-ADOPTION-PLAN.md), fixando a proxima cirurgia do produto: raiz minima, memoria viva em `/Prumo/`, sistema em `/.prumo/`, overlay em `/Prumo/Custom/` e `setup` menos porteiro perdido.
- Novo [HOST-CONSUMPTION-VALIDATION.md](/Users/tharsovieira/Documents/DailyLife/Prumo/HOST-CONSUMPTION-VALIDATION.md), transformando “validação real de host” em protocolo curto em vez de mito oral de corredor.
- O protocolo de consumo por host agora cobre também o pré-cenário de `migrate` para workspaces legados, porque ignorar a primeira pedra real do caminho seria um bom jeito de chamar teatro de validação de campo.
- Relatórios de validação do `Claude Code` e do `Antigravity` ficaram registrados em [validation/host-consumption/claude-code-2026-03-28.md](/Users/tharsovieira/Documents/DailyLife/Prumo/validation/host-consumption/claude-code-2026-03-28.md) e [validation/host-consumption/antigravity-2026-03-28.md](/Users/tharsovieira/Documents/DailyLife/Prumo/validation/host-consumption/antigravity-2026-03-28.md).
- O README e a bridge de Apps Script foram alinhados a uma decisão menos histérica: multi-conta fica documentado como ponte futura, mas sai do MVP. Uma conta Google bem integrada basta para a primeira entrega.

## [4.19.0] - 2026-04-20

### Removed
- **HANDOVER sai do produto do usuário (issue #68).** `HANDOVER.md`, `HANDOVER.summary.md` e o comando `/prumo:handover` deixam de fazer parte do contrato do usuário final. A prática era ferramenta de desenvolvimento do Prumo vazando pro produto. A coordenação entre múltiplos agentes agora acontece exclusivamente via `.prumo/state/agent-lock.json` (lock curto, sem narrativa).
- Referências a handover removidas de `prumo-core.md`, `briefing-procedure.md`, `load-policy.md`, `multiagent.md`, `interaction-format.md`, `file-protection-rules.md`, `changelog-setup.md`, `file-templates.md` e `skills/prumo/SKILL.md`.

### Changed
- **Sanitize refocalizada**: escopo passou a ser exclusivamente `.prumo/` (sistema). Cuida de backups velhos, cache expirado e arquivos de estado que crescem demais. Não toca em arquivos do usuário.
- **Faxina sem duplicação**: a limpeza de estado técnico saiu da faxina. Agora a triade é clara: `sanitize` cuida do sistema (`.prumo/`, automático, cooldown), `faxina` cuida de arquivos do usuário (`Prumo/`, automático no briefing), `higiene` cuida de manutenção assistida do workspace do usuário (pergunta antes de mexer).
- Multiagente (`multiagent.md`) reescrito como lock-only. Sem handover narrativo, sem validação cruzada PENDING/REJECTED.

## [4.16.6] - 2026-03-27

### Fixed
- O instalador do runtime para macOS/Linux deixou de depender de um checkout local implícito. Quando for executado via `curl`/process substitution, ele agora baixa um snapshot do repositório e instala a partir dali, em vez de tropeçar em `/dev` como se isso fosse o projeto.
- O README agora também explicita o caminho certo para quem quer instalação editável de desenvolvimento a partir de um clone local.
- `runtime/tests/test_start.py` deixou de apodrecer no calendário. Os cenários que dependiam de "briefing hoje" e "briefing ontem" agora calculam datas relativas ao fuso local em vez de ficar presos a março de 2026 como mosquito no âmbar.

## [4.16.5] - 2026-03-25

### Changed
- O loop diário ficou mais magro: `workflow-scaffold` saiu das ações padrão de `start` e `briefing`. A estrutura continua existindo, mas parou de pedir palco antes de ter peça.
- O `start` e o `briefing` em texto ficaram menos painel de controle e mais operador: quando há `next_move` claro, a saída humana para de despejar cardápio completo e passa a conduzir pelo movimento recomendado.
- `Apple Reminders`, quando está fora de foco ou desconectado, deixou de roubar bloco próprio no briefing padrão. Continua no estado técnico, mas saiu da sala principal.

### Fixed
- O produto parou de empurrar complexidade prematura para a primeira tela do dia. Menos vitrine, mais condução.

## [4.16.4] - 2026-03-25

### Added
- `start` e `briefing` agora expõem `selection_contract`, deixando explícito que `1`, `a`, `aceitar`, `seguir` e equivalentes curtos devem executar `next_move` direto, sem rerodar `start` nem devolver menu por insegurança.
- Quando o core do workspace estiver defasado, o runtime passa a oferecer ação concreta de alinhamento (`align-core`) em vez de fingir que drift é nota de rodapé decorativa.

### Changed
- `adapter_hints` e `daily_operation` agora carregam regras mais duras de interação para host: confirmação curta executa a ação recomendada e, depois da execução, o correto é relatar resultado e mudanças na documentação viva antes de abrir novas opções.

### Fixed
- O contrato ficou menos aberto à interpretação criativa do host. Traduzindo: menos maître indeciso, mais operador.

## [4.16.3] - 2026-03-25

### Changed
- `start` e `briefing` passaram a expor `next_move` explicitamente. O runtime parou de sugerir uma coisa e entregar outra escondida na fila de ações.
- A ordenação de `actions[]` agora acompanha melhor o estado do dia: se já houve briefing e existe frente quente, a continuação sobe; se a fila está encostada, a triagem sobe; se o dia ainda não abriu, briefing continua primeiro.
- `daily_operation` agora declara regras de conversa e de documentação viva, porque host sem cerca tende a confundir ajuda com reforma.

### Fixed
- O Prumo ficou menos “menu de restaurante” e mais operador diário: menos opções genéricas, mais condução para a próxima jogada plausível.

## [4.16.2] - 2026-03-23

### Added
- Novo comando canônico `prumo inbox preview`, porque o preview do Inbox4Mobile já era parte real do produto e estava morando como capacidade implícita em vez de comando com endereço próprio.
- Nova camada compartilhada `inbox_preview.py`, reaproveitando a lógica de geração e leitura do preview sem deixar o `briefing` bancar dono exclusivo dessa peça.

### Changed
- `prumo start --format json` agora anuncia `inbox_preview_entrypoint` em `adapter_hints`. O host não precisa mais inventar nome de comando como quem escreve fanfic de CLI.
- O gerador de preview foi trazido para dentro do pacote do runtime, para a vitrine do inbox parar de depender do script escondido no plugin do Cowork.

### Fixed
- O gap entre “preview existe no Prumo” e “preview existe no runtime” foi finalmente fechado. Antes era um recurso verdadeiro com endereço falso. Agora os dois moram na mesma cidade.

## [4.16.1] - 2026-03-22

### Added
- Nova ação `process-inbox` no operador diário, para o runtime parar de agir como se fila encostada fosse detalhe cosmético.
- Novo workflow de CI em [ci.yml](/Users/tharsovieira/Documents/DailyLife/Prumo/.github/workflows/ci.yml), com suíte e smoke em `ubuntu-latest` e `macos-latest`, além de smoke real de install/update e comandos do runtime em `windows-latest`.

### Changed
- As ações estruturadas do runtime agora carregam `documentation_targets` e `outcome`, o que dá ao host instrução melhor sobre o que atualizar e o que deve sair de cada passo.
- `start` ganhou mais faro operacional: quando a fila está encostada, a sugestão deixa de bancar a paisagem e passa a mandar processar inbox.

### Fixed
- O core canônico do plugin e seus módulos voltaram a sincronizar com a versão do runtime. Release com placa torta é coisa de oficina desatenta.

## [4.16.0] - 2026-03-22

### Added
- Novo núcleo explícito de plataforma em `platform_support.py` e `capabilities.py`, para o runtime parar de agir como se “macOS por osmose” fosse arquitetura.
- Nova camada `daily_operator.py`, que formaliza o Prumo como operador diário: briefing, continuação, documentação viva e scaffolding de workflows.
- Novo arquivo autoral `Referencias/WORKFLOWS.md` criado pelo runtime, porque a próxima fase precisa de fundação para workflows sem fingir que eles já nasceram prontos.
- Novos scripts PowerShell `scripts/prumo_runtime_install.ps1` e `scripts/prumo_runtime_update.ps1`, abrindo a porta mínima funcional para Windows sem depender de rezas e screenshots.

### Changed
- `workspace_overview`, `context-dump`, `prumo start --format json` e `prumo briefing --format json` agora expõem `platform`, `capabilities` e `daily_operation`. O runtime finalmente passou a falar como produto, não só como checklist de integração.
- A saída de `start` e `briefing` agora carrega ações mais adultas: continuidade de trabalho, organização do dia, documentação viva e registro de candidatos a workflow.
- A integração Google deixou de depender implicitamente do Keychain do macOS. Fora do macOS, o runtime passa a usar storage local próprio, fora do workspace.
- `Apple Reminders` saiu do centro da fase atual. Continua existindo como provider e estado do runtime, mas agora aparece como backlog/degradação tolerável, não como bengala conceitual do produto.

### Docs
- `README.md` foi alinhado à fase nova: `Antigravity` como trilho principal do piloto, `Codex` como referência técnica, `Cowork` em backlog preparado e Windows oficialmente dentro do escopo.

## [4.15.5] - 2026-03-22

### Changed
- Os wrappers do workspace ficaram mais chatos com dois vícios que apareceram no campo: rodar comando extra sem necessidade e insistir na mesma linha depois de um erro explícito. Produto bom não precisa de tutor de obviedade, mas alguns hosts claramente ainda precisam.
- `prumo briefing` agora aceita `--format json`, porque alguns hosts claramente precisavam de uma porta estruturada oficial em vez de continuar batendo a cabeça na mesma flag inválida.

### Docs
- O playbook de `Antigravity` agora registra o reteste já com briefing estruturado oficial: a rota curta passou limpa, e o problema remanescente ficou mais honestamente concentrado em permissão por app.
- O playbook de `Antigravity` agora registra o resultado real do teste de campo: bem melhor do que o `Gemini CLI`, ainda longe de comportamento impecável.
- O plano de adapters agora fecha uma fotografia curta dos hosts já testados, o que evita transformar memória recente em lenda oral de corredor.
- Novo [COWORK-ADAPTER-PLAYBOOK.md](/Users/tharsovieira/Documents/DailyLife/Prumo/COWORK-ADAPTER-PLAYBOOK.md), separando sem açúcar duas coisas que estavam se misturando: `Cowork` como casca fina de shell e `Cowork` como invocação curta/nativa.
- O contrato de invocação e as notas de execução agora registram explicitamente que o `Cowork` ainda falha na rota curta e não deve ganhar licença para improvisar runtime via plugin/skill quando isso acontecer.
- `README.md`, wrappers e contrato de invocação agora também apontam a rota estruturada de briefing, para o host parar de achar que precisa inventar JSON em cima de prosa.

## [4.15.4] - 2026-03-21

### Changed
- `prumo start --format json` agora expõe `adapter_contract_version`, `workspace_resolution` e `adapter_hints`, para o adapter parar de jogar tarô em cima do runtime.
- Os wrappers gerados do workspace (`AGENT.md`, `CLAUDE.md`, `AGENTS.md`) agora dizem explicitamente que host bom lê esses metadados antes de inventar moda.

### Docs
- O contrato de invocação e o plano de adapters foram alinhados a esse JSON mais explícito, porque chamar isso de "detalhe de implementação" seria um ótimo jeito de quebrar cinco hosts ao mesmo tempo.
- Novo [CODEX-ADAPTER-PLAYBOOK.md](/Users/tharsovieira/Documents/DailyLife/Prumo/CODEX-ADAPTER-PLAYBOOK.md) fixando, sem misticismo, o que significa dizer que o Codex é o primeiro adapter implementado.
- Novo [CLAUDE-CODE-ADAPTER-PLAYBOOK.md](/Users/tharsovieira/Documents/DailyLife/Prumo/CLAUDE-CODE-ADAPTER-PLAYBOOK.md), para o projeto parar de tratar `Claude Code` como "Cowork sem vitrine".
- Novo [GEMINI-CLI-ADAPTER-PLAYBOOK.md](/Users/tharsovieira/Documents/DailyLife/Prumo/GEMINI-CLI-ADAPTER-PLAYBOOK.md), preparando o próximo host limpo para validação de campo.
- Novo [ANTIGRAVITY-ADAPTER-PLAYBOOK.md](/Users/tharsovieira/Documents/DailyLife/Prumo/ANTIGRAVITY-ADAPTER-PLAYBOOK.md), porque o fracasso do `Gemini CLI` não autoriza nem condenação automática nem ingenuidade automática no próximo host da família.

## [4.15.3] - 2026-03-20

### Changed
- `prumo start --format json` agora separa ação de shell e continuação conversacional com `kind`, `shell_command` e `host_prompt`, em vez de jogar tudo em `command` e esperar que o host seja vidente.
- O contrato de invocação passou a dizer isso com todas as letras, para Codex, Cowork, Gemini e companhia pararem de tratar prosa como terminal.

### Docs
- Novo [HOST-ADAPTER-IMPLEMENTATION-PLAN.md](/Users/tharsovieira/Documents/DailyLife/Prumo/HOST-ADAPTER-IMPLEMENTATION-PLAN.md) explicitando a próxima trilha: adapters por host, com taxonomia clara de que mesma família de modelo não significa mesmo adapter (`Cowork != Claude Code`, `Gemini CLI != Antigravity`).
- O plano de adapters agora inclui uma matriz de documentação oficial por host, distinguindo onde o terreno é sólido (`Codex`, `Claude Code`, `Gemini CLI`) e onde a execução ainda depende mais de teste de campo (`Cowork`, `Antigravity`).

## [4.15.2] - 2026-03-20

### Added
- `AGENTS.md` e `CLAUDE.md` gerados pelo runtime agora carregam instruções curtas de invocação (`Prumo` -> `prumo`, briefing explícito -> `prumo briefing --workspace . --refresh-snapshot`), em vez de só mandar o host "ler o outro arquivo" e rezar.
- Nova suíte `runtime/tests/test_templates.py` cercando esse contrato nos wrappers.

### Changed
- O template canônico `agents-md-template.md` parou de tratar adapter para Codex e afins como compatibilidade muda. Agora ele assume, em texto claro, que host bom bate em `prumo` e deixa o runtime dirigir.

## [4.15.1] - 2026-03-20

### Changed
- `prumo` sem subcomando agora cai em `start`, em vez de responder com erro de parser como se o usuário tivesse digitado o nome do produto de forma ofensiva.

### Fixed
- O smoke principal do runtime deixou de validar só `start` explícito e passou a cercar também a rota curta (`prumo` puro), que é justamente a que interessa para host e para gente normal.

## [4.14.1] - 2026-03-20

### Added
- Novo [INVOCATION-UX-CONTRACT.md](/Users/tharsovieira/Documents/DailyLife/Prumo/INVOCATION-UX-CONTRACT.md) registrando sem ambiguidade qual é a porta técnica atual (`prumo start`) e qual é a UX final desejada por host (`/prumo`, `@Prumo`, `bom dia, Prumo` ou equivalente).
- O bridge experimental do Cowork agora entende `start`, o que finalmente permite tratar invocação curta como adapter de verdade e não só como briefing com fantasia.

### Changed
- `prumo start` agora aceita override do caminho de client secrets via `PRUMO_GOOGLE_CLIENT_SECRETS`, em vez de depender só do caminho default de laboratório.
- A descoberta automática de workspace por CWD ganhou limite de profundidade. Subir até `/` toda vez não era pecado mortal, mas também não era exatamente sinal de juízo.
- O `SKILL.md` de briefing e o módulo `cowork-runtime-bridge.md` passaram a dizer explicitamente que a porta curta do host deve bater em `start`, não pular direto para briefing por reflexo condicionado.

### Fixed
- O bridge do Cowork deixou de bloquear `start` em workspace legado. Seria uma façanha bem idiota impedir justamente o comando que sabe mandar migrar.

## [4.15.0] - 2026-03-20

### Changed
- `prumo start` agora tenta inferir o workspace pelo diretório atual ou por um pai reconhecível antes de pedir `--workspace` como se o usuário estivesse solicitando visto.
- O menu de ações do `start` ganhou mais espaço e deixou de esconder `context-dump` quando o estado fica mais carregado.
- A sugestão de auth Google deixou de apontar para `/caminho/do/client_secret.json` como se placeholder fosse plano de produto. Se houver credencial padrão ou variáveis de ambiente, ele usa isso; se não houver, aponta para `--help` sem cinismo.

### Fixed
- Workspaces canônicos com `CLAUDE.md` e `PRUMO-CORE.md` presentes deixaram de correr risco de serem tratados como “legado” só porque ainda carregam wrappers.

## [4.14.0] - 2026-03-20

### Added
- Novo comando `prumo start` como porta de entrada canônica do runtime. Ele olha o estado do workspace e oferece o próximo caminho sensato, em vez de obrigar o usuário a adivinhar se hoje a palavra mágica é `briefing`, `repair` ou `auth`.
- Nova suíte `runtime/tests/test_start.py`, cobrindo workspace ausente, workspace legado, workspace saudável e saída JSON das ações sugeridas.

### Changed
- A documentação agora separa melhor duas coisas que estavam se agarrando pela gola: o contrato técnico (`prumo ...`) e a UX final desejada do produto (`/prumo`, `@Prumo`, `bom dia, Prumo` ou equivalente no host).
- `local_runtime_phase1_smoke.sh` passou a validar também a porta de entrada `start`, porque feature sem cerca de teste vira folclore rápido.

### Fixed
- O instalador e o updater do runtime deixaram de confiar cegamente no Python 3.9 do macOS e passaram a preferir `uv` com Python 3.11. O produto finalmente consegue ser testado como usuário, não só como mecânico.

## [4.13.2] - 2026-03-20

### Added
- Novo comando `prumo config apple-reminders` para mostrar, afunilar ou limpar listas observadas sem obrigar o usuário a usar o comando de auth como chave inglesa.

### Changed
- A configuração de `observed_lists` deixou de morar só em `prumo auth apple-reminders --list ...`. Agora ela tem endereço próprio no CLI, o que é bem melhor do que tratar configuração como efeito colateral.

## [4.13.1] - 2026-03-20

### Added
- Apple Reminders agora guarda cache local em `_state/apple-reminders-snapshot.json`, porque rodar a mesma consulta lenta a cada briefing seria uma forma criativa de chamar desperdício de “tempo real”.
- `prumo auth apple-reminders` passou a aceitar `--list` repetido para limitar as listas observadas. Vasculhar 21 listas para achar um lembrete doméstico era método, não inteligência.

### Changed
- O fetch de Apple Reminders passou a preferir `EventKit` via helper Swift e deixou AppleScript como fallback. O motor saiu da Kombi e entrou no carro.
- O `briefing` agora reaproveita cache de Apple Reminders e diz explicitamente quando está observando listas específicas.
- O `context-dump` expõe as listas observadas de Apple Reminders, porque “todas” e “uma só” são estados diferentes, por mais que a UI preguiçosa finja o contrário.

### Fixed
- `briefing --refresh-snapshot` voltou a propagar o refresh para a trilha Apple em todos os caminhos, em vez de esquecer esse detalhe justamente onde a água passava.
- O fetch diário de Apple Reminders deixou de empacar no `due date` do AppleScript quando havia uma lista observada clara. O problema não era a vida do usuário; era a ferramenta errada para a parte sensível.

## [4.13.0] - 2026-03-20

### Added
- Novo comando `prumo auth apple-reminders` para autenticar o runtime local no app `Lembretes` do macOS. O Prumo parou de olhar para lembrete da Apple e chamar isso de mistério do Google.
- Novo estado derivado `_state/apple-reminders-integration.json`, com status, listas visíveis e último refresh da integração Apple Reminders.
- O `briefing` e o `context-dump` agora expõem o estado de Apple Reminders separadamente do Google, porque misturar os dois só produz diagnóstico com cheiro de porão úmido.
- Nova suíte unitária `runtime/tests/test_apple_reminders.py` cobrindo estado local e resolução do helper.

### Changed
- O runtime passou a identificar explicitamente que reminders vistos no Apple Calendar podem vir do ecossistema Apple, não do Google. Parece detalhe de taxonomia até você perceber que estava abrindo a porta do apartamento errado.
- A integração Apple Reminders usa AppleScript como trilho principal de auth/local access no macOS CLI, porque o caminho EventKit puro sem bundle/Info.plist mostrou joelho mole para pedir permissão.

### Known limitations
- A autenticação Apple Reminders funciona, mas a coleta diária ainda está experimental: em bases maiores, o AppleScript do `Lembretes` pode ficar lento ou tropeçar em itens tortos. Em bom português: já temos a chave, ainda não temos a fechadura com bom amortecedor.

### Fixed
- A chamada da `Tasks API` estava usando a rota errada (`/users/@me/lists/{id}/tasks`) e recebia `404` com a convicção de quem acha que está certo. Agora usa a rota correta (`/lists/{id}/tasks`) e parou de culpar o Google por um tropeço nosso.
- O teste unitário de `fetch_tasks_today()` ficou mais rígido e agora acusa URL torta em vez de deixar bug passar de fininho com crachá de sucesso.

## [4.12.0] - 2026-03-20

### Added
- O runtime passou a incluir `Google Tasks API` no pacote de escopos padrão da integração Google. Não porque isso seja chique, mas porque lembrete que só existe no app do Google e some do briefing é um tipo bem específico de burrice.
- Nova coleta de tarefas do dia via `Tasks API`, anexada ao snapshot direto quando o perfil já tiver o escopo necessário.
- Novos testes unitários cobrindo a coleta de tarefas do dia e o comportamento do snapshot com e sem `tasks.readonly`.

### Changed
- O `snapshot-refresh` agora acusa explicitamente quando `Tasks API` ainda não está conectada no perfil ativo, em vez de fingir que a agenda está completa.
- A agenda do briefing passa a incluir tarefas/lembretes do Google quando a integração estiver reautenticada com o escopo novo.

### Fixed
- A ausência de `Tasks API` deixou de derrubar ou confundir a integração inteira. Agora vira aviso claro, não apagão operacional.

## [4.11.3] - 2026-03-20

### Changed
- A heurística de `sinal fraco` saiu do cabo de guerra entre `briefing.py` e `google_api.py` e passou a morar num lugar só. Menos chance de uma regra dizer “isso é ruído” enquanto a outra pede casamento.
- A linha `Google:` do briefing agora mostra idade relativa do último refresh (`17h38 atrás`), em vez de exigir que o usuário faça conta de cabeça como se estivesse em prova de regra de três.
- A seção `Emails` passou a separar melhor mensagem para gente e nota interna. O produto continua honesto, mas parou de soar como stack trace com boas maneiras.
- O cache de agenda/snapshot também ganhou idade relativa humana no texto, porque `1057 min atrás` é linguagem de torno mecânico, não de produto.

### Fixed
- O smoke de Calendar/Gmail foi alinhado ao contrato novo do briefing e deixou de falhar por maiúscula ornamental.

## [4.11.2] - 2026-03-19

### Added
- O briefing local agora mostra explicitamente o estado da integração Google, a conta ativa e o último refresh útil.
- Quando o refresh token do Google azeda, o runtime marca o perfil como `needs_reauth` em vez de deixar a falha virar neblina.

### Changed
- A seção `Emails` do briefing passou a dizer `Nenhum email novo...` quando a Gmail API vier limpa. Silêncio com cara de bug foi demitido.
- O briefing passou a indicar o caminho de reauth (`prumo auth google --workspace ...`) quando a integração Google precisar ser refeita.
- Os smokes do runtime/bridge foram alinhados ao briefing com bloco explícito `Google`.

## [4.11.1] - 2026-03-19

### Added
- `prumo auth google` agora aceita `--client-id` e `--client-secret` diretamente, sem obrigar o usuário a caçar JSON no labirinto do Google Cloud.
- Novo teste unitário `runtime/tests/test_auth_google.py` cobrindo resolução de credenciais por flags e por arquivo.

### Changed
- `.gitignore` agora ignora `_secrets/`, `client_secret*.json`, `credentials*.json` e afins. Segredo em repositório é só autobiografia do desastre.
- A proposta do dia do briefing deixou de tratar email banal de billing/upgrade como bússola moral quando já existe trabalho real na pauta.
- A triagem Gmail ganhou um pouco mais de faro: assunto com cheiro de ação sobe para `P1`; notificação burocrática evidente cai para ruído.

## [4.11.0] - 2026-03-19

### Added
- `snapshot-refresh` passou a usar Google Calendar API e Gmail API diretas quando houver conta conectada no runtime.
- Novo smoke `local_runtime_google_calendar_smoke.sh` cobrindo refresh direto via Google APIs fake locais, com agenda e email.
- Nova suíte unitária em `runtime/tests/` cobrindo parser Google, estado da integração e fallback/cache do briefing local.

### Changed
- O briefing agora prefere cache abastecido por Google APIs diretas quando ele existir, sem perder o fallback anterior quando a fonte nova tropeçar.
- A triagem de email via Gmail API entra de forma conservadora. Melhor modéstia operacional do que teatro com prioridade inventada.

## [4.10.0] - 2026-03-19
### Added
- Novo comando `prumo auth google` para conectar a conta Google via navegador, sem depender de host externo como atravessador.
- Novo arquivo derivado `_state/google-integration.json` para guardar estado e metadado da integração Google dentro do workspace.

### Changed
- `prumo context-dump` agora expõe o estado da integração Google, o perfil ativo e os perfis conectados, em vez de tratar isso como segredo de porão.
- `setup`, `migrate` e `repair` passam a materializar e reconstruir `_state/google-integration.json` quando necessário.
- O runtime, no macOS, passa a guardar token sensível no Keychain em vez de largar credencial em texto puro no workspace.

## [4.9.5] - 2026-03-19

### Added
- `prumo snapshot-refresh` agora aceita `--profile pessoal|trabalho`, para refresh explícito sem arrastar a outra conta junto.

### Changed
- O experimento de resgate automático por perfil/escopo foi descartado. Parecia resiliente no papel e só alongou o sofrimento no runtime real.
- `EXECUTION-NOTES.md` passou a registrar explicitamente que agenda e email, mesmo isolados no perfil pessoal, continuam expirando no caminho atual Gemini+MCP.
- A Fase 1 assume `pessoal` como perfil Google padrão. Multi-conta sai do caminho por enquanto.
- Nova decisão arquitetural formalizada em [ADR-001-GOOGLE-INTEGRATION.md](ADR-001-GOOGLE-INTEGRATION.md): integração Google do runtime segue para Google APIs diretas; snapshots ficam como ponte/fallback.

## [4.9.4] - 2026-03-19

### Added
- Novo `EXECUTION-NOTES.md` para registrar descobertas tecnicas que realmente mudam direcao. Nem amnesia de sessao, nem ata de condomínio.

### Changed
- O `snapshot-refresh` e o shell script dual deixaram de fazer um auth check textual redundante no Gemini antes de consultar o MCP.
- A coleta dual agora roda os perfis em paralelo, porque esperar um de cada vez era um jeito bem elaborado de chamar lentidao de prudencia.
- A janela de timeout do refresh explicito ficou um pouco mais realista para esse fluxo externo, sem transformar o briefing em retiro espiritual.
- Quando o refresh estoura no meio, o runtime agora tenta preservar resultado parcial util em vez de jogar fora o que ja chegou.

## [4.9.3] - 2026-03-19

### Added
- Novo comando `prumo snapshot-refresh` para atualizar explicitamente o cache local de agenda/email antes do briefing. O produto parou de fingir que supermercado e geladeira são a mesma coisa.

### Changed
- O `prumo briefing` agora prefere o cache local de snapshot dual por padrão e só depende de refresh ao vivo quando isso for explicitamente pedido ou necessário.

## [4.9.2] - 2026-03-19

### Changed
- O `prumo briefing` ganhou cache local de snapshot dual em `_state/google-dual-snapshot.json`. Se a coleta ao vivo funcionar uma vez, o runtime passa a ter memória curta decente em vez de amnésia performática.
- Quando o snapshot ao vivo falha, expira ou é desligado por ambiente, o briefing agora reaproveita cache válido e avisa isso explicitamente na agenda e na triagem de emails.
- O smoke da Fase 1 passou a verificar também o reaproveitamento do cache, porque integração externa temperamental sem teste vira superstição com shell.

## [4.9.1] - 2026-03-19

### Changed
- O `prumo briefing` do runtime local deixou de ser só um leitor tímido de `PAUTA.md`. Agora ele tenta gerar preview de `Inbox4Mobile`, reaproveita `_preview-index.json`, tenta o snapshot dual com timeout curto e organiza o panorama em blocos mais próximos do briefing real.
- O fallback do snapshot dual ficou civilizado: se o script demorar, o briefing o abandona sem transformar a manhã do usuário em retiro espiritual.
- O módulo `runtime-paths.md` agora deixa explícito que `scripts/prumo_google_dual_snapshot.sh` pode existir como artefato gerado no workspace enquanto o repo guarda o template/fallback em `references/`.

### Added
- O smoke `local_runtime_phase1_smoke.sh` agora cobre agenda via snapshot fake, preview de inbox e saída com opções `a)` a `d)` no briefing local.

## [4.9.0] - 2026-03-19

### Added
- Novo comando `prumo migrate` para adotar workspace legado no trilho novo com backup antes de tocar em wrapper e core.
- Novo smoke `cowork-plugin/scripts/tests/local_runtime_migrate_smoke.sh` cobrindo backup, import do `CLAUDE.md` legado e atualização segura do `PRUMO-CORE.md`.

### Changed
- A trilha mínima de migração da Fase 1 deixou de ser implícita. Agora o produto tem um comando claro para isso, em vez de empurrar toda a responsabilidade para um `setup` excessivamente educado.
- Migração de workspace legado passa a preservar o `CLAUDE.md` antigo em `Agente/LEGADO-CLAUDE.md`, o que é muito melhor do que chamar perda de contexto de “compatibilidade”.

## [4.8.1] - 2026-03-19

### Added
- Novo `scripts/prumo_cowork_bridge.py` como bridge experimental entre Cowork e o runtime local.
- Novo smoke `cowork-plugin/scripts/tests/cowork_runtime_bridge_smoke.sh` cobrindo o caminho feliz do bridge e o fallback silencioso para workspace legado.
- Novo módulo canônico `cowork-runtime-bridge.md` para tirar essa lógica do campo da telepatia.

### Changed
- O `/briefing` no Cowork agora deve tentar o runtime local primeiro quando o workspace já estiver no trilho novo (`AGENT.md` + `_state/workspace-schema.json`) e houver shell.
- Se o bridge funcionar, o Cowork devolve a saída do runtime e encerra. Se não, cai para o fluxo legado sem chilique.
- `.gitignore` deixou de esconder scripts oficiais novos como se release fosse contrabando.

## [4.8.0] - 2026-03-19

### Added
- Runtime local experimental em `runtime/prumo_runtime/`, com CLI inicial e package Python.
- Primeiros comandos do novo trilho:
  - `prumo setup`
  - `prumo briefing`
  - `prumo context-dump`
  - `prumo repair`
- Novo smoke `cowork-plugin/scripts/tests/local_runtime_phase1_smoke.sh` para validar setup, schema, wrappers regeneráveis, context-dump e briefing mínimo.
- Scripts de bootstrap do runtime:
  - `scripts/prumo_runtime_install.sh`
  - `scripts/prumo_runtime_update.sh`
- Novo plano cirúrgico da Fase 1 em `LOCAL-RUNTIME-PHASE1-PLAN.md`.

### Changed
- O plano de transição foi consolidado após validação cruzada de Cowork e Gemini:
  - `AGENT.md` agora é o índice canônico do workspace;
  - `CLAUDE.md` e `AGENTS.md` viram wrappers regeneráveis;
  - `Agente/` vira o diretório modular de contexto do usuário;
  - setup didático, no-lock-in explícito e contrato de documentação local entram como parte formal do produto.
- `PRUMO-CORE.md` subiu para `4.8.0` para parar de nascer defasado quando o runtime novo o materializa no workspace.

### Fixed
- O primeiro smoke do runtime pegou um conflito chato e real: o `PRUMO-CORE.md` gerado estava nascendo com versão anterior ao runtime. Isso já saiu corrigido antes do commit, em vez de virar presente envenenado para o primeiro usuário.

## [4.7.3] - 2026-03-19

### Fixed
- O briefing voltou a tratar update como preflight de verdade, não como leitura opcional de módulo esquecida no canto.
- Quando houver versão nova detectável, o briefing agora deve avisar antes do panorama e oferecer alternativas curtas (`atualizar agora`, `seguir mesmo assim`, `ver diagnóstico`).
- Regressão pública rastreada em [#38](https://github.com/tharso/prumo/issues/38).

## [4.7.2] - 2026-03-19

### Fixed
- O briefing agora distingue `motor do workspace defasado` de `release inconsistente`. No caso real do `DailyLife`, `PRUMO-CORE.md` velho ao lado de `Prumo/VERSION` novo passa a ser tratado como drift operacional explícito.
- O preflight do briefing deve acusar esse drift antes do panorama, em vez de fingir normalidade e depois tropeçar em regra antiga.
- Regressão pública rastreada em [#39](https://github.com/tharso/prumo/issues/39).

## [4.7.1] - 2026-03-19

### Added
- Novo módulo canônico [interaction-format.md](cowork-plugin/skills/prumo/references/modules/interaction-format.md) definindo o contrato de interface do Prumo no chat: numeração contínua durante o mesmo fluxo e alternativas curtas quando houver mais de um caminho razoável.
- Novo smoke [interaction_contract_smoke.sh](cowork-plugin/scripts/tests/interaction_contract_smoke.sh) para evitar que essa diretriz volte a virar folclore enterrado em um módulo só.
- Issue pública da regressão: [#37](https://github.com/tharso/prumo/issues/37).

### Changed
- `PRUMO-CORE.md` agora trata continuidade de numeração e oferta de alternativas como regras estáveis do sistema, não como hábito local do briefing.
- `briefing`, `handover`, `higiene`, `doctor` e `start` foram reforçados para responder com continuidade de fluxo e reduzir atrito de resposta do usuário.

## [4.7.0] - 2026-03-18

### Added
- Novo `scripts/prumo_cowork_doctor.sh` para diagnosticar o store real do Cowork, checkout do marketplace, versão instalada, drift de catálogo e o caso clássico do botão `Atualizar` morrer enquanto o checkout local continua preso no passado.
- Novo `scripts/prumo_cowork_update.sh` para atualizar os checkouts do marketplace do Prumo usados pelo Cowork e renovar o timestamp de sync sem sair remendando o cache do plugin na marra.
- Novo comando `/doctor` e skill dedicada para expor esse diagnóstico no próprio produto.
- Novo módulo canônico [cowork-runtime-maintenance.md](cowork-plugin/skills/prumo/references/modules/cowork-runtime-maintenance.md) consolidando a política de instalação e update no Cowork.
- Novo smoke [cowork_runtime_smoke.sh](cowork-plugin/scripts/tests/cowork_runtime_smoke.sh) para validar o caso de catálogo congelado em store fake.

### Changed
- O caminho recomendado para instalar o Prumo no Cowork agora é o repositório Git `https://github.com/tharso/prumo.git`, não a URL `raw` do marketplace.
- `prumo_plugin_install.sh` deixou de fingir que resolve sozinho o store local do Cowork e passou a apontar explicitamente para os scripts de `doctor` e `update` quando a UI congelar.
- README, playbook e comando `doctor` agora tratam o botão `Atualizar` como sinal fraco. A verdade mora no store local, não no teatro do painel.

### Fixed
- O produto ganhou um trilho canônico para diagnosticar e corrigir catálogo congelado no Cowork. Usuário não deveria precisar virar arqueólogo de cache para instalar release nova.

## [4.6.3] - 2026-03-18

### Changed
- `Mudanças seguras` em `/higiene` agora é um bloco realmente disciplinado: só entra ali o que o patch atual consegue aplicar sem escolha semântica.
- O relatório passou a avisar explicitamente quando o `PRUMO-CORE.md` do workspace está defasado em relação ao runtime.
- JSON e Markdown de higiene agora mostram com clareza quando um item é autoaplicável e quando é só diagnóstico de governança.

## [4.6.2] - 2026-03-18

### Changed
- O relatório e a skill de `/higiene` agora separam explicitamente a proposta em 3 blocos fixos:
  - `Mudanças seguras`
  - `Itens que pedem confirmação factual`
  - `Decisões de governança/arquitetura`
- O produto deixa de depender de prompt manual do usuário para distinguir limpeza estrutural, verdade factual pendente e decisão de arquitetura do arquivo.

## [4.6.0] - 2026-03-18

### Added
- Novo módulo canônico [runtime-file-governance.md](cowork-plugin/skills/prumo/references/modules/runtime-file-governance.md) definindo o contrato de permanência entre `CLAUDE.md`, `PAUTA.md`, `REGISTRO.md` e histórico.
- A higiene assistida agora classifica drift de conteúdo em `CLAUDE.md`, incluindo:
  - lembretes vencidos;
  - histórico/changelog no arquivo vivo;
  - status transitórios envelhecidos;
  - destino sugerido por achado.
- Issue pública da feature: [#35](https://github.com/tharso/prumo/issues/35).

### Changed
- `/higiene` deixou de ser só “detector de duplicação” e passou a agir como primeira camada de governança do arquivo vivo do usuário.
- `claude-md-template.md` agora explicita que lembrete datado não mora em `CLAUDE.md`.
- Smoke de higiene reforçado para validar destinos sugeridos e garantir que itens com confirmação factual não sejam auto-removidos.

### Fixed
- Versionamento do plugin/manifests alinhado para `4.6.0`. Já bastava de painel contando uma história e arquivo contando outra.

## [4.6.1] - 2026-03-18

### Fixed
- A heurística de `historical_record` em `prumo_claude_hygiene.py` ficou menos afoita: sem heading contextual, agora ela exige pelo menos duas linhas com cara de changelog antes de classificar um bloco como histórico deslocado.
- O smoke de higiene passou a cobrir explicitamente `transient_status` e um caso negativo para reduzir risco de falso positivo. Governança de arquivo não pode sair vendo fantasma em aniversário antigo.

## [4.5.1] - 2026-03-18

### Added
- Novo instalador/atualizador canônico em [scripts/prumo_plugin_install.sh](scripts/prumo_plugin_install.sh) para adicionar o marketplace e instalar/atualizar o plugin pelo CLI do Claude/Cowork.

### Changed
- README agora trata o fluxo por CLI como caminho preferencial para instalação/update do Prumo e documenta a UI de marketplace como caminho secundário, porque fingir que ela é sempre confiável seria publicidade enganosa com cara de tutorial.
- Playbook e protocolo de release reforçam que a atualização do plugin precisa ser validada pelo backend, não só por um toast simpático da UI.

## [4.5.2] - 2026-03-18

### Fixed
- Documentação e comandos agora refletem o comportamento real do Cowork: os slash commands do Prumo aparecem sem prefixo de plugin (`/setup`, `/briefing`, `/handover`, `/sanitize`, `/higiene`, `/start`).
- O produto deixou de sugerir `/prumo:*` como caminho canônico no Cowork, porque promessa falsa com cara de alias é só bug usando gravata.

## [4.5.3] - 2026-03-18

### Fixed
- `plugin.json` e `.claude-plugin/plugin.json` voltaram a declarar explicitamente as skills do Prumo. Sem isso, o Cowork recebia metadado de plugin mas não tinha o que carregar, que é uma forma bem elaborada de instalar nada.

## [4.5.0] - 2026-03-16

### Added
- Novo comando `/prumo:higiene` para revisão assistida do `CLAUDE.md`, separado de `sanitize`.
- Novo script `cowork-plugin/scripts/prumo_claude_hygiene.py` que:
  - diagnostica duplicações, redundâncias e conflitos potenciais;
  - gera relatório JSON/Markdown;
  - gera patch proposto;
  - só aplica com `--apply`, criando backup e registrando em `REGISTRO.md`.
- Novo módulo canônico [claude-hygiene.md](cowork-plugin/skills/prumo/references/modules/claude-hygiene.md) e nova skill dedicada [higiene/SKILL.md](cowork-plugin/skills/higiene/SKILL.md).
- Smoke dedicado `cowork-plugin/scripts/tests/claude_hygiene_smoke.sh`.
- Issue pública da feature: [#33](https://github.com/tharso/prumo/issues/33).

### Changed
- `PRUMO-CORE.md`, README, setup e regras de proteção agora deixam explícito que `CLAUDE.md` é configuração viva e não participa de autosanitização.
- `sanitize` passou a apontar explicitamente para `/prumo:higiene` quando a demanda for limpeza do `CLAUDE.md`.
- Versionamento sincronizado para `4.5.0` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`

## [4.4.1] - 2026-03-16

### Fixed
- `prumo-core.md` voltou a ficar coerente consigo mesmo: header, rodapé e bloco de versão agora apontam para a mesma release.
- Smokes deixaram de depender de `rg --pcre2`, que em alguns runtimes existe sem suporte PCRE2 e falhava por vaidade técnica, não por bug real da feature.

## [4.4.0] - 2026-03-16

### Added
- Novo script `cowork-plugin/scripts/prumo_archive_cold_files.py` para archive conservador de arquivos frios em `Inbox4Mobile/`, com suporte a dry-run, thresholds configuráveis e refresh do preview após movimentação.
- Novo helper `cowork-plugin/scripts/prumo_archive_index.py` para manter o índice global de archive em:
  - `_state/archive/ARCHIVE-INDEX.json`
  - `_state/archive/ARCHIVE-INDEX.md`
- Template explícito para `Inbox4Mobile/_processed.json` e documentação do contrato mínimo usado pela autolimpeza.
- Nova issue pública para a feature: [#32](https://github.com/tharso/prumo/issues/32).

### Changed
- `prumo_sanitize_state.py` agora registra compactação de handovers no índice global de archive, em vez de só mover texto para `HANDOVER-ARCHIVE.md`.
- `prumo_auto_sanitize.py` ganhou terceiro eixo de manutenção: detecção e archive de arquivos processados e frios do inbox, com telemetria de candidatos e bytes acumulados.
- Core, módulo de sanitização, módulo de inbox e runtime paths atualizados para explicitar guardrails de archive e a nova política conservadora.
- Versionamento sincronizado para `4.4.0` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`

### Fixed
- Sanitização deixa de ser um mecanismo parcial sem índice global; agora todo movimento suportado precisa deixar rastro consultável.

## [4.3.1] - 2026-03-16

### Fixed
- `cowork-plugin/skills/briefing/SKILL.md` foi limpo de um bloco residual quebrado que ainda deixava texto renderizado como código.
- Novo módulo `cowork-plugin/skills/prumo/references/modules/runtime-paths.md` centraliza `SCRIPT_PATHS` e a lista de scripts oficiais do runtime.
- Módulos que dependem de shell agora apontam para `runtime-paths.md`, em vez de deixar a resolução de paths implícita ou espalhada.
- Regra de feedback do produto voltou a aparecer explicitamente no core, com ponteiro para `feedback-loop.md`.
- Smoke test reforçado para validar `runtime-paths`, regra de feedback e ausência de resíduo quebrado no briefing skill.

## [4.3.0] - 2026-03-16

### Changed
- `PRUMO-CORE.md` foi refatorado para um core enxuto com regras estáveis, mapa de módulos e guardrails explícitos em `ASSERT:`.
- Procedimentos detalhados passaram para módulos canônicos em `cowork-plugin/skills/prumo/references/modules/`.
- `cowork-plugin/skills/briefing/SKILL.md` deixou de duplicar o briefing inteiro e passou a carregar o módulo canônico.
- `cowork-plugin/skills/briefing/references/briefing-fast-path.md` e `load-policy.md` viraram ponteiros para os módulos canônicos, em vez de manter fonte paralela.
- Smoke test atualizado para validar modularização, presença de `ASSERT:` e ausência de changelog inline no core.

## [4.2.5] - 2026-03-16

### Changed
- Snapshots multi-conta deixam de ser gravados como `email-snapshot.json` bruto no Drive e passam a ser gravados como Google Docs com JSON texto em `Prumo/snapshots/email-snapshot`.
- Ajuste motivado por limitação validada em runtime: o MCP de Google Drive do Cowork consegue ler Google Docs, mas não JSON bruto com confiabilidade suficiente para o briefing.
- Briefing, setup e core atualizados para procurar o Google Doc, ler o texto e parsear o JSON antes de cair para fallbacks.
- Templates dos Apps Scripts atualizados para criar/atualizar Google Docs em vez de arquivos texto puros.
- Versionamento sincronizado para `4.2.5` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar referência a Google Docs no contrato de snapshots.

## [4.2.4] - 2026-03-16

### Added
- Briefing passa a priorizar snapshots privados `Prumo/snapshots/email-snapshot` em Google Docs como fonte multi-conta para agenda e emails.
- Guia operacional movido para [bridges/google-apps-script/apps-script-setup.md](/Users/tharsovieira/Documents/DailyLife/Prumo/bridges/google-apps-script/apps-script-setup.md), em vez de seguir apodrecendo em `docs/` ignorado.

### Changed
- Setup do Prumo passa a recomendar Google Apps Script + Google Drive como caminho preferencial para email/calendar multi-conta, deixando Gemini dual como fallback avançado.
- Core e skill de briefing agora exigem:
  - alerta explícito quando `generated_at` estiver acima de 30 minutos;
  - tolerância a falha parcial com `emails_error` e `calendar_error`;
  - timeout de 45 segundos na leitura dos snapshots antes de cair para fallback.
- Versionamento sincronizado para `4.2.4` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar a presença do contrato de snapshots no Drive.

## [4.2.3] - 2026-03-16

### Fixed
- Persistência do briefing movida para o início da sessão, antes da primeira resposta, para evitar falso “X dias sem briefing” quando o usuário acabou de rodar a rotina no dia anterior.
- A janela temporal da sessão agora usa o valor anterior de `last_briefing_at`, capturado em memória antes da nova gravação.

### Added
- Helper `cowork-plugin/scripts/prumo_briefing_state.py` para persistir início, conclusão e interrupção do briefing quando houver shell.

### Changed
- Versionamento sincronizado para `4.2.3` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar gravação no início da sessão e presença do helper de estado.

## [4.2.2] - 2026-03-16

### Fixed
- O aviso de atualização deixa de buscar changelog remoto via WebFetch só para enriquecer a mensagem.
- Quando não houver changelog acessível por fonte local segura, o Prumo anuncia a nova versão sem detalhes em vez de depender de leitura web interpretada.

### Changed
- Versionamento sincronizado para `4.2.2` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar fallback sem changelog remoto no fluxo de update.

## [4.2.1] - 2026-03-16

### Fixed
- Auto-update do core reescrito para separar detecção de versão de aplicação da atualização.
- WebFetch/leitura remota resumida passam a ser tratadas como fonte inválida para sobrescrever `PRUMO-CORE.md`.
- Quando o runtime só consegue comparar `VERSION`, o Prumo informa a limitação e não bloqueia mais o briefing com uma atualização impossível de aplicar.

### Changed
- Aplicação automática do core fica restrita a fonte local bruta ou updater via shell.
- Versionamento sincronizado para `4.2.1` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar a proibição de WebFetch como fonte de update e a distinção entre detectar e aplicar atualização.

## [4.2.0] - 2026-03-16

### Fixed
- Persistência de briefing corrigida: fechamento não depende mais do `prumo_google_dual_snapshot.sh` para gravar `_state/briefing-state.json`.
- Contrato de persistência alinhado entre core e skill de briefing, com validação distinta para briefing concluído e briefing interrompido.
- `cowork-plugin/scripts/safe_core_update.sh` atualizado para buscar o core no path remoto atual e abortar quando o arquivo remoto vier truncado ou incompleto.

### Changed
- Versionamento sincronizado para `4.2.0` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- Smoke test de briefing reforçado para validar consistência da superfície pública da release e o novo contrato de persistência.

## [4.1.1] - 2026-03-10

### Changed
- Removida a chave `skills` dos manifests `plugin.json` e `.claude-plugin/plugin.json` para validar descoberta de comandos/skills via fluxo atual do Cowork, sem alterar a estrutura física de diretórios.
- Versionamento sincronizado para `4.1.1` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`

## [4.1.0] - 2026-03-03

### Added
- Diretório `commands/` no plugin com slash commands explícitos para UI do Cowork:
  - `commands/setup.md`
  - `commands/prumo.md` (alias legado)
  - `commands/briefing.md`
  - `commands/handover.md`
  - `commands/sanitize.md`
  - `commands/start.md`
- Comando legado `/prumo:prumo` preservado via alias dedicado, sem quebrar fluxo de usuários existentes.

### Changed
- Versionamento sincronizado para `4.1.0` em:
  - `VERSION`
  - `cowork-plugin/VERSION`
  - `plugin.json`
  - `.claude-plugin/plugin.json`
  - `marketplace.json`
  - `.claude-plugin/marketplace.json`
- README atualizado para refletir `/prumo:setup` como comando canônico e `/prumo:prumo` como alias legado.

## [4.0.5] - 2026-02-27

### Fixed
- Corrigidos comandos de manutenção no briefing/sanitize para suportar layout atual do workspace:
  - `scripts/*` (workspace local)
  - `Prumo/cowork-plugin/scripts/*` (layout atual do repo Prumo no workspace)
  - `Prumo/scripts/*` (fallback legado)
- Corrigido caminho remoto/local usado na checagem de update do core no briefing:
  - remoto: `.../cowork-plugin/skills/prumo/references/prumo-core.md`
  - fallback local: `Prumo/cowork-plugin/skills/prumo/references/prumo-core.md` (com fallback legado mantido).
- Referências de execução (`briefing-fast-path`, `sanitize`, `prumo-core`) alinhadas para evitar erro `python3: can't open file` em instalações via marketplace.

## [4.0.4] - 2026-02-27

### Fixed
- Hardening para discovery de slash command no Cowork Desktop:
  - removido `cowork-plugin/plugin.json` para eliminar manifesto duplicado no pacote distribuído.
  - mantido um único contrato de plugin de distribuição (`plugin.json` na raiz e cópia em `.claude-plugin/plugin.json`).
- Versão sincronizada para forçar refresh limpo de cache no update via marketplace.

## [4.0.3] - 2026-02-27

### Fixed
- Conflito de manifest no loader de plugins do Cowork resolvido:
  - `marketplace.json` agora usa `strict: true` no entry do plugin.
  - definição de skills migrou para `plugin.json` (raiz e `.claude-plugin/plugin.json`), evitando dupla origem de componentes.
- `cowork-plugin/plugin.json` atualizado com skills explícitas para manter paridade com instalação por pacote local.

## [4.0.2] - 2026-02-27

### Fixed
- Fluxo de instalação via marketplace por URL (`raw`) ajustado para não depender de `source` relativo no cache local.
- `source` do plugin no marketplace agora usa fetch Git explícito (`https://github.com/tharso/prumo.git` + `ref: main`) com `strict: false` e skills declaradas.
- `marketplace.name` alterado para `prumo-marketplace` para evitar recursão de cache no instalador quando slug do marketplace e slug do plugin são idênticos.

### Added
- Manifestos em `.claude-plugin/` (`marketplace.json` e `plugin.json`) para compatibilidade com adição de marketplace por URL de repositório `.git`.

## [4.0.1] - 2026-02-27

### Changed
- Repositório público sanitizado para distribuição: remoção de artefatos internos de desenvolvimento e operação.
- Fonte do marketplace consolidada para `./cowork-plugin` (pacote enxuto e orientado a runtime).
- Metadados públicos dos manifests ajustados para reduzir exposição de dados pessoais.

### Removed
- Estruturas internas de engenharia no repositório público: `.github/`, `.claude-plugin/`, `docs/`, `scripts/`, `skills/` e `prumo-landing-v2.html`.

## [4.0.0] - 2026-02-26

### Changed
- Reorganização estrutural das skills para o padrão de plugin do Cowork: `skills/<nome>/SKILL.md`.
- Skill de setup (`skills/prumo/SKILL.md`) refatorada com progressive discovery (conteúdo de suporte movido para `skills/prumo/references/`).
- Referências modulares de briefing e sanitização movidas para dentro das respectivas skills (`skills/briefing/references/` e `skills/sanitize/references/`).

### Added
- Estrutura de plugin no repositório em `.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json`.
- Nova skill de onboarding dump-first em `skills/start/SKILL.md`.
- Referências dedicadas do setup: `feedback-loop.md`, `file-protection-rules.md` e `changelog-setup.md`.

### Removed
- Arquivos legados/duplicados na raiz: `SKILL.md`, `skills-briefing-SKILL.md`, `skills-handover-SKILL.md` e `skills-sanitize-SKILL.md`.

### Fixed
- Correções de paths em `skills/briefing/SKILL.md`, `skills/sanitize/SKILL.md` e `skills/start/SKILL.md` após a migração de estrutura.

## [3.8.3] - 2026-02-23

### Fixed
- `scripts/generate_inbox_preview.py` agora degrada preview de YouTube em `file://` para fallback seguro (thumbnail + link), evitando iframe quebrado com erro 153.
- Corrigido bug de interpolação no HTML/JS gerado (`NameError` em `safeWatch`/`safeThumb`) que podia abortar a geração do `inbox-preview.html`.

### Added
- Regressão no smoke test para garantir presença do fallback de YouTube local (`location.protocol === 'file:'` + `yt-fallback-caption`) no HTML gerado.

## [3.8.2] - 2026-02-23

### Fixed
- `scripts/generate_inbox_preview.py` corrigido para resolver `--index-output` relativo como path independente de `--output`.
- Evita path duplicado em chamadas relativas (caso clássico: `Inbox4Mobile/Inbox4Mobile/_preview-index.json`).
- Comandos documentados do briefing ajustados para usar `--index-output Inbox4Mobile/_preview-index.json` explicitamente.

### Added
- Regressão automatizada no smoke test para garantir que `--index-output` relativo não seja concatenado ao diretório de `--output`.

## [3.8.1] - 2026-02-23

### Fixed
- Hardening da adoção de preview no briefing para reduzir falha de compliance do agente:
  - preview de inbox passa a ser regenerado no início do briefing (quando shell disponível),
  - primeira interação do briefing não pode abrir arquivo bruto de `Inbox4Mobile/*`.
- Quando a regeneração falha mas já existe preview anterior, o fluxo agora exige linkar o preview mesmo assim, com aviso de possível defasagem.

### Changed
- Core e skills de briefing atualizados com guardrail explícito de ordem (panorama/proposta antes de abertura individual).
- Smoke test reforçado para validar regeneração de preview e bloqueio de abertura bruta na primeira interação.

## [3.8.0] - 2026-02-23

### Added
- Briefing progressivo em dois blocos no core/skills:
  - Bloco 1 automático (agenda + preview inbox + contagem silenciosa de agendados),
  - Bloco 2 com interação única (`a/b/c/d`) e contexto completo sob demanda (`--detalhe`).
- Escape hatch no briefing com estado persistido em `_state/briefing-state.json`:
  - `interrupted_at`
  - `resume_point`
- Supressão temporal para agendados com formato `| cobrar: DD/MM` (ou `DD/MM/AAAA`).

### Changed
- Regra 14 do core reestruturada para briefing progressivo (substitui modelo de dump integral).
- Revisão semanal explicitamente preservada como visão completa (sem supressão por cobrança).
- Template de `PAUTA.md` e template de `_state/briefing-state.json` atualizados com o novo contrato.
- Smoke test de briefing reforçado para validar blocos, escape e semântica de cobrança.

## [3.7.6] - 2026-02-22

### Fixed
- Alinhamento de versão entre `VERSION` e `references/prumo-core.md` (`prumo_version`), eliminando divergência no aviso de update do briefing.
- Changelog interno do core sincronizado para incluir `v3.7.4` e `v3.7.5`, evitando mensagem de "versão remota maior sem changelog correspondente".

### Changed
- Fluxo de update no core/skills agora trata fonte remota incompleta (arquivo truncado sem seção de changelog/rodapé) como inválida e cai para fallback local.
- CI ganhou guardrail de consistência entre `VERSION`, `prumo_version` e seção correspondente no `Changelog do Core`.

## [3.7.5] - 2026-02-22

### Changed
- Adoção de preview no briefing endurecida como regra bloqueante no core e nas skills:
  - se `Inbox4Mobile/_preview-index.json` existir, o agente deve linkar `Inbox4Mobile/inbox-preview.html` antes de abrir arquivos individuais;
  - abertura de arquivo bruto antes do preview só é válida em falha objetiva de geração/leitura.
- Fallback de triagem agora exige explicitar no briefing quando houve falha de preview.

### Added
- Smoke test de briefing reforçado para validar regra de adoção do preview (presença explícita de `_preview-index.json` e obrigação de linkar `inbox-preview.html`).

## [3.7.4] - 2026-02-22

### Fixed
- `scripts/tests/briefing_smoke.sh` agora faz fallback para `grep` quando `rg` não está disponível no runner, evitando falso negativo no CI.

## [3.7.3] - 2026-02-22

### Added
- Workflow de release automatizada em `.github/workflows/release.yml`:
  - valida `VERSION` em semver,
  - valida entrada correspondente no `CHANGELOG.md`,
  - cria tag `vX.Y.Z` quando ausente,
  - cria/atualiza GitHub Release com notas extraídas do changelog.
- Smoke test de briefing em `scripts/tests/briefing_smoke.sh` cobrindo:
  - taxonomia `Responder`/`Ver`/`Sem ação`,
  - prioridade `P1/P2/P3`,
  - janela temporal (`last_briefing_at` + fallback 24h),
  - paridade de instruções para runtime com shell e sem shell.
- Script `scripts/github/sync_project_schema.sh` para sincronizar schema/valores do Project existente.

### Changed
- CI (`.github/workflows/ci.yml`) passa a executar smoke tests de briefing.
- Bootstrap de project (`scripts/github/bootstrap_project.sh`) agora aplica schema automaticamente e deixa checklist explícito de views no README do board.
- `scripts/github/sync_project_schema.sh` ajustado para compatibilidade com Bash do macOS (sem dependência de Bash 4+).
- Documentação (`README.md`, `docs/WORKFLOW.md`) atualizada para refletir release automática, smoke tests e sync de schema.

## [3.7.2] - 2026-02-22

### Added
- Histórico local de autosanitização por workspace em `_state/auto-sanitize-history.json`.
- Estado de autosanitização expandido com modo adaptativo, thresholds efetivos e overrides.

### Changed
- `scripts/prumo_auto_sanitize.py` agora calibra thresholds por usuário/workspace (quando há amostra suficiente), com fallback seguro para defaults.
- Documentação (`docs/AUTOSANITIZACAO.md`, `README.md`, módulos de referência e core) atualizada para explicitar calibração por usuário, não por média global.

## [3.7.1] - 2026-02-22

### Added
- Script `scripts/prumo_auto_sanitize.py` para autosanitização por gatilhos com cooldown.
- Estado persistido de manutenção em `_state/auto-sanitize-state.json` (métricas, decisão e ações).

### Changed
- Core (`references/prumo-core.md`) evoluiu para `3.7.1` com regra formal de autosanitização.
- Skills de briefing agora podem executar autosanitização preventiva (best-effort, sem bloquear briefing).
- Documentação de sanitização e política de leitura incremental atualizadas para incluir fluxo automático.

## [3.7.0] - 2026-02-22

### Added
- Script `scripts/prumo_sanitize_state.py` para compactar `HANDOVER` sem perda de histórico:
  - move `CLOSED` antigos para `_state/archive/HANDOVER-ARCHIVE.md`,
  - gera backup em `_state/archive/backups/`,
  - gera `_state/HANDOVER.summary.md` para leitura leve.
- Módulos de leitura incremental:
  - `references/modules/load-policy.md`
  - `references/modules/briefing-fast-path.md`
  - `references/modules/sanitization.md`
- Skill operacional `/prumo:sanitize` (`skills/sanitize/SKILL.md` e `skills-sanitize-SKILL.md`).

### Changed
- Briefing oficializado em dois estágios para inbox multimídia:
  - Estágio A (triagem leve): preview + índice (`inbox-preview.html` + `_preview-index.json`);
  - Estágio B (aprofundamento seletivo): abrir bruto só para `P1`, ambíguos ou itens de risco.
- `scripts/generate_inbox_preview.py` atualizado:
  - corrige caminhos relativos quando o HTML é salvo dentro de `Inbox4Mobile/`,
  - exclui os arquivos gerados da própria listagem,
  - ordena do mais recente para o mais antigo,
  - remove inline base64 de imagem para reduzir peso do HTML.
- Core e skills de briefing atualizados para priorizar leitura leve e reduzir overhead de contexto.

## [3.6.7] - 2026-02-22

### Changed
- Hardening da abertura de briefing para evitar data errada por UTC:
  - dia/data só podem ser anunciados com fonte de tempo verificável no fuso do usuário;
  - sem fonte confiável, o briefing não deve cravar dia/data textual.
- Skills de briefing atualizadas para exigir formato absoluto de data no cabeçalho quando houver fonte confiável.

## [3.6.6] - 2026-02-22

### Changed
- Briefing passa a exigir resolução de data/dia da semana no fuso do usuário (`CLAUDE.md`, default `America/Sao_Paulo`), evitando virada indevida por UTC.
- Reforço nas skills de briefing para não anunciar "hoje" com base em UTC quando o fuso local estiver em dia diferente.

## [3.6.5] - 2026-02-22

### Changed
- Correção da estratégia de checagem de atualização no briefing:
  - URLs remotas atualizadas para o caminho atual do core (`references/prumo-core.md`).
  - falha de acesso remoto (`404`, auth, rede) não pode mais ser interpretada como "sem update".
  - fallback documentado para fonte local de manutenção (`Prumo/VERSION` + `Prumo/references/prumo-core.md`) quando disponível.
- Ajuste no core de referência para refletir o novo fluxo de verificação de versão.

## [3.6.4] - 2026-02-22

### Added
- Script `scripts/generate_inbox_preview.py` para gerar `inbox-preview.html` local a partir de `Inbox4Mobile/`.
- Preview por tipo no HTML:
  - imagens (inline em base64, com fallback por caminho relativo),
  - PDFs em `iframe`,
  - textos/links inline,
  - embed de YouTube quando URL detectada.
- Botões de clipboard por item para comandos de triagem (`processar`, `mover para IDEIAS`, `descartar`).

### Changed
- Skills de briefing (`skills/briefing/SKILL.md` e `skills-briefing-SKILL.md`) agora instruem oferta opcional de preview visual para inbox multimídia.
- Core de referência (`references/prumo-core.md`) atualizado para documentar o preview visual opcional com fallback inline sem shell.

## [3.6.3] - 2026-02-22

### Changed
- Regra de processamento do inbox reforçada com commit explícito (confirmar, executar em lote e verificar).
- Skills de briefing (`skills/briefing/SKILL.md` e `skills-briefing-SKILL.md`) agora exigem:
  - confirmação de commit antes da execução;
  - deleção real do original no inbox;
  - tratamento explícito de falha por permissão (incluindo `allow_cowork_file_delete` quando aplicável);
  - relatório final de sucesso/falha por item.
- Fallback oficial para runtimes sem deleção física: marcação em `Inbox4Mobile/_processed.json` e filtro no briefing para não reapresentar itens já processados.

## [3.6.2] - 2026-02-21

### Added
- Guardrails explícitos de atualização segura para impedir sobrescrita de arquivos personalizados.
- Script `scripts/safe_core_update.sh` para atualizar apenas `PRUMO-CORE.md` com backup automático.
- Regra de validação no CI para presença do guardrail de update.

### Changed
- Instruções de update em `skills/briefing/SKILL.md`, `skills-briefing-SKILL.md` e `references/prumo-core.md` reforçam allowlist de escrita.
- Setup/reconfiguração em `SKILL.md` passa a exigir confirmação explícita para sobrescritas de arquivos sensíveis.
- Conteúdo público sanitizado para remover referências pessoais diretas em canais e exemplos.

## [3.6.1] - 2026-02-21

### Added
- Estrutura de governança de produto no GitHub (`issues`, `PR template`, `CI`, scripts de bootstrap).
- Documentação operacional para fluxo de trabalho com Codex/Cowork (`docs/WORKFLOW.md`).
- Script para bootstrap de labels (`scripts/github/bootstrap_labels.sh`).
- Script para criação de project de produto (`scripts/github/bootstrap_project.sh`).

### Changed
- Reintroduzido `VERSION` como fonte de verdade de versão pública do produto.

## [3.6.0] - 2026-02-19

### Added
- Curadoria de emails orientada à ação (`Responder`, `Ver`, `Sem ação`) com prioridade (`P1/P2/P3`).
- Janela temporal de briefing via `_state/briefing-state.json`.
- Paridade de briefing entre runtime com shell e sem shell.
