# Prumo

> **Esta é a linha `v5` do Prumo, parada na 5.97.0.** O Prumo novo é outro produto e mora na `main` deste mesmo endereço: https://github.com/tharso/prumo#readme

**Despeja o caos, ele organiza.**

Prumo é um sistema de organização de vida pessoal que funciona com IA. Você despeja tudo que está na sua cabeça — pendências, projetos, ideias, compromissos — e ele separa, organiza, lembra e cobra. Sem dashboard pra manter, sem card pra arrastar, sem mais um app que vira pendência.

Seus dados ficam em arquivos Markdown no seu computador. Sem cloud, sem conta, sem lock-in.

## O problema

Você tem 47 coisas na cabeça. O email que precisa responder, a reunião que precisa preparar, o exame que depende do pedido médico que você ainda não pediu. Aí você baixa um app de produtividade — e duas semanas depois ele virou mais uma pendência na lista.

Prumo funciona diferente:

1. **Captura** — despeje tudo. Texto, áudio, foto, email. Do computador ou do celular.
2. **Processamento** — Prumo separa, categoriza e extrai próximas ações.
3. **Briefing diário** — todo dia, traz o que importa: pendências, prazos, emails sem resposta, compromissos.
4. **Resolve** — não só lista. Ajuda a resolver: pesquisa, rascunha, organiza, cobra.
5. **Documenta** — enquanto te ajuda, registra tudo. A documentação acontece como efeito colateral do uso.
6. **Adapta** — com o tempo, Prumo te conhece. Sabe que você procrastina com fricção, que prefere resolver antes de catalogar, que odeia cardápio longo.

## Instalação

```bash
# macOS / Linux
bash <(curl -fsSL https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_runtime_install.sh)

# Windows
irm https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_runtime_install.ps1 | iex
```

Depois, crie seu workspace:

```bash
prumo setup --workspace /caminho/da/pasta
```

`prumo setup` instala as skills e cria as conexões de filesystem que cada host descobre por convenção. Após o setup, abra qualquer host compatível no diretório do workspace e ele encontra o Prumo automaticamente.

| Host | Descoberta | Status |
|------|-----------|--------|
| Claude Code | `.claude/skills/` | symlinks criados; discovery por host validado em uso |
| Cowork | `.claude/skills/` | symlinks criados; discovery por host validado em uso |
| Antigravity (Gemini) | `.agent/skills/` | validado em 05/07/2026 (briefing real em workspace configurado) |
| Codex CLI | plugin marketplace | validado em 12/06/2026 (marketplace add + install via TUI `/plugins`) |

> **Nota de segurança:** os comandos de instalação acima apontam pra branch `v5` (mutável). Pra instalação verificável, use uma tag específica: `bash <(curl -fsSL https://raw.githubusercontent.com/tharso/prumo/v5.5.0/scripts/prumo_runtime_install.sh)`, substituindo `v5.5.0` pela versão desejada.

Para atualizar: `prumo update`. Para reparar workspace: `prumo repair --workspace .`

### Discoverability via marketplace (canal opcional)

Usuários que preferem descobrir o Prumo via marketplace do host podem instalar pelo respectivo plugin manager — pra **usar**, é equivalente, um atalho de discovery.

