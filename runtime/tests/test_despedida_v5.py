"""#341 — a despedida do Prumo 5: a 5.97.0 fixa a linha `v5` e avisa da sucessão.

O endereço público passa a hospedar OUTRO produto na `main`; o Prumo 5 fica
congelado no branch `v5`. Três contratos aqui:

1. **Linha `v5`**: nada do que vai pro público leva pra `main` pública — nem
   URL (raw, tarball, `blob`/`tree`), nem manifesto, nem instrução de
   marketplace fora das duas formas medidas. O que é varrido é o que o
   workflow do espelho publica, lido do próprio YAML (lista escrita à mão
   aqui envelheceria junto com o erro): os arquivos que ele copia e o
   `README-MIRROR.md` que ele gera.
2. **Frase de sucessão**: texto exato, por dois caminhos (banner no terminal
   e JSON do preflight), no máximo 1x a cada 7 dias em cada um — e só com a
   versão pública CONFIRMADA igual à local (menor, ilegível ou ausente não
   confirma nada). No `prumo update`, a mesma regra, sem intervalo.
3. **Espelho**: só a `main` do dev publica, e `main` e `v5` públicas saem
   sempre no mesmo commit — push atômico, sem `--force`, fora do guard de
   commit.

O relógio da frase entra por `version_check._utcnow`: nenhum teste depende do
dia em que roda.
"""
from __future__ import annotations

import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from prumo_runtime import __version__
from prumo_runtime import version_check
from prumo_runtime.cli import main
from prumo_runtime.commands import update as update_cmd

REPO_ROOT = Path(__file__).resolve().parents[2]
MIRROR = REPO_ROOT / ".github" / "workflows" / "mirror-to-prumo.yml"
MODULO_COWORK = REPO_ROOT / "skills/prumo/references/modules/cowork-runtime-maintenance.md"

FRASE = (
    "O Prumo 5 parou nesta versão. O Prumo novo é outro produto e mora no mesmo "
    "endereço: https://github.com/tharso/prumo#readme"
)
AGORA = datetime.datetime(2026, 9, 1, 12, 0, tzinfo=datetime.timezone.utc)

# Origem de cada `cp [-R] <src> "$STAGE/...` do staging do espelho (mesma
# convenção textual do test_mirror_dist_consistency).
_CP_PATTERN = re.compile(r'^\s*cp\s+(?:-R\s+)?(\S+)\s+"\$STAGE', re.MULTILINE)
# O repositório PÚBLICO, e só ele: `tharso/prumo`, com ou sem `.git`, que não
# continua em outro nome de repositório (`tharso/prumo-dev`, `tharso/prumo2`…).
_REPO_PUBLICO = r"tharso/prumo(?:\.git)?(?![\w.-])"
# O que leva quem está no Prumo 5 pra `main` pública, onde vai morar outro
# produto: URL raw, página (`blob`/`tree`) e tarball da `main` DESSE
# repositório, e o `ref` de manifesto (que não traz o repositório na linha).
_MAIN_PUBLICA = re.compile(
    rf"{_REPO_PUBLICO}/(?:(?:blob|tree)/)?main(?![\w-])"
    rf"|{_REPO_PUBLICO}\S*refs/heads/main(?![\w-])"
    r'|"ref"\s*:\s*"main"'
)
# Instrução de marketplace: só nas duas formas MEDIDAS no ensaio da virada.
# O grupo captura o alvo de cada `marketplace add` que cite o repo público.
_MARKETPLACE_ADD = re.compile(rf"marketplace add\s+(\S*{_REPO_PUBLICO}\S*(?: --ref \S+)?)")
_FORMAS_MEDIDAS = (
    "https://github.com/tharso/prumo.git#v5",
    "https://github.com/tharso/prumo.git --ref v5",
)
MARKETPLACE_CLAUDE = f"claude plugin marketplace add {_FORMAS_MEDIDAS[0]}"
MARKETPLACE_CODEX = f"codex plugin marketplace add {_FORMAS_MEDIDAS[1]}"
# `prumo@prumo` falha nos dois hosts: o marketplace se chama `prumo-marketplace`.
_ID_ERRADO = re.compile(r"prumo@prumo(?!-marketplace)")

# Caches que NÃO confirmam "parou nesta versão": pública menor que a local
# (resposta suspeita, #215 — com ou sem a flag) e texto que não é versão.
NAO_CONFIRMAM = (
    {"remote_version": "0.0.1"},
    {"remote_version": "0.0.1", "suspect": True},
    {"remote_version": "<html>404</html>"},
    {"remote_version": ""},
)


def _leva_pra_main_publica(linha: str) -> bool:
    if _MAIN_PUBLICA.search(linha):
        return True
    # Em prosa o comando vem entre crases e seguido de pontuação.
    alvos = (alvo.rstrip("`.,;:)") for alvo in _MARKETPLACE_ADD.findall(linha))
    return any(alvo not in _FORMAS_MEDIDAS for alvo in alvos)


def _script_do_passo(nome: str) -> str:
    """O `run: |` do passo `nome`, sem o recuo do YAML: o que o runner entrega
    ao bash."""
    linhas = MIRROR.read_text(encoding="utf-8").splitlines()
    cursor = linhas.index("        run: |", linhas.index(f"      - name: {nome}")) + 1
    corpo: list[str] = []
    for linha in linhas[cursor:]:
        if linha.strip() and not linha.startswith(" " * 10):
            break
        corpo.append(linha[10:])
    return "\n".join(corpo).rstrip("\n") + "\n"


def _readme_do_espelho() -> str:
    """O `README-MIRROR.md` que o staging gera (o heredoc do workflow)."""
    (texto,) = re.findall(
        r"""cat > "\$STAGE/README-MIRROR\.md" <<'EOF'\n(.*?)\nEOF\n""",
        _script_do_passo("Staging do subset distribuível"),
        re.DOTALL,
    )
    return texto


def _changelog_da_despedida(texto: str) -> str:
    """Exceção nomeada: as entradas históricas do CHANGELOG contam como era
    (inclusive a `main` pública de então). Entra na varredura da despedida em
    diante: do topo até a entrada 5.97.0, inclusive (uma manutenção 5.97.1
    fica acima dela). Sem a 5.97.0 não há corte — varre tudo."""
    despedida = re.search(r"^## \[5\.97\.0\]", texto, re.MULTILINE)
    anterior = despedida and re.search(r"^## \[", texto[despedida.end() :], re.MULTILINE)
    return texto[: despedida.end() + anterior.start()] if anterior else texto


def _arquivos_distribuidos() -> list[Path]:
    origens = _CP_PATTERN.findall(MIRROR.read_text(encoding="utf-8"))
    arquivos: list[Path] = []
    for origem in origens:
        if origem.startswith("-"):  # flag de outro `cp` (ex.: `cp -a "$STAGE"/.`)
            continue
        caminho = REPO_ROOT / origem
        if caminho.is_dir():
            arquivos.extend(p for p in sorted(caminho.rglob("*")) if p.is_file())
        else:
            arquivos.append(caminho)
    return arquivos


def _publicado() -> list[tuple[str, str]]:
    """(rótulo, texto) de tudo que o espelho publica."""
    textos = [("README-MIRROR.md (gerado pelo workflow)", _readme_do_espelho())]
    for arquivo in _arquivos_distribuidos():
        if "__pycache__" in arquivo.parts:
            continue
        try:
            texto = arquivo.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rotulo = arquivo.relative_to(REPO_ROOT).as_posix()
        if rotulo == "CHANGELOG.md":
            texto = _changelog_da_despedida(texto)
        textos.append((rotulo, texto))
    return textos