> **Pra atualizar, o runtime é o caminho.** As skills do workspace (`.prumo/skills/`) refrescam via `prumo update` + `prumo repair` — o marketplace instala e descobre, mas não atualiza a cópia do workspace (ela é sincronizada no setup e não se mexe sozinha). Instalar o runtime é o mesmo one-liner do topo; sem ele, o workspace fica na versão do último setup. Razão e alternativas em [DECISIONS.md](DECISIONS.md) (entrada #108).

**Cowork / Claude Code:**

```bash
claude plugin marketplace add https://github.com/tharso/prumo.git#v5
claude plugin install prumo@prumo-marketplace
```

**Codex CLI:**

```bash
codex plugin marketplace add https://github.com/tharso/prumo.git --ref v5
```

Depois, dentro do Codex: `/plugins` → selecionar **prumo** → Install. (A partir do codex-cli 0.125 a instalação acontece no TUI; não existe mais `codex plugin install`.)

**Já tem o Prumo instalado e quer fixar a linha `v5`?** São três passos — adicionar com `#v5` por cima do marketplace que já existe falha no Claude Code:

```bash
# Claude Code
claude plugin marketplace remove prumo-marketplace
claude plugin marketplace add https://github.com/tharso/prumo.git#v5
claude plugin install prumo@prumo-marketplace

# Codex CLI
codex plugin marketplace remove prumo-marketplace
codex plugin marketplace add https://github.com/tharso/prumo.git --ref v5
codex plugin add prumo@prumo-marketplace
```

Sem a linha fixada, depois que a `main` passar ao Prumo novo: no Claude Code, atualizar o plugin traz o Prumo novo; no Codex, a atualização do marketplace falha (o nome é outro) e o Prumo 5 continua instalado. No Cowork, `tharso/prumo` sem linha abre o Prumo novo, e fixar a linha `v5` por lá não foi validado.

**Antigravity (Gemini)** — script standalone para ambientes sem runtime:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_antigravity_install.sh)
```

## Primeiros passos

Três gestos. É isso.

- **"Bom dia"** — briefing do dia
- **Despeja** — qualquer informação que estiver na sua cabeça
- **"Revisão"** — varredura semanal pra nada cair do radar

Se preferir ir direto: abra uma conversa e diga o que está na sua cabeça. Prumo organiza na hora.

## O workspace

O Prumo é **workspace-first**. Toda a identidade (perfil, pessoas, tom, história, curadoria, inbox) mora dentro de **uma** pasta escolhida por você. O plugin (Cowork, Claude Code, Codex, Antigravity, CLI) é executor: sem estado próprio, sem home oculto, sem registro global de workspaces.

Consequências práticas:

- Você escolhe conscientemente a pasta que vira casa do Prumo. Nenhuma pasta vira workspace por acidente: o setup exige confirmação nomeada antes de criar qualquer arquivo.
- Se rodar o Prumo em outra pasta vazia, ele não adota silencioso — propõe criar novo workspace ali ou fechar e voltar pra pasta original. Nunca duplica a vida.
- Workspace é portátil: mover a pasta pra outra máquina leva tudo junto. Paths absolutos em estado persistido são bugs.

Quer duas instâncias (ex: pessoal vs. trabalho)? É opt-in declarado: rode `/prumo:setup` na outra pasta e nomeie. São dois workspaces que não se conversam por design.

## Comandos

| Comando | O que faz |
|---------|-----------|
| `/setup` | Configura o Prumo — wizard conversacional ou modo rápido (despeje e o sistema organiza) |
| `/briefing` | Briefing diário |
| `/acervo` | Navega e revisita o limbo (ideias soltas, pauta hibernando, referências) |
| `/higiene` | Revisão assistida do workspace — detecta e propõe; você decide |
| `/fim` | Encerra a sessão — documenta deltas, roda faxina, propõe limpeza |
| `/menu` | Manual de instruções — lista os comandos e tira dúvidas sobre o funcionamento |

A manutenção sem comando próprio — **faxina** (automática), **sanitização técnica** e **doctor** (diagnóstico) — roda por linguagem natural: "limpa os arquivos", "sanitiza o estado técnico", "diagnostica o runtime".

Pelo runtime CLI também: `prumo setup`, `prumo start`, `prumo briefing`, `prumo migrate` (workspaces flat → nested), `prumo migrate-skills` (workspaces pré-5.2.0 → estrutura nova; ver seção abaixo) e `prumo repair` (regenera arquivos recriáveis).

## Migração entre layouts

A estrutura do workspace evoluiu duas vezes em 2026:

- **Era pré-#65 (até 14/04):** workspace flat — `PAUTA.md`, `INBOX.md` e afins na raiz, estado em `_state/`.
- **Era #65 (15/04):** estrutura nested — dados em `Prumo/`, infra em `.prumo/`, skills em `Prumo/skills/`.
- **Era #77 (5.2.0, 04/05):** skills mudam de `Prumo/skills/` (visível) pra `.prumo/skills/` (oculto, infra de sistema). Mantém cadeia de fallback, alinha com workspace-first.

Cada salto tem comando dedicado:

```bash
# workspace flat (pré-#65) → nested (#65). Wizard interativo.
prumo migrate --workspace /caminho/do/workspace --user-name "Seu Nome"

# workspace nested-#65 → nested-#77 (skills em .prumo/). Pre-flight obrigatório.
prumo migrate-skills --workspace /caminho/do/workspace
```

`prumo migrate-skills` é idempotente: rodar em workspace já migrado, sem skills locais ou em estado ambíguo sai limpo (exit 0 com mensagem). Faz backup automático em `.prumo/backups/relocate-skills/<timestamp>/` antes de mover, e re-renderiza `Prumo/AGENT.md` e `.prumo/system/PRUMO-CORE.md` com os caminhos novos. Em CI ou automação, passe `--yes` pra pular o prompt de confirmação.

## Princípios

- **Tudo local.** Arquivos Markdown no seu computador. Abra com qualquer editor.
- **Sem lock-in.** Deletou o plugin? Seus arquivos continuam lá.
- **Uma entrada.** Sua vida não tem departamentos. Prumo também não.
- **Workspace-first.** Identidade mora no workspace, nunca no plugin. Zero estado global.
- **Proativo.** Não espera você checar. Traz o que importa na hora certa.
- **Resolve, não lista.** Outros sistemas viram mais um trabalho. Prumo tira trabalho.

## Estrutura

```
├── skills/                 # Alma do produto (portáteis entre hosts)
├── runtime/                # Motor mecânico (setup, auth, estado)
├── scripts/                # Instaladores (runtime + hosts específicos)
├── .claude-plugin/         # Manifesto para Cowork e Claude Code
├── .codex-plugin/          # Manifesto para Codex CLI
├── plugin.json             # Manifesto raiz (espelha .claude-plugin/)
├── marketplace.json        # Marketplace raiz
├── CHANGELOG.md            # Histórico
└── VERSION                 # Versão atual
```

## Usando com Obsidian (opcional)

O workspace do Prumo é Markdown puro — se você usa o [Obsidian](https://obsidian.md), pode abrir a pasta `Prumo/` como vault e ganhar grafo, backlinks e busca de graça (as fichas e conexões usam `[[wikilinks]]`; os diários têm nome por data e viram calendário com a extensão gratuita Calendar). **Nada disso é requisito:** o Prumo funciona 100% sem o Obsidian. Guia completo em `skills/prumo/references/guia-obsidian.md`.

## Versão

`5.97.0`

## Licença

MIT

---

[prumo.me](https://prumo.me)