class LinhaV5Tests(unittest.TestCase):
    def test_subconjunto_distribuido_nao_aponta_pra_main_publica(self) -> None:
        arquivos = _arquivos_distribuidos()
        relativos = {p.relative_to(REPO_ROOT).as_posix() for p in arquivos}
        # Varredura vazia passaria verde: o subconjunto tem que conter o que
        # sabidamente vai pro público.
        for esperado in (
            "README.md",
            "marketplace.json",
            ".claude-plugin/marketplace.json",
            ".codex-plugin/marketplace.json",
            "runtime/prumo_runtime/version_check.py",
            "scripts/prumo_runtime_install.sh",
            "skills/prumo/references/prumo-core.md",
        ):
            self.assertIn(esperado, relativos)

        achados = [
            f"{rotulo}:{numero}: {linha.strip()[:120]}"
            for rotulo, texto in _publicado()
            for numero, linha in enumerate(texto.splitlines(), start=1)
            if _leva_pra_main_publica(linha)
        ]
        self.assertEqual(
            achados,
            [],
            "O que vai pro público ainda leva pra `main` pública (a linha do Prumo 5 é a `v5`):\n"
            + "\n".join(achados),
        )

    def test_varredura_recusa_o_que_leva_a_main_e_poupa_as_excecoes(self) -> None:
        recusadas = (
            "curl https://raw.githubusercontent.com/tharso/prumo/main/VERSION",
            "https://github.com/tharso/prumo/archive/refs/heads/main.tar.gz",
            '"ref": "main"',
            "veja https://github.com/tharso/prumo/blob/main/README.md",
            "veja https://github.com/tharso/prumo/tree/main/skills",
            "claude plugin marketplace add tharso/prumo",
            "claude plugin marketplace add https://github.com/tharso/prumo.git",
            "codex plugin marketplace add tharso/prumo@v5",  # forma que ninguém mediu
            "claude plugin marketplace add https://github.com/tharso/prumo.git#v55",
            # Uma forma medida na mesma linha não absolve a outra.
            f"`{MARKETPLACE_CLAUDE}`; `codex plugin marketplace add tharso/prumo`.",
        )
        poupadas = (
            # Exceção nomeada: o link de sucessão aponta pra `main` de propósito.
            FRASE,
            MARKETPLACE_CLAUDE,
            MARKETPLACE_CODEX,
            f"com `{MARKETPLACE_CLAUDE}` e `{MARKETPLACE_CODEX}`.",
            "https://github.com/tharso/prumo-dev/blob/main/DECISIONS.md",  # o repo de dev é outro
            # Manifesto: a linha vem no `ref` ao lado (test_manifestos_buscam_o_plugin_na_v5).
            '"url": "https://github.com/tharso/prumo.git",',
        )
        for linha in recusadas:
            with self.subTest(recusada=linha):
                self.assertTrue(_leva_pra_main_publica(linha))
        for linha in poupadas:
            with self.subTest(poupada=linha):
                self.assertFalse(_leva_pra_main_publica(linha))
        # A outra exceção nomeada: do CHANGELOG, só a despedida é varrida.
        despedida = _changelog_da_despedida((REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("## [5.97.0]", despedida)
        self.assertNotIn("## [5.96.1]", despedida)

    def test_varredura_so_acusa_o_repositorio_publico(self) -> None:
        # A mesma URL em dois repositórios: só a do público é acusada. O
        # `-dev` é o repo de desenvolvimento (sua `main` segue valendo); os
        # outros são sufixos possíveis de nome de repositório.
        moldes = (
            "https://github.com/{repo}/archive/refs/heads/main.tar.gz",
            "https://raw.githubusercontent.com/{repo}/main/VERSION",
            "https://github.com/{repo}/blob/main/README.md",
            "https://github.com/{repo}/tree/main",
            "claude plugin marketplace add {repo}",
            "claude plugin marketplace add https://github.com/{repo}.git",
        )
        for molde in moldes:
            with self.subTest(molde=molde, repo="tharso/prumo"):
                self.assertTrue(_leva_pra_main_publica(molde.format(repo="tharso/prumo")))
            for outro in ("tharso/prumo-dev", "tharso/prumo2", "tharso/prumo_lab", "tharso/prumo.wiki"):
                with self.subTest(molde=molde, repo=outro):
                    self.assertFalse(_leva_pra_main_publica(molde.format(repo=outro)))

    def test_corte_do_changelog_vai_ate_a_5_97_0_inclusive(self) -> None:
        # Uma manutenção 5.97.1 entra ACIMA da 5.97.0: as duas são da
        # despedida em diante e entram na varredura; a história, não.
        sintetico = (
            "# Changelog\n\n## [Unreleased]\n\n"
            "## [5.97.1] - 2027-01-10\n\n- manutenção\n\n"
            "## [5.97.0] - 2026-12-25\n\n- despedida\n\n"
            "## [5.96.1] - 2026-08-11\n\n- história\n\n"
            "## [5.96.0] - 2026-08-11\n\n- mais história\n"
        )
        corte = _changelog_da_despedida(sintetico)
        for entra in ("## [Unreleased]", "## [5.97.1]", "- manutenção", "## [5.97.0]", "- despedida"):
            with self.subTest(entra=entra):
                self.assertIn(entra, corte)
        for fica_de_fora in ("## [5.96.1]", "- história", "## [5.96.0]"):
            with self.subTest(fica_de_fora=fica_de_fora):
                self.assertNotIn(fica_de_fora, corte)

    def test_readme_do_espelho_conta_a_verdade_da_v5(self) -> None:
        texto = _readme_do_espelho()
        for marca in ("`v5`", "5.97.0", "`main`", MARKETPLACE_CLAUDE, MARKETPLACE_CODEX, "prumo@prumo-marketplace"):
            with self.subTest(marca=marca):
                self.assertIn(marca, texto)
        # O texto antigo recomendava três caminhos que, depois da virada,
        # entregam o Prumo novo (ou nada).
        for antigo in ("via marketplace", "pip install", "clone direto"):
            with self.subTest(antigo=antigo):
                self.assertNotIn(antigo, texto)
        self.assertNotRegex(texto, _ID_ERRADO)

    def test_modulo_do_cowork_avisa_que_sem_linha_abre_o_prumo_novo(self) -> None:
        texto = " ".join(MODULO_COWORK.read_text(encoding="utf-8").split())
        self.assertIn("`tharso/prumo` sem linha", texto)
        self.assertIn("abre o Prumo novo", texto)
        self.assertIn("não foi validado", texto)
        self.assertIn("não há caminho validado no Cowork", texto)
        # Nenhuma sintaxe pra fixar a `v5` na UI do Cowork foi medida: o
        # módulo avisa, não inventa uma.
        self.assertNotRegex(texto, r"tharso/prumo(?:\.git)?[@#]v5")

    def test_modulo_do_cowork_marca_cadastro_e_reparo_como_de_antes_da_sucessao(self) -> None:
        # O aviso do cabeçalho não basta: quem cai direto no passo lê ALI que
        # a validação é de antes da sucessão. A marca entra no próprio lugar,
        # e o passo segue como estava.
        texto = " ".join(MODULO_COWORK.read_text(encoding="utf-8").split())
        self.assertIn(
            "formulário da UI (**validado antes da sucessão**): ```text tharso/prumo ```", texto
        )
        self.assertIn(
            "**Reparo validado antes da sucessão:** remover o marketplace INTEIRO na UI → "
            "re-adicionar como `owner/repo`",
            texto,
        )
        self.assertNotIn("**Reparo validado:**", texto)

    def test_manifestos_buscam_o_plugin_na_v5(self) -> None:
        for rel in ("marketplace.json", ".claude-plugin/marketplace.json", ".codex-plugin/marketplace.json"):
            with self.subTest(manifesto=rel):
                data = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
                self.assertEqual(data["plugins"][0]["source"]["ref"], "v5")

    def test_runtime_e_instaladores_buscam_a_v5(self) -> None:
        versao = "https://raw.githubusercontent.com/tharso/prumo/v5/VERSION"
        tarball = "https://github.com/tharso/prumo/archive/refs/heads/v5.tar.gz"
        self.assertEqual(version_check.REMOTE_VERSION_URL, versao)
        self.assertEqual(update_cmd.REMOTE_VERSION_URL, versao)
        self.assertEqual(update_cmd.ARCHIVE_URL, tarball)
        for rel in ("scripts/prumo_runtime_install.sh", "scripts/prumo_antigravity_install.sh"):
            with self.subTest(script=rel):
                script = (REPO_ROOT / rel).read_text(encoding="utf-8")
                self.assertIn(tarball, script)
                # O tarball da `v5` extrai em `prumo-v5/`: a raiz é achada
                # pelo padrão `prumo-*`, nunca por um nome fixo.
                self.assertIn("-name 'prumo-*'", script)
                self.assertNotIn("prumo-main", script)

    def test_readme_instala_pela_v5_e_avisa_no_topo(self) -> None:
        texto = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for linha in (
            "bash <(curl -fsSL https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_runtime_install.sh)",
            "irm https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_runtime_install.ps1 | iex",
            "bash <(curl -fsSL https://raw.githubusercontent.com/tharso/prumo/v5/scripts/prumo_antigravity_install.sh)",
            MARKETPLACE_CLAUDE,
            "claude plugin install prumo@prumo-marketplace",
            MARKETPLACE_CODEX,
            # Quem já tem o Prumo instalado fixa a `v5` em três passos.
            "claude plugin marketplace remove prumo-marketplace",
            "codex plugin marketplace remove prumo-marketplace",
            "codex plugin add prumo@prumo-marketplace",
        ):
            with self.subTest(linha=linha):
                self.assertIn(linha, texto.splitlines())
        self.assertNotRegex(texto, _ID_ERRADO)
        topo = "\n".join(texto.splitlines()[:8])
        for marca in ("`v5`", "5.97.0", "`main`"):
            with self.subTest(marca=marca):
                self.assertIn(marca, topo)


class EspelhoPublicaMainEV5Tests(unittest.TestCase):
    PUSH = 'git -C "$WORK" push --atomic origin HEAD:refs/heads/main HEAD:refs/heads/v5'

    def setUp(self) -> None:
        self.linhas = MIRROR.read_text(encoding="utf-8").splitlines()

    def test_push_atomico_das_duas_refs_sem_force(self) -> None:
        # Comentário pode citar `--force` (o YAML explica por que não usa);
        # comando, nunca.
        comandos = [linha.split("#", 1)[0] for linha in self.linhas]
        pushes = [c.strip() for c in comandos if re.search(r"\bgit\b.*\bpush\b", c)]
        self.assertIn(self.PUSH, pushes)
        self.assertFalse(
            [c for c in pushes if "HEAD:main" in c],
            "sobrou push só da main — a v5 ficaria pra trás",
        )
        for comando in pushes:
            with self.subTest(comando=comando):
                self.assertNotIn("--force", comando)

    def test_push_fica_fora_do_guard_de_commit(self) -> None:
        # Dentro do `else` do "commita só se mudou", um run sem mudança no
        # subset nunca criaria a v5 que ainda não existe. O push é irmão do
        # `git add -A`, não filho do guard.
        def recuo(trecho: str) -> int:
            (linha,) = [item for item in self.linhas if trecho in item]
            return len(linha) - len(linha.lstrip())

        self.assertEqual(recuo(self.PUSH), recuo('git -C "$WORK" add -A'))

    def test_so_a_main_do_dev_abre_o_bloco_que_publica(self) -> None:
        # Estático, roda em qualquer host; o comportamento do passo está em
        # SoAMainDoDevPublicaTests. Duas linhas olham pra branch: a trava que
        # recusa as outras e o bloco que publica — nenhuma com `refs/heads/*` solto.
        por_branch = [
            linha.strip()
            for linha in self.linhas
            if re.match(r'\s*if \[\[ "\$\{GITHUB_REF\}" [!=]= refs/heads/', linha)
        ]
        self.assertEqual(
            por_branch,
            [
                'if [[ "${GITHUB_REF}" == refs/heads/* && "${GITHUB_REF}" != refs/heads/main ]]; then',
                'if [[ "${GITHUB_REF}" == refs/heads/main ]]; then',
            ],
        )


@unittest.skipUnless(os.name == "posix", "o passo do espelho é bash (o runner é Linux)")
class SoAMainDoDevPublicaTests(unittest.TestCase):
    """Roda o script do passo de push COMO ESTÁ no YAML, com um `git` de
    mentira que só anota como foi chamado."""

    def _roda(self, ref: str) -> tuple[int, str, list[str]]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        raiz = Path(tmp.name)
        registro = raiz / "git.log"
        falso = raiz / "bin" / "git"
        falso.parent.mkdir()
        falso.write_text(
            "#!/usr/bin/env bash\n"
            'echo "$*" >> "$GIT_LOG"\n'
            'if [ "$1" = clone ]; then mkdir -p "${@: -1}"; fi\n',
            encoding="utf-8",
        )
        falso.chmod(0o755)
        for pasta in ("runner", "stage"):
            (raiz / pasta).mkdir()
        (raiz / "stage" / "VERSION").write_text("x\n", encoding="utf-8")
        env = {
            "PATH": f"{falso.parent}{os.pathsep}{os.environ['PATH']}",
            "GIT_LOG": str(registro),
            "GITHUB_REF": ref,
            "GITHUB_SHA": "a" * 40,
            "RUNNER_TEMP": str(raiz / "runner"),
            "STAGE": str(raiz / "stage"),
            "MIRROR_TOKEN": "x",
        }
        proc = subprocess.run(
            ["bash", "-c", _script_do_passo("Push pra prumo público")],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        chamadas = registro.read_text(encoding="utf-8").splitlines() if registro.exists() else []
        return proc.returncode, proc.stderr, chamadas

    def test_a_main_publica_as_duas_refs(self) -> None:
        rc, erro, chamadas = self._roda("refs/heads/main")
        self.assertEqual(rc, 0, erro)
        pushes = [c for c in chamadas if "push" in c.split()]
        self.assertEqual(len(pushes), 1, chamadas)
        self.assertTrue(
            pushes[0].endswith("push --atomic origin HEAD:refs/heads/main HEAD:refs/heads/v5")
        )

    def test_outra_branch_falha_em_voz_alta_e_nao_publica(self) -> None:
        # O disparo manual aceita qualquer branch. `main-hotfix` e `feat/main`
        # são as que um casamento por prefixo ou por sufixo deixaria passar.
        for branch in ("feat/341-despedida-v5", "main-hotfix", "feat/main"):
            with self.subTest(branch=branch):
                rc, erro, chamadas = self._roda(f"refs/heads/{branch}")
                self.assertNotEqual(rc, 0)
                self.assertIn("só a main do prumo-dev publica", erro)
                self.assertIn(branch, erro)
                self.assertEqual([c for c in chamadas if "push" in c.split()], [])


class _CacheIsolado(unittest.TestCase):
    """Cache de versão num diretório descartável + relógio fixo em AGORA."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache_file = Path(tmp.name) / "prumo" / "version-check.json"
        for alvo, valor in (("_cache_path", self.cache_file), ("_utcnow", AGORA)):
            patcher = mock.patch.object(version_check, alvo, return_value=valor)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _grava(self, **campos) -> None:
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        self.cache_file.write_text(json.dumps(campos), encoding="utf-8")

    def _le(self) -> dict:
        return json.loads(self.cache_file.read_text(encoding="utf-8"))

    @staticmethod
    def _ha(**delta) -> str:
        return (AGORA - datetime.timedelta(**delta)).isoformat()


class FraseDeSucessaoTests(unittest.TestCase):
    def test_texto_exato(self) -> None:
        self.assertEqual(version_check.FRASE_SUCESSAO, FRASE)


class IntervaloDaFraseTests(_CacheIsolado):
    """A regra única dos dois caminhos: 1x a cada 7 dias por carimbo, só com a
    versão pública confirmada igual à local, e carimbo gravado ANTES de a
    frase sair."""

    CARIMBO = "sucessao_notified_at"

    def _cabe(self, **cache) -> bool:
        self._grava(**cache)
        return version_check._claim_sucessao(self._le(), self.cache_file, self.CARIMBO)

    def test_sem_carimbo_cabe_e_carimba_com_o_relogio(self) -> None:
        self.assertTrue(self._cabe(remote_version=__version__))
        self.assertEqual(self._le()[self.CARIMBO], AGORA.isoformat())

    def test_dentro_de_7_dias_nao_cabe_e_nao_recarimba(self) -> None:
        recente = self._ha(days=6, hours=23, minutes=59)
        self.assertFalse(self._cabe(remote_version=__version__, **{self.CARIMBO: recente}))
        self.assertEqual(self._le()[self.CARIMBO], recente)

    def test_aos_7_dias_exatos_cabe_de_novo(self) -> None:
        self.assertTrue(self._cabe(remote_version=__version__, **{self.CARIMBO: self._ha(days=7)}))

    def test_carimbo_ilegivel_vale_como_nunca_avisado(self) -> None:
        self.assertTrue(self._cabe(remote_version=__version__, **{self.CARIMBO: "ontem"}))

    def test_versao_mais_nova_conhecida_cala_a_frase(self) -> None:
        # "Parou nesta versão" seria falso com update pendente.
        self.assertFalse(self._cabe(remote_version="99.0.0"))
        self.assertNotIn(self.CARIMBO, self._le())

    def test_sem_versao_remota_conhecida_nao_cabe(self) -> None:
        self.assertFalse(self._cabe(remote_version=None, failed=True))

    def test_remota_menor_invalida_ou_suspeita_nao_cabe_nem_carimba(self) -> None:
        for cache in NAO_CONFIRMAM:
            with self.subTest(cache=cache):
                self.assertFalse(self._cabe(**cache))
                self.assertNotIn(self.CARIMBO, self._le())

    def test_carimbo_que_nao_grava_nao_libera_a_frase(self) -> None:
        self._grava(remote_version=__version__)
        with mock.patch.object(version_check, "_write_cache", return_value=False):
            self.assertFalse(
                version_check._claim_sucessao(self._le(), self.cache_file, self.CARIMBO)
            )


class BannerNoTerminalTests(_CacheIsolado):
    """Caminho (a): o humano no terminal, pelo banner cache-only de sempre."""

    def _notifica(self, *, suprimido: bool = False, formato: str = "text") -> str:
        buf = io.StringIO()
        with mock.patch.object(version_check, "_should_suppress", return_value=suprimido), \
             redirect_stderr(buf):
            version_check.check_and_notify(command="start", format_arg=formato)
        return buf.getvalue()

    def test_frase_sai_uma_vez_e_cala_por_7_dias(self) -> None:
        self._grava(remote_version=__version__, checked_at=AGORA.isoformat())
        self.assertEqual(self._notifica(), FRASE + "\n")
        self.assertEqual(self._notifica(), "")
        self.assertEqual(self._le()["sucessao_notified_at"], AGORA.isoformat())

    def test_frase_volta_depois_de_7_dias(self) -> None:
        self._grava(remote_version=__version__, sucessao_notified_at=self._ha(days=8))
        self.assertEqual(self._notifica(), FRASE + "\n")

    def test_supressao_cala_a_frase_e_nao_carimba(self) -> None:
        self._grava(remote_version=__version__)
        self.assertEqual(self._notifica(suprimido=True), "")
        self.assertNotIn("sucessao_notified_at", self._le())

    def test_json_ci_e_pipe_seguem_suprimindo(self) -> None:
        # Sem mock da supressão: as mesmas portas do banner de versão. O
        # último caso é o controle — terminal de verdade, e a frase sai.
        self._grava(remote_version=__version__)
        casos = (
            ({"CI": "true"}, "text", True, ""),
            ({}, "json", True, ""),
            ({}, "text", False, ""),  # stderr que não é terminal (pipe)
            ({}, "text", True, FRASE + "\n"),
        )
        for env, formato, tty, esperado in casos:
            with self.subTest(env=env, formato=formato, tty=tty):
                buf = io.StringIO()
                with mock.patch.dict(os.environ, env, clear=True), \
                     mock.patch.object(version_check.sys, "stderr") as stderr:
                    stderr.isatty.return_value = tty
                    stderr.write.side_effect = buf.write
                    version_check.check_and_notify(command="start", format_arg=formato)
                self.assertEqual(buf.getvalue(), esperado)
                self.assertEqual("sucessao_notified_at" in self._le(), bool(esperado))

    def test_remota_menor_invalida_ou_suspeita_cala_a_frase_e_nao_carimba(self) -> None:
        for cache in NAO_CONFIRMAM:
            with self.subTest(cache=cache):
                self._grava(**cache, checked_at=AGORA.isoformat())
                self.assertEqual(self._notifica(), "")
                self.assertNotIn("sucessao_notified_at", self._le())

    def test_banner_de_versao_nova_continua_como_e(self) -> None:
        self._grava(remote_version="99.0.0", last_notified_at=None)
        saida = self._notifica()
        self.assertIn("Prumo 99.0.0 disponível", saida)
        self.assertNotIn("parou nesta versão", saida)

    def test_carimbo_do_terminal_nao_gasta_o_do_agente(self) -> None:
        self._grava(remote_version=__version__, checked_at=AGORA.isoformat())
        self._notifica()
        with mock.patch.object(version_check, "_should_fetch", return_value=False):
            status = version_check.ensure_fresh_status(allow_network=True)
        self.assertEqual(status["aviso_ao_usuario"], FRASE)


class PreflightDoAgenteTests(_CacheIsolado):
    """Caminho (b): o agente que conduz o briefing, pelo JSON do preflight
    (`prumo version-check --ensure-fresh`) — o canal estruturado por onde o
    estado de versão já chega."""

    def _preflight(self, *, remota: str | None = __version__, rede: bool = True) -> dict:
        with mock.patch.object(version_check, "_fetch_remote_version", return_value=remota):
            return version_check.ensure_fresh_status(allow_network=rede)

    def test_frase_vem_no_json_uma_vez_e_cala_por_7_dias(self) -> None:
        self.assertEqual(self._preflight()["aviso_ao_usuario"], FRASE)
        self.assertNotIn("aviso_ao_usuario", self._preflight())
        self.assertEqual(self._le()["sucessao_agent_notified_at"], AGORA.isoformat())

    def test_frase_volta_depois_de_7_dias(self) -> None:
        self._grava(
            remote_version=__version__,
            checked_at=AGORA.isoformat(),
            sucessao_agent_notified_at=self._ha(days=7),
        )
        self.assertEqual(self._preflight()["aviso_ao_usuario"], FRASE)

    def test_refresh_do_cache_preserva_os_dois_carimbos(self) -> None:
        # O refetch reconstrói o cache do zero: sem carregar os carimbos, o
        # intervalo de 7 dias viraria 24h (o TTL do cache).
        terminal, agente = self._ha(days=2), self._ha(days=3)
        self._grava(
            remote_version=__version__,
            checked_at="2020-01-01T00:00:00+00:00",
            sucessao_notified_at=terminal,
            sucessao_agent_notified_at=agente,
        )
        with mock.patch.object(
            version_check, "_fetch_remote_version", return_value=__version__
        ) as fetch:
            status = version_check.ensure_fresh_status(allow_network=True)
        fetch.assert_called_once()
        self.assertNotIn("aviso_ao_usuario", status)
        self.assertEqual(self._le()["sucessao_notified_at"], terminal)
        self.assertEqual(self._le()["sucessao_agent_notified_at"], agente)

    def test_sem_ensure_fresh_so_reporta_nao_avisa_nem_carimba(self) -> None:
        self._grava(remote_version=__version__, checked_at=AGORA.isoformat())
        self.assertNotIn("aviso_ao_usuario", self._preflight(rede=False))
        self.assertNotIn("sucessao_agent_notified_at", self._le())

    def test_update_disponivel_cala_a_frase(self) -> None:
        status = self._preflight(remota="99.0.0")
        self.assertTrue(status["update_available"])
        self.assertNotIn("aviso_ao_usuario", status)

    def test_checagem_que_falhou_nao_avisa(self) -> None:
        self.assertNotIn("aviso_ao_usuario", self._preflight(remota=None))

    def test_remota_menor_fica_suspeita_e_nao_avisa_nem_carimba(self) -> None:
        status = self._preflight(remota="0.0.1")
        self.assertTrue(status["remote_suspect"])
        self.assertNotIn("aviso_ao_usuario", status)
        self.assertNotIn("sucessao_agent_notified_at", self._le())

    def test_remota_invalida_nao_avisa_nem_carimba(self) -> None:
        self.assertNotIn("aviso_ao_usuario", self._preflight(remota="<html>404</html>"))
        self.assertNotIn("sucessao_agent_notified_at", self._le())

    def test_cache_que_nao_confirma_nao_avisa_nem_carimba(self) -> None:
        # Sem refetch (dentro do TTL): o preflight responde com o que o cache
        # já tem — e o que ele tem não confirma nada.
        for cache in NAO_CONFIRMAM:
            with self.subTest(cache=cache):
                self._grava(**cache, checked_at=AGORA.isoformat())
                with mock.patch.object(version_check, "_should_fetch", return_value=False):
                    status = version_check.ensure_fresh_status(allow_network=True)
                self.assertNotIn("aviso_ao_usuario", status)
                self.assertNotIn("sucessao_agent_notified_at", self._le())

    def test_carimbo_do_agente_nao_gasta_o_do_terminal(self) -> None:
        self._preflight()
        buf = io.StringIO()
        with mock.patch.object(version_check, "_should_suppress", return_value=False), \
             redirect_stderr(buf):
            version_check.check_and_notify(command="start", format_arg="text")
        self.assertEqual(buf.getvalue(), FRASE + "\n")

    def test_comando_version_check_entrega_a_frase_no_json(self) -> None:
        buf = io.StringIO()
        with mock.patch.object(version_check, "_fetch_remote_version", return_value=__version__), \
             redirect_stdout(buf):
            rc = main(["version-check", "--ensure-fresh"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue())["aviso_ao_usuario"], FRASE)


class UpdateMostraAFraseTests(unittest.TestCase):
    """`prumo update` e `prumo update --check`: sem intervalo — toda vez que
    confirmam que a versão pública é igual à local."""

    def setUp(self) -> None:
        if sys.version_info < (3, 11):
            self.skipTest("prumo update requer tomllib (stdlib 3.11+) — #301")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.marker = self.tmp / "install-method.json"
        self.marker.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "launcher": "manual",
                    "package_manager": "pip-user",
                    "source_kind": "archive",
                }
            ),
            encoding="utf-8",
        )

    def _update(self, *argv: str, remota: str | None) -> str:
        buf = io.StringIO()
        with mock.patch.object(update_cmd, "install_marker_path", return_value=self.marker), \
             mock.patch.object(update_cmd, "fetch_remote_version", return_value=remota), \
             mock.patch.object(update_cmd, "_execute_plan") as executa, \
             mock.patch.object(update_cmd.Path, "cwd", return_value=self.tmp), \
             redirect_stdout(buf):
            rc = main(["update", *argv])
        self.assertEqual(rc, 0)
        executa.assert_not_called()
        return buf.getvalue()

    def test_update_e_check_mostram_a_frase_sem_intervalo(self) -> None:
        for argv in (("--check",), ("--check",), ()):
            with self.subTest(argv=argv):
                self.assertIn(FRASE, self._update(*argv, remota=__version__).splitlines())

    def test_json_carrega_a_frase(self) -> None:
        saida = self._update("--check", "--format", "json", remota=__version__)
        self.assertEqual(json.loads(saida)["aviso_ao_usuario"], FRASE)

    def test_remota_menor_ou_invalida_nao_mostra(self) -> None:
        # Local à frente da pública é o caso suspeito (#215); texto que não é
        # versão não confirma nada. Nenhum dos dois sustenta "parou nesta versão".
        for remota in ("0.0.1", "<html>404</html>"):
            with self.subTest(remota=remota):
                self.assertNotIn("parou nesta versão", self._update("--check", remota=remota))
                payload = json.loads(self._update("--check", "--format", "json", remota=remota))
                self.assertFalse(payload["needs_update"])
                self.assertNotIn("aviso_ao_usuario", payload)

    def test_versao_mais_nova_disponivel_nao_mostra(self) -> None:
        self.assertNotIn("parou nesta versão", self._update("--check", remota="99.0.0"))
        payload = json.loads(self._update("--check", "--format", "json", remota="99.0.0"))
        self.assertTrue(payload["needs_update"])
        self.assertNotIn("aviso_ao_usuario", payload)

    def test_sem_rede_nao_mostra(self) -> None:
        # Sem versão remota não há o que confirmar.
        self.assertNotIn("parou nesta versão", self._update("--check", remota=None))
        payload = json.loads(self._update("--format", "json", remota=None))
        self.assertNotIn("aviso_ao_usuario", payload)


if __name__ == "__main__":
    unittest.main()
