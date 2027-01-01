#!/usr/bin/env python3
"""Carte d'un projet de code, effets d'un changement, contrôles et outils. Sans dépendance ni installation. Le programme n'envoie rien, sauf avec « controle --reseau » ou « controle --seulement dependances », qui donnent la liste des dépendances au registre. Les tests et les outils du projet, eux, gardent leurs propres accès au réseau.

  projet.py carte    [dossier]     pile, commandes, entrées, routes, variables, manques
  projet.py impact   <fichier>...  qui dépend de ces fichiers, quels tests rejouer
  projet.py controle [dossier]     contrôles intégrés, tests, types, style, secrets : tous en même temps
  projet.py outils   [dossier]     outils utiles à ce projet : présents, absents

Options : --inconnu         dossier reçu ou téléchargé : rien de ce qu'il contient n'est lancé, git compris. À lancer par « python3 -I »
          --dossier d       impact : racine du projet, si ce n'est pas le dossier courant ; ou le projet en premier
          --seulement a,b   controle : integre, tests, types, style, format, shell, github, secrets, dependances
          --construire      controle : ajoute la construction, après les autres
          --reseau          controle : ajoute les failles connues (envoie la liste des dépendances au registre)
          --delai 100       controle : secondes accordées à chacun
Codes de retour : 0 correct, 1 défaut trouvé, 2 mauvais usage, 3 aucun contrôle joué.
"""
import argparse
import ast
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

try:
    import tomllib
except ImportError:  # Python 3.9 et 3.10
    tomllib = None

TOUJOURS_SAUTES = {".git", "node_modules", ".venv", "venv", "__pycache__", "vendor", "Pods", "site-packages", ".fondateur"}
GENERES = {"dist", "build", "out", "target", "coverage", "bower_components", "DerivedData", ".next", ".nuxt", ".svelte-kit", ".output", ".gradle",
           ".dart_tool", ".turbo", ".cache", ".tox", ".nox", ".mypy_cache", ".ruff_cache", ".pytest_cache", ".idea", ".expo", ".terraform"}
LANGAGES = {".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
            ".mjs": "JavaScript", ".cjs": "JavaScript", ".py": "Python", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".swift": "Swift",
            ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".c": "C", ".h": "C", ".cpp": "C++", ".hpp": "C++", ".dart": "Dart", ".vue": "Vue",
            ".svelte": "Svelte", ".astro": "Astro", ".html": "HTML", ".css": "CSS", ".scss": "CSS", ".sql": "SQL", ".sh": "Shell", ".ex": "Elixir",
            ".exs": "Elixir", ".lua": "Lua", ".r": "R", ".R": "R", ".ino": "C++"}
JS = {".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro"}
SUFFIXES_JS = ["", ".ts", ".tsx", ".d.ts", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".json", ".vue", ".svelte", ".astro", ".css", ".scss", ".sass",
               ".less", ".native.tsx", ".native.ts", ".native.js", ".ios.tsx", ".ios.ts", ".ios.js", ".android.tsx", ".android.ts", ".android.js",
               ".web.tsx", ".web.ts", ".web.js"]
BIBLIOTHEQUES = {"next": "Next.js", "nuxt": "Nuxt", "@sveltejs/kit": "SvelteKit", "svelte": "Svelte", "astro": "Astro", "@remix-run/react": "Remix",
                 "react-router": "React Router", "expo": "Expo", "react-native": "React Native", "react": "React", "vue": "Vue", "@angular/core": "Angular",
                 "solid-js": "Solid", "electron": "Electron", "@tauri-apps/api": "Tauri", "express": "Express", "fastify": "Fastify", "hono": "Hono",
                 "koa": "Koa", "@nestjs/core": "NestJS", "@trpc/server": "tRPC", "graphql": "GraphQL", "prisma": "Prisma", "drizzle-orm": "Drizzle",
                 "typeorm": "TypeORM", "sequelize": "Sequelize", "mongoose": "Mongoose", "@supabase/supabase-js": "Supabase", "firebase": "Firebase",
                 "stripe": "Stripe", "tailwindcss": "Tailwind CSS", "vite": "Vite", "webpack": "webpack", "vitest": "Vitest", "jest": "Jest", "mocha": "Mocha",
                 "@playwright/test": "Playwright", "cypress": "Cypress", "typescript": "TypeScript", "eslint": "ESLint", "@biomejs/biome": "Biome",
                 "prettier": "Prettier", "django": "Django", "flask": "Flask", "fastapi": "FastAPI", "sqlalchemy": "SQLAlchemy", "alembic": "Alembic",
                 "pydantic": "Pydantic", "celery": "Celery", "pandas": "pandas", "streamlit": "Streamlit", "pytest": "pytest", "ruff": "Ruff", "mypy": "mypy"}
VERROUS = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "bun.lock": "bun", "bun.lockb": "bun", "package-lock.json": "npm", "npm-shrinkwrap.json": "npm"}
CONSIGNES = ("CLAUDE.md", "AGENTS.md", "GEMINI.md", "CONTRIBUTING.md", ".cursorrules", ".github/copilot-instructions.md")
EXEMPLES_ENV = (".env.example", ".env.sample", ".env.template", ".env.dist", ".env.local.example", "env.example", "example.env")
SECRETS = [("clé AWS", r"\bAKIA[0-9A-Z]{16}\b"), ("jeton GitHub", r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_\w{60,}"),
           ("clé privée", r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----(?:\s|\\n)*[A-Za-z0-9+/=]{40}"), ("clé Stripe de production", r"\b[sr]k_live_[A-Za-z0-9]{16,}"),
           ("jeton Slack", r"\bxox[abpr]-[A-Za-z0-9-]{10,}"), ("clé d'un service d'IA", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}"),
           ("jeton npm", r"\bnpm_[A-Za-z0-9]{36}\b"), ("jeton GitLab", r"\bglpat-[\w-]{20,}"), ("clé SendGrid", r"\bSG\.[\w-]{22}\.[\w-]{43}\b"), ("jeton Hugging Face", r"\bhf_[A-Za-z0-9]{34}\b"),
           ("adresse d'envoi Slack", r"\bhooks\.slack\.com/services/T\w+/B\w+/\w{16,}"), ("jeton Telegram", r"\b\d{8,10}:AA[\w-]{33}\b")]
ENTREES = {"index.html", "main.py", "app.py", "manage.py", "wsgi.py", "asgi.py", "__main__.py", "main.go", "main.rs", "main.ts", "main.tsx", "main.js", "main.jsx", "index.ts", "index.js",
           "index.tsx", "server.ts", "server.js", "server.mjs", "serveur.js", "serveur.mjs", "app.ts", "app.js", "App.js", "App.tsx", "App.jsx", "App.vue", "layout.tsx", "main.dart", "Program.cs", "Main.java"}
REPERES = ("AKIA", "ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "PRIVATE KEY", "k_live_", "xox", "sk-", "npm_", "glpat-", "SG.", "hf_", "hooks.slack.com", ":AA")
# Un déclencheur qui donne les droits du dépôt, et une ligne qui va chercher le code proposé par un inconnu.
DROITS_DU_DEPOT = r"""^(?:["']?on["']?\s*:[^#\n]*|\s*(?:-\s*)?["']?)\bpull_request_target\b"""
CODE_D_UN_INCONNU = r"""^[^#\n]*?(?:\b(?:ref|repository):\s*["']?(?:refs/pull/)?\$\{\{\s*github\.(?:event\.(?:pull_request\.(?:head\b|number|merge_commit_sha)|number)|head_ref)|\bgh pr checkout\b)"""
JSON_STRICTS = {"package.json", "composer.json", "manifest.json", "app.json", "vercel.json", "components.json", "package-lock.json"}
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07")
# (nom, commande, pour quoi, ce qu'il apporte, version essayée et commande une fois installé, ou site de l'outil). Liste seulement affichée par « outils » : rien n'est téléchargé.
OUTILS = [
    ("ripgrep", "rg", "*", "chercher vite dans tout le code", "version essayée : 14.1.0 ; gestionnaire de paquets du système"),
    ("ast-grep", "ast-grep", "*", "remplacer un motif de code partout sans toucher aux textes", "paquet npm @ast-grep/cli, version essayée : 0.51.4 ; une fois installé : ast-grep run"),
    ("gitleaks", "gitleaks", "git", "mots de passe et clés oubliés, historique compris", "version essayée : 8.30.1 ; programme seul : github.com/gitleaks/gitleaks/releases"),
    ("gh", "gh", "github", "demandes de fusion et contrôles GitHub depuis le terminal", "non essayé ; cli.github.com"),
    ("knip", "knip", "js", "fichiers, exports et paquets qui ne servent plus", "version essayée : 6.58.0 ; une fois dans le projet : npx --no-install knip"),
    ("jscpd", "jscpd", "*", "code copié-collé", "version essayée : 5.4.4 ; une fois dans le projet : npx --no-install jscpd . --threshold 3"),
    ("biome", "biome", "js", "fautes, style et mise en forme en une commande", "paquet npm @biomejs/biome, version essayée : 2.6.12 ; une fois dans le projet : npx --no-install biome check"),
    ("uv", "uv", "py", "environnement, versions fixées et outils Python", "version essayée : 0.14.0 ; docs.astral.sh/uv"),
    ("ruff", "ruff", "py", "fautes, style et mise en forme en une commande", "version essayée : 0.17.8 ; une fois installé : ruff check ."),
    ("ty", "ty", "py", "erreurs de types", "version essayée : 1.5.0 ; une fois installé : ty check"),
    ("deptry", "deptry", "py", "paquets manquants ou inutiles", "version essayée : 0.25.1 ; une fois installé : deptry ."),
    ("shellcheck", "shellcheck", "sh", "pièges des scripts shell", "version essayée : 0.12.0.1 du paquet shellcheck-py ; une fois installé : shellcheck <fichier.sh>"),
    ("actionlint", "actionlint", "ci", "erreurs des ateliers GitHub Actions", "version essayée : 1.7.12.25 du paquet actionlint-py ; une fois installé : actionlint"),
    ("zizmor", "zizmor", "ci", "ateliers GitHub Actions trop ouverts", "version essayée : 1.33.1 ; une fois installé : zizmor --offline ."),
    ("squawk", "squawk", "sql", "migrations PostgreSQL qui bloqueraient la base", "version essayée : 2.77.0 du paquet squawk-cli ; une fois dans le projet : npx --no-install squawk <migration.sql>"),
    ("osv-scanner", "osv-scanner", "deps", "failles connues des dépendances", "version essayée : 2.8.1 ; programme seul : github.com/google/osv-scanner/releases"),
    ("git-cliff", "git-cliff", "git", "journal des changements depuis l'historique", "version essayée : 2.14.2 ; une fois installé : git-cliff --unreleased"),
]


class Erreur(Exception):
    """Mauvais usage : message affiché, code 2."""


def nom_de(f): return f.rsplit("/", 1)[-1]


def ext_de(f):
    n = nom_de(f); i = n.rfind(".")
    return n[i:] if i > 0 else ""


def parent_de(f): return f.rsplit("/", 1)[0] if "/" in f else "."


def lire_json(texte):
    """JSON, ou JSON avec commentaires et virgules finales (tsconfig, réglages d'éditeur)."""
    try:
        return json.loads(texte)
    except ValueError:
        sans = re.sub(r'("(?:\\.|[^"\\\n])*")|//[^\n]*|/\*.*?\*/', lambda m: m[1] or "", texte, flags=re.S)
        return json.loads(re.sub(r'("(?:\\.|[^"\\\n])*")|,(?=\s*[}\]])', lambda m: m[1] or "", sans))


def sans_commentaires(t):
    """Retire d'un fichier JavaScript les commentaires, les gabarits et les chaînes qui contiennent elles-mêmes du code."""
    motif = r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|\x60(?:\\.|[^\x60\\])*\x60|//[^\n]*|/\*.*?\*/|(?<=[(,=:\[!&|?{};\s])/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*"""
    code = re.compile(r"\b(?:import|require)\s*\(|\bfrom\s*\\?['\"]|\bimport\s*\\?['\"]")
    return re.sub(motif, lambda m: ("''" if code.search(m[1]) else m[1]) if m[1] else "\n" * m[0].count("\n"), t, flags=re.S)


NOM_DE_TEST = re.compile(r"(?:^test[_-].*|.*_test)\.(?:py|go|dart|exs|m?js|ts)$|\.(?:test|spec)\.[cm]?[jt]sx?$|Tests?\.(?:java|kt|cs|swift|php)$|_(?:spec|test)\.rb$")
LIEUX_DE_TEST = {"tests", "test", "__tests__", "e2e", "spec"}
DEMOS = {"templates", "template", "examples", "example", "demos", "demo", "playground", "samples"}
DECORS = {"fixtures", "__fixtures__", "testdata", "test-data", "snapshots", "__snapshots__", "mocks", "__mocks__"}


def est_test(f):
    return bool(NOM_DE_TEST.search(nom_de(f)) or not LIEUX_DE_TEST.isdisjoint(f.split("/")[:-1]) and ext_de(f) in LANGAGES)


def est_actif(f):
    """Faux pour un fichier de décor : ses faux secrets et ses fautes voulues ne sont pas des défauts du projet."""
    return DECORS.isdisjoint(f.split("/"))


def programme(nom):
    """Chemin d'un programme de la machine. Windows cherche d'abord dans le dossier courant : un « git.exe » posé dans un projet reçu serait lancé. Un tel chemin est relatif, donc écarté."""
    x = shutil.which(nom)
    return x if x and os.path.isabs(x) else None


def executer(argv, dossier, delai, erreurs=subprocess.STDOUT, **reglages):
    """Le seul endroit qui lance un programme : git en lecture, et les contrôles déclarés par le projet. Aucun texte du projet n'est confié à un shell.
    Rend (sortie, code, terminé à temps). Passé le délai, le programme et ceux qu'il a lancés sont arrêtés."""
    env = {**os.environ, "CI": "true", "NO_COLOR": "1", "FORCE_COLOR": "0", "PYTHONDONTWRITEBYTECODE": "1", **reglages}
    proc = subprocess.Popen([shutil.which(argv[0]) or argv[0], *argv[1:]], cwd=dossier, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=erreurs, start_new_session=os.name == "posix")
    try:
        return proc.communicate(timeout=delai)[0], proc.returncode, True
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL) if os.name == "posix" else proc.kill()
        return proc.communicate()[0], proc.returncode, False


class Projet:
    def __init__(self, racine, inconnu=False):
        self.racine, self.inconnu = Path(racine).resolve(), inconnu
        if not self.racine.is_dir():
            raise Erreur(f"dossier introuvable : {racine}")
        self._textes, self.sautes, self._coupes, self.sous_modules = {}, set(), None, False
        suivis = self.git("ls-files", "-z", "-co", "--exclude-standard")
        self.suivi = suivis is not None
        self.fichiers = self._par_git(suivis) if self.suivi else self._par_dossier()
        self.ensemble = set(self.fichiers)
        self.minuscules, self.par_nom = {f.lower(): f for f in self.fichiers}, defaultdict(list)
        for f in self.fichiers: self.par_nom[nom_de(f)].append(f)

    def git(self, *a):
        """Lecture seule. Un dépôt reçu peut régler git pour qu'il lance un programme. Rien de cela ne part d'ici : ni crochet, ni moniteur, ni filtre, ni sous-module,
        ni dépôt caché dans un dossier, ni recherche d'un objet absent. None si git ne répond pas, ou si un filtre ne peut pas être coupé."""
        if self.inconnu or not programme("git"):
            return None
        if self._coupes is None:  # « git status » lance le filtre du dépôt sur chaque fichier qui a pu changer
            brut, code = self._git("config", "-z", "--get-regexp", r"^filter\.")
            noms = {x.split("\n")[0][len("filter."):].rpartition(".")[0] for x in brut.split("\0") if x}
            surs = code in (0, 1) and all(re.fullmatch(r"[\w .+@/-]+", n) for n in noms)
            self._coupes = [y for n in sorted(noms) for y in ("-c", f"filter.{n}.process=", "-c", f"filter.{n}.clean=", "-c", f"filter.{n}.required=false")] if surs else False
        if self._coupes is False:
            return None
        sortie, code = self._git(*self._coupes, *a)
        return sortie if code == 0 else None

    def _git(self, *a):
        neutre = ("core.fsmonitor=false", "core.quotePath=false", f"core.hooksPath={os.devnull}", "safe.bareRepository=explicit", "fetch.bundleURI=", "core.alternateRefsCommand=")
        try:
            sortie, code, _ = executer([programme("git"), "-C", str(self.racine), *(y for x in neutre for y in ("-c", x)), *a], self.racine, 60, subprocess.DEVNULL,
                                       GIT_ALLOW_PROTOCOL="aucun", GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
        except OSError:
            return "", -1
        return sortie.decode("utf-8", "replace").replace("\r\n", "\n"), code

    def en_attente(self, *a):
        """Lignes de « git status », sans les notes de travail de Fondateur. None si git n'a pas répondu. L'intérieur d'un sous-module n'est pas regardé."""
        t = self.git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", "--ignore-submodules=dirty", *a)
        return None if t is None else [l for l in t.split("\0") if l and ".fondateur/" not in l]

    def filtres(self, lignes):
        """Vrai si un de ces fichiers passe par un filtre du dépôt, comme Git LFS. Il n'a pas été lancé : le fichier peut paraître modifié sans l'être."""
        if not lignes or not self._coupes: return False
        ici = (self.git("rev-parse", "--show-prefix") or "").rstrip("\n")  # « status » part de la racine du dépôt, « check-attr » du dossier du projet
        t = self.git("check-attr", "-z", "filter", "--", *(l[3:].removeprefix(ici) for l in lignes[:200]))
        return any(x not in ("unspecified", "unset") for x in (t or "").split("\0")[2::3])

    def _par_git(self, sortie):
        garde = []
        for f in sorted(set(sortie.split("\0")) - {""}):
            saute = next((x for x in f.split("/")[:-1] if x in TOUJOURS_SAUTES), None)
            if saute:
                if not saute.startswith((".", "__")): self.sautes.add(saute)
            elif (self.racine / f).is_symlink(): continue
            elif (self.racine / f).is_file(): garde.append(f)
            elif (self.racine / f).is_dir(): self.sous_modules = True
        return garde

    def _par_dossier(self):
        garde = []
        for d, sous, noms in os.walk(self.racine):
            for x in list(sous):
                if x in TOUJOURS_SAUTES | GENERES or (Path(d) / x / "pyvenv.cfg").is_file() or (Path(d) / x).is_symlink():
                    sous.remove(x)
                    if not x.startswith((".", "__")): self.sautes.add(x)
            garde += [(Path(d) / n).relative_to(self.racine).as_posix() for n in noms if not (Path(d) / n).is_symlink()]
        return sorted(garde)

    def texte(self, f, maxi=1_500_000):
        if f not in self._textes:
            p, t = self.racine / f, ""
            try:
                if p.is_file() and p.stat().st_size <= maxi:
                    brut = p.read_bytes()
                    t = "" if b"\0" in brut[:4096] else brut.decode("utf-8", "replace")
            except OSError:
                pass
            self._textes[f] = t
        return self._textes[f]

    def json(self, f):
        try:
            d = lire_json(self.texte(f))
        except (ValueError, RecursionError):
            return {}
        return d if isinstance(d, dict) else {}

    def existe(self, f):
        return f in self.ensemble or (self.racine / f).exists()

    def nommes(self, *noms, profondeur=9):
        return sorted(f for n in noms for f in self.par_nom.get(n, ()) if f.count("/") < profondeur)

    # --- Pile, dépendances, commandes
    def paquets_node(self):
        """package.json de la racine d'abord, puis les autres : [(dossier, contenu)]."""
        return [(parent_de(f), self.json(f)) for f in sorted(self.nommes("package.json", profondeur=4), key=lambda f: (f.count("/"), f)) if est_actif(f)]

    def gestionnaire(self, dossier, contenu):
        """Gestionnaire de paquets, fichier de verrouillage trouvé ici ou plus haut."""
        ici = PurePosixPath(dossier)
        for d in (ici, *ici.parents):
            for v, g in VERROUS.items():
                if self.existe(chemin := (d / v).as_posix()):
                    return g, chemin
        declare = str(contenu.get("packageManager", "")).split("@")[0]
        return (declare if declare in ("npm", "pnpm", "yarn", "bun") else "npm"), None

    def toml(self, f):
        t = self.texte(f)
        if tomllib:
            try:
                return tomllib.loads(t)
            except tomllib.TOMLDecodeError:
                return {}
        d = {"tool": {k: {} for k in re.findall(r"^\[tool\.([\w-]+)", t, re.M)}, "project": {}}  # repli : ce qu'il faut pour reconnaître la pile
        if m := re.search(r"^dependencies\s*=\s*\[(.*?)\]", t, re.M | re.S):
            d["project"]["dependencies"] = re.findall(r"[\"']([^\"']+)[\"']", m[1])
        if m := re.search(r"^requires-python\s*=\s*[\"']([^\"']+)", t, re.M):
            d["project"]["requires-python"] = m[1]
        groupes = re.findall(r"^\[(?:dependency-groups|project\.optional-dependencies)\](.*?)(?=^\[|\Z)", t, re.M | re.S)
        d["dependency-groups"] = {"tous": re.findall(r"[\"']([A-Za-z][^\"'\n]*)[\"']", "\n".join(groupes))}
        return d

    def dependances_python(self):
        """{nom: version demandée}, toutes sources confondues."""
        trouve = {}
        def note(x):
            if isinstance(x, str) and (m := re.match(r"\s*([A-Za-z][\w.-]*)\s*(?:\[[^\]]*\])?\s*([^;#]*)", x)):
                trouve.setdefault(m[1].lower().replace("_", "-"), m[2].strip())
        for f in self.nommes("pyproject.toml", profondeur=3):
            d = self.toml(f)
            p, poesie = d.get("project", {}), d.get("tool", {}).get("poetry", {})
            for x in p.get("dependencies", []): note(x)
            for groupe in (*p.get("optional-dependencies", {}).values(), *d.get("dependency-groups", {}).values()):
                for x in groupe: note(x)
            for groupe in (poesie, *[g for g in poesie.get("group", {}).values() if isinstance(g, dict)]):
                for n, v in (groupe.get("dependencies", {}) or {}).items(): note(f"{n} {v if isinstance(v, str) else ''}")
        for f in self.fichiers:
            if re.search(r"(?:^|/)requirements[\w.-]*\.(?:txt|in)$|(?:^|/)requirements/[\w.-]+\.txt$", f) and f.count("/") < 3:
                for l in self.texte(f).splitlines():
                    if not l.lstrip().startswith(("#", "-")): note(l)
        for f in self.nommes("Pipfile", profondeur=3):
            for n, v in re.findall(r"^([\w.-]+)\s*=\s*[\"']([^\"']*)", self.texte(f), re.M): note(f"{n} {v}")
        return trouve

    def python(self):
        """Interpréteur du projet s'il a son environnement, sinon celui de la machine."""
        for v in (".venv", "venv"):
            for b in ("bin/python", "Scripts/python.exe"):
                if (self.racine / v / b).exists(): return str(self.racine / v / b)
        return "python3" if shutil.which("python3") else "python"

    def commandes(self):
        """[(rôle, dossier, commande, origine, texte du script)]. Rôles : installer, lancer, tests, bout en bout, types, style, format, construction."""
        c = []
        for i, (d, p) in enumerate(x for x in self.paquets_node() if DEMOS.isdisjoint(x[0].split("/"))):
            g, verrou = self.gestionnaire(d, p)
            scripts = {k: v for k, v in (p.get("scripts") or {}).items() if isinstance(v, str)}
            f = "package.json" if d == "." else d + "/package.json"
            if i == 0 or not (verrou and "/" not in verrou):
                neuf = "--immutable" if self.existe(".yarnrc.yml") else "--frozen-lockfile"
                c.append(("installer", d, {"npm": "npm ci", "pnpm": "pnpm install --frozen-lockfile", "yarn": f"yarn install {neuf}", "bun": "bun install --frozen-lockfile"}[g]
                          if verrou else f"{g} install", verrou or f"{f}, sans fichier de verrouillage", ""))
            pris = set()
            for role, noms in (("lancer", ("dev", "start", "serve", "develop")), ("tests", ("test", "tests", "test:unit", "unit")), ("bout en bout", ("test:e2e", "e2e", "test:browser")),
                               ("types", ("typecheck", "type-check", "check-types", "check:types", "types", "tsc")), ("style", ("lint", "lint:check", "check:lint")),
                               ("format", ("format:check", "fmt:check", "check:format", "prettier:check")), ("construction", ("build",))):
                n = next((n for n in noms if n in scripts), None)
                if n is None and "check" in scripts and "check" not in pris and re.search({"types": r"tsc|svelte-check|astro check", "style": r"biome|eslint|oxlint"}.get(role, "$^"), scripts["check"]):
                    n = "check"
                if n is None or "no test specified" in scripts[n]: continue
                pris.add(n)
                c.append((role, d, f"npm {n}" if g == "npm" and n in ("test", "start") else f"{g} run {n}", f"{f}, « {n} »", scripts[n]))
        dep, pyp = self.dependances_python(), self.toml("pyproject.toml") if "pyproject.toml" in self.ensemble else {}
        modules = [f for f in self.fichiers if f.endswith(".py")]
        if modules:
            for v, k in (("uv.lock", "uv sync --locked"), ("poetry.lock", "poetry install"), ("Pipfile.lock", "pipenv sync --dev"), ("requirements.txt", "environnement .venv, puis les paquets de requirements.txt avec pip")):
                if v in self.ensemble:
                    c.append(("installer", ".", k, v, "")); break
            else:
                if pyp.get("project"): c.append(("installer", ".", "environnement .venv, puis le projet lui-même avec pip", "pyproject.toml, sans fichier de verrouillage", ""))
            for f in self.nommes("manage.py", profondeur=3): c.append(("lancer", parent_de(f), "python manage.py runserver", f, ""))
            for f in modules:
                if est_test(f) or f.count("/") > 3: continue
                if m := re.search(r"^(\w+)\s*(?::[^=\n]+)?=\s*(FastAPI|Flask)\(", self.texte(f), re.M):
                    mod = re.sub(r"^src\.|\.__init__$", "", f[:-3].replace("/", "."))
                    c.append(("lancer", ".", f"uvicorn {mod}:{m[1]} --reload" if m[2] == "FastAPI" else f"flask --app {mod} run", f, ""))
            tests = [f for f in modules if re.search(r"(?:^|/)(?:test_[^/]*|[^/]*_test)\.py$", f) and est_actif(f)]
            if tests:
                avec = "pytest" in dep or "pytest" in pyp.get("tool", {}) or {"pytest.ini", "conftest.py"} & {nom_de(f) for f in self.fichiers} or any(re.search(r"^\s*(?:import|from) pytest\b", self.texte(f), re.M) for f in tests)
                lieux = {parent_de(f) for f in tests}
                ou = next(iter(lieux)) if len(lieux) == 1 else "."
                c.append(("tests", ".", "python -m pytest -q" if avec else "python -m unittest" if ou == "." or f"{ou}/__init__.py" in self.ensemble else f"python -m unittest discover -s {ou}", f"{len(tests)} fichier(s) de test", ""))
        for f, roles in (("go.mod", (("lancer", "go run ."), ("tests", "go test ./..."), ("types", "go vet ./..."), ("construction", "go build ./..."))),
                         ("Cargo.toml", (("lancer", "cargo run"), ("tests", "cargo test"), ("types", "cargo check"), ("construction", "cargo build"))),
                         ("pubspec.yaml", (("installer", "flutter pub get"), ("lancer", "flutter run"), ("tests", "flutter test"), ("types", "flutter analyze"))),
                         ("Package.swift", (("tests", "swift test"), ("construction", "swift build"))),
                         ("pom.xml", (("tests", ("./mvnw" if "mvnw" in self.ensemble else "mvn") + " -q test"), ("construction", ("./mvnw" if "mvnw" in self.ensemble else "mvn") + " -q package"))),
                         ("mix.exs", (("installer", "mix deps.get"), ("tests", "mix test"))),
                         ("Gemfile", (("installer", "bundle install"), ("tests", "bundle exec rspec" if "spec" in {f.split("/")[0] for f in self.fichiers} else "bin/rails test"))),
                         ("composer.json", (("installer", "composer install"), ("tests", "vendor/bin/phpunit")))):
            if f in self.ensemble:
                for role, k in roles:
                    if f != "Cargo.toml" or role != "lancer" or self.existe("src/main.rs"):
                        if f != "go.mod" or role != "lancer" or self.existe("main.go"): c.append((role, ".", k, f, ""))
        g = next((f for f in ("build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts") if f in self.ensemble), None)
        if g: c += [("tests", ".", "./gradlew test", g, ""), ("construction", ".", "./gradlew build", g, "")]
        if "artisan" in self.ensemble: c.append(("lancer", ".", "php artisan serve", "artisan", ""))
        if n := next((f for f in self.fichiers if f.count("/") < 2 and f.endswith((".sln", ".csproj"))), None): c += [("lancer", ".", "dotnet run", n, ""), ("tests", ".", "dotnet test", n, "")]
        for f, k in (("Makefile", "make"), ("justfile", "just"), ("Justfile", "just")):
            cibles = re.findall(r"^([A-Za-z][\w-]*)(?:\s[^:=\n]*)?:(?!=)", self.texte(f), re.M) if f in self.ensemble else []
            for role, noms in (("installer", ("install", "setup", "deps")), ("lancer", ("dev", "run", "start", "serve")), ("tests", ("test", "tests")), ("style", ("lint",)), ("construction", ("build",))):
                if n := next((n for n in noms if n in cibles), None): c.append((role, ".", f"{k} {n}", f, ""))
        for f in self.fichiers:
            if f.count("/") == 0 and re.fullmatch(r"(?:docker-)?compose(?:\.\w+)?\.ya?ml", f): c.append(("lancer", ".", "docker compose up", f, "")); break
        if not self.paquets_node():  # Node sans package.json : le fichier qui écoute, et les essais écrits avec node:test
            js = [f for f in self.fichiers if ext_de(f) in (".js", ".mjs", ".cjs") and est_actif(f)]
            if s := next((f for f in js if f.count("/") < 2 and not est_test(f) and re.search(r"\bcreateServer\b[\s\S]*\.listen\(", self.texte(f))), None): c.append(("lancer", ".", f"node {s}", s, ""))
            if n := sum(bool(re.search(r"\bnode:test\b", self.texte(f))) for f in js if est_test(f)): c.append(("tests", ".", "node --test", f"{n} fichier(s) de test", ""))
        if not any(r == "lancer" for r, *_ in c) and "index.html" in self.ensemble: c.append(("lancer", ".", "python3 -m http.server --bind 127.0.0.1 0", "index.html, site sans construction", ""))
        return c

    def bibliotheques(self):
        vus = {}
        for d, p in self.paquets_node():
            for k in ("dependencies", "devDependencies", "peerDependencies"):
                for n, v in (p.get(k) or {}).items():
                    if n in BIBLIOTHEQUES: vus.setdefault(BIBLIOTHEQUES[n], str(v) if re.match(r"[\^~<>=\d]", str(v)) else "")
        for n, v in self.dependances_python().items():
            if n in BIBLIOTHEQUES: vus.setdefault(BIBLIOTHEQUES[n], v)
        return vus

    # --- Liens entre fichiers
    def alias(self):
        """Raccourcis d'import déclarés dans tsconfig ou jsconfig : [(préfixe, dossier cible)]."""
        trouve = []
        for f in self.nommes("tsconfig.json", "tsconfig.app.json", "tsconfig.base.json", "jsconfig.json", profondeur=4):
            o = self.json(f).get("compilerOptions") or {}
            base = os.path.normpath(os.path.join(os.path.dirname(f), str(o.get("baseUrl", "."))))
            for k, v in (o.get("paths") or {}).items():
                if k.endswith("/*") and isinstance(v, list) and v and str(v[0]).endswith("/*"):
                    trouve.append((os.path.dirname(f), k[:-1], os.path.normpath(os.path.join(base, str(v[0])[:-2]))))
        return trouve

    def _resoudre_js(self, chemin):
        """Fichier du projet désigné par un chemin sans extension, sinon None."""
        for s in SUFFIXES_JS:
            if chemin + s in self.ensemble: return chemin + s
        if m := re.match(r"(.*)\.([cm]?)jsx?$", chemin):
            for s in (f".{m[2]}ts", ".tsx", ".d.ts"):
                if m[1] + s in self.ensemble: return m[1] + s
        for s in SUFFIXES_JS[1:]:
            if f"{chemin}/index{s}" in self.ensemble: return f"{chemin}/index{s}"
        return None

    def liens(self):
        """{fichier: fichiers importés}, et les imports relatifs qui ne mènent à rien : [(fichier, ligne, chemin, vrai nom si seule la casse diffère)]."""
        if hasattr(self, "_liens"): return self._liens
        sorties, perdus, alias = defaultdict(set), [], self.alias()
        imports = re.compile(r"""^[ \t]*(?:import|export)\b[^;'"]*?\bfrom\s*(['"])(?P<a>[^'"\n]+)\1|^[ \t]*import\s*(['"])(?P<b>[^'"\n]+)\3|\b(?:import|require)\s*\(\s*(['"])(?P<c>[^'"\n]+)\5\s*\)""", re.M)
        for f in self.fichiers:
            ext = ext_de(f)
            if ext in JS and not f.endswith(".min.js"):
                t = sans_commentaires(self.texte(f))
                for m in imports.finditer(t):
                    s = re.split(r"[?#]", m["a"] or m["b"] or m["c"])[0]
                    if s.startswith("."):
                        cible = os.path.normpath(os.path.join(os.path.dirname(f), s))
                    else:
                        cible = next((os.path.join(d, s[len(p):]) for z, p, d in alias if s.startswith(p) and (not z or f.startswith(z + "/"))), None)
                        if cible is None: continue
                        cible = os.path.normpath(cible)
                    if cible.startswith(".."): continue
                    if r := self._resoudre_js("" if cible == "." else cible): sorties[f].add(r)
                    elif s.startswith("."): self._perdu(perdus, f, t[:m.start("a") if m["a"] else m.start("b") if m["b"] else m.start("c")].count("\n") + 1, s, cible)
            elif ext == ".py":
                self._liens_python(f, sorties, perdus)
        self._liens = ({k: v - {k} for k, v in sorties.items()}, perdus)
        return self._liens

    def _perdu(self, perdus, f, ligne, s, cible):
        noms = [cible + x for x in SUFFIXES_JS] + [f"{cible}/index{x}" for x in SUFFIXES_JS[1:]]
        vrai = next((self.minuscules[n.lower()] for n in noms if n.lower() in self.minuscules), None)
        if vrai: perdus.append((f, ligne, s, vrai))
        elif not any((self.racine / n).is_file() for n in noms) and not re.search(r"\.(?:node|wasm)$|generated|(?:^|/)gen(?:/|$)|\.gen$|(?:^|/)(?:dist|build|out)(?:/|$)|\$types|\+types|\.velite|\$\{", s) \
                and not list((self.racine / cible).parent.glob(PurePosixPath(cible).stem + "@*x*")): perdus.append((f, ligne, s, None))

    def _liens_python(self, f, sorties, perdus):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                arbre = ast.parse(self.texte(f))
        except (SyntaxError, ValueError, RecursionError):
            return
        ici, proteges = PurePosixPath(f).parent, {id(n) for t in ast.walk(arbre) if isinstance(t, ast.Try) for n in ast.walk(t)}
        def module(base, nom):
            c = (base / nom.replace(".", "/")).as_posix() if nom else base.as_posix()
            return next((x for x in (c + ".py", c + "/__init__.py", c + ".pyi") if x in self.ensemble), None)
        for n in ast.walk(arbre):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if r := next((r for b in (ici, PurePosixPath("."), PurePosixPath("src")) if (r := module(b, a.name))), None): sorties[f].add(r)
            elif isinstance(n, ast.ImportFrom):
                bases = [ici, PurePosixPath("."), PurePosixPath("src")]
                if n.level:
                    bases = [ici.parents[n.level - 2] if 1 < n.level <= len(ici.parents) + 1 else ici]
                for b in bases:
                    r = module(b, n.module or "")
                    dossier = (b / (n.module or "").replace(".", "/")).as_posix()
                    precis = {x for a in n.names if (x := module(PurePosixPath(dossier), a.name))}
                    if r or precis:
                        sorties[f] |= precis or {r}
                        break
                else:
                    if n.level and n.module and id(n) not in proteges and "version" not in n.module and not (self.racine / dossier).exists() and not list((self.racine / dossier).parent.glob(PurePosixPath(dossier).name + ".*")):
                        perdus.append((f, n.lineno, "." * n.level + n.module, None))

    # --- Repérages dans le code
    def routes(self):
        """[(méthode, chemin, fichier, ligne)]."""
        r, noms = [], set(self.bibliotheques())
        def note(m, c, f, l): r.append((m.upper(), c or "/", f, l))
        for f in self.fichiers:
            if est_test(f) or not est_actif(f): continue
            for cle, motif in (("Next.js", r"(?:^|/)app/(?:(.*)/)?(page|route)\.[jt]sx?$"), ("SvelteKit", r"(?:^|/)src/routes/(?:(.*)/)?\+(page|server)\.(?:svelte|[jt]s)$")):
                if cle in noms and (m := re.search(motif, f)):
                    chemin = "/" + "/".join(x for x in (m[1] or "").split("/") if x and not re.fullmatch(r"\(.*\)|@.*", x))
                    verbes = re.findall(r"^export\s+(?:async\s+)?(?:function|const)\s+(GET|POST|PUT|PATCH|DELETE)\b", self.texte(f), re.M) if m[2] != "page" else ["page"]
                    note(" ".join(verbes) or "?", chemin, f, 1)
            if noms & {"Next.js", "Nuxt", "Astro"} and (m := re.search(r"(?:^|/)pages/(.+)\.(?:[jt]sx?|vue|astro|md)$", f)) and not nom_de(f).startswith("_"):
                note("page", "/" + re.sub(r"(?:^|/)index$", "", m[1]), f, 1)
            if "Expo" in noms and "expo-router" in self.texte("package.json") and (m := re.search(r"(?:^|/)app/(.+)\.[jt]sx?$", f)) and not nom_de(f).startswith(("_", "+")):
                note("écran", "/" + "/".join(x for x in re.sub(r"(?:^|/)index$", "", m[1]).split("/") if not re.fullmatch(r"\(.*\)", x)), f, 1)
            ext, t = ext_de(f), ""
            if ext in JS: t = self.texte(f)
            if t and re.search(r"express|fastify|hono|koa|elysia|Router\(", t, re.I):
                for m in re.finditer(r"\b(?:app|router|server|api|fastify|routes?|r)\s*\.\s*(get|post|put|patch|delete|all)\(\s*(['\"\x60])(/[^'\"\x60\n]*)\2", t): note(m[1], m[3], f, t.count("\n", 0, m.start()) + 1)
            if t and re.search(r"createServer|http|Deno\.serve|Bun\.serve", t):
                for m in re.finditer(r"\b(?:pathname|url|path|chemin|route)\s*===?\s*(['\"])(/[^'\"\n]*)\1", t):
                    ligne = t[t.rfind("\n", 0, m.start()) + 1:(t.find("\n", m.end()) + 1 or len(t))]
                    v = re.search(r"['\"](GET|POST|PUT|PATCH|DELETE)['\"]", ligne)
                    note(v[1] if v else "?", m[2], f, t.count("\n", 0, m.start()) + 1)
            if t and "@Controller" in t:
                base = (re.search(r"@Controller\(\s*['\"]([^'\"]*)", t) or ["", ""])[1]
                for m in re.finditer(r"@(Get|Post|Put|Patch|Delete)\(\s*(?:['\"]([^'\"]*)['\"])?", t): note(m[1], "/" + "/".join(x for x in (base.strip("/"), (m[2] or "").strip("/")) if x), f, t.count("\n", 0, m.start()) + 1)
            if ext == ".py":
                t = self.texte(f)
                for m in re.finditer(r"^\s*@\w+\.(route|get|post|put|patch|delete|websocket)\(\s*['\"]([^'\"]*)['\"]([^\n]*)", t, re.M):
                    v = re.findall(r"['\"](GET|POST|PUT|PATCH|DELETE)['\"]", m[3]) if m[1] == "route" else [m[1]]
                    note(" ".join(v) or "GET", m[2], f, t.count("\n", 0, m.start(2)) + 1)
                if nom_de(f) == "urls.py":
                    for m in re.finditer(r"\b(?:re_)?path\(\s*r?['\"]([^'\"]*)['\"]", t): note("?", "/" + m[1], f, t.count("\n", 0, m.start()) + 1)
            motifs = {".go": r"\.(?:HandleFunc|Handle|(GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete))\(\s*\"([^\"]+)\"", ".php": r"Route::(get|post|put|patch|delete)\(\s*['\"]([^'\"]*)['\"]",
                      ".java": r"@(Get|Post|Put|Patch|Delete)Mapping\(\s*(?:value\s*=\s*)?\"([^\"]*)\"", ".kt": r"@(Get|Post|Put|Patch|Delete)Mapping\(\s*\"([^\"]*)\""}
            if ext in motifs or f == "config/routes.rb":
                t = self.texte(f)
                for m in re.finditer(motifs.get(ext, r"^\s*(get|post|put|patch|delete|resources?)\s+['\":]([^'\",\s]+)"), t, re.M):
                    if ext != ".go" or "/" in m[2]: note(m[1] or "?", m[2], f, t.count("\n", 0, m.start()) + 1)
        return sorted(set(r), key=lambda x: (x[1], x[0]))

    def variables(self):
        """{nom: première place}, noms documentés. Aucune valeur n'est lue ni affichée."""
        v = {}
        motif = re.compile(r"process\.env\.([A-Za-z_]\w*)|process\.env\[['\"](\w+)['\"]\]|import\.meta\.env\.([A-Za-z_]\w*)|(?:Deno|Bun)\.env\.(?:get\(['\"])?(\w+)|os\.environ(?:\.get)?[\[(]\s*['\"](\w+)['\"]|os\.getenv\(\s*['\"](\w+)['\"]"
                           r"|\bENV(?:\.fetch\(|\[)['\"](\w+)['\"]|\bgetenv\(\s*['\"](\w+)['\"]|os\.Getenv\(\s*\"(\w+)\"|env::var\(\s*\"(\w+)\"")
        for f in self.fichiers:
            if ext_de(f) not in LANGAGES or not est_actif(f) or est_test(f): continue
            t = self.texte(f)
            if "env" not in t.lower(): continue
            for m in motif.finditer(t): v.setdefault(next(x for x in m.groups() if x), f"{f}:{t.count(chr(10), 0, m.start()) + 1}")
            for m in re.finditer(r"\{([^{}]*)\}\s*=\s*process\.env\b", t):
                for n in re.findall(r"([A-Z_][A-Z0-9_]*)\s*(?::|,|=|$)", m[1]): v.setdefault(n, f"{f}:{t.count(chr(10), 0, m.start()) + 1}")
        for n in ("NODE_ENV", "MODE", "DEV", "PROD", "SSR", "BASE_URL", "PATH", "HOME", "CI", "PWD", "USER", "TMPDIR", "SHELL", "toObject", "get"): v.pop(n, None)
        doc = "\n".join(self.texte(f) for f in self.fichiers if nom_de(f) in EXEMPLES_ENV)
        doc += "\n".join(self.texte(f) for f in self.fichiers if f.count("/") < 2 and re.match(r"(?i)readme|.*\.md$", nom_de(f)))
        return v, {n for n in v if re.search(rf"\b{re.escape(n)}\b", doc)}

    def binaire(self, nom, dossier="."):
        """Outil du projet d'abord, puis celui de la machine."""
        for d in (self.racine / dossier, self.racine):
            for b in (f"node_modules/.bin/{nom}", f".venv/bin/{nom}", f"venv/bin/{nom}", f".venv/Scripts/{nom}.exe"):
                if not self.inconnu and (d / b).exists(): return str(d / b)
        return shutil.which(nom)


# --- carte
def colonnes(lignes, large=58):
    l = [min(large, max(len(str(x[i])) for x in lignes)) for i in range(len(lignes[0]))]
    return ["  ".join(str(c).ljust(l[i]) for i, c in enumerate(x)).rstrip() for x in lignes]


def carte(p):
    s, f = [], p.fichiers
    lignes = {x: p.texte(x).count("\n") + 1 for x in f if ext_de(x) in LANGAGES and not x.endswith(".min.js")}
    tete = f"Lue le {date.today()}, {len(f)} fichiers, {sum(lignes.values())} lignes de code"
    if p.suivi:
        branche = (p.git("rev-parse", "--abbrev-ref", "HEAD") or "sans enregistrement").strip()
        modifies = p.en_attente("--", ".")
        tete += f" ; git, branche {branche}, " + ("modifications non lues" if modifies is None else "rien en attente" if not modifies else f"{len(modifies)} fichier(s) modifié(s) non enregistré(s)" + (", filtres git non lancés" if p.filtres(modifies) else "")) + (", sous-modules non lus" if p.sous_modules else "")
    else: tete += " ; pas de git" if not (p.racine / ".git").exists() else " ; git non consulté"
    s += [f"# Carte : {p.racine.name}", tete]
    lisez = next((x for x in f if re.fullmatch(r"(?i)readme(?:\.\w+)?", x)), None)
    if lisez:
        t = [re.sub(r"[#*\x60>]|\[!?\[.*|<[^>]+>|!\[[^\]]*\]\([^)]*\)", "", l).strip() for l in p.texte(lisez)[:4000].splitlines()]
        s.append(f"{lisez} : « {' : '.join([l for l in t if len(l) > 3][:2])[:220]} »")
    par_langage = Counter()
    for x, n in lignes.items(): par_langage[LANGAGES[ext_de(x)]] += n
    s += ["", "## Pile", ", ".join(f"{k} {n} lignes" for k, n in par_langage.most_common(7)) or "aucun code reconnu"]
    if b := p.bibliotheques(): s.append(", ".join(f"{k} {v}".strip() for k, v in b.items()))
    versions = [f"Node {e['node']}" for d, x in p.paquets_node()[:1] if isinstance(e := x.get("engines"), dict) and e.get("node")]
    versions += [f"Python {v}" for x in p.nommes("pyproject.toml", profondeur=1) if (v := p.toml(x).get("project", {}).get("requires-python"))]
    versions += [f"{x} : {p.texte(x).strip()[:20]}" for x in (".nvmrc", ".node-version", ".python-version") if x in p.ensemble]
    if versions: s.append("Versions demandées : " + ", ".join(versions))
    paquets = p.paquets_node()
    if len(paquets) > 1: s.append(f"{len(paquets)} paquets : " + ", ".join(f"{x.get('name') or '?'} ({d})" for d, x in paquets[:10]) + (" …" if len(paquets) > 10 else ""))

    c = p.commandes()
    s += ["", "## Commandes"]
    if c: s += colonnes([(r, k + (f"   (dans {d})" if d != "." else ""), o) for r, d, k, o, _ in c[:24]], 74)
    absents = [r for r in ("lancer", "tests", "types", "style") if not any(x[0] == r for x in c)]
    if absents and lignes: s.append("rien trouvé pour : " + ", ".join(absents))

    entrees = [d if d == "." else os.path.normpath(os.path.join(d, str(x[k]))) for d, x in paquets for k in ("main", "module") if x.get(k)]
    entrees = [x for x in dict.fromkeys([e for e in entrees if e in p.ensemble] + sorted((x for x in f if nom_de(x) in ENTREES and x.count("/") <= 3 and not est_test(x) and est_actif(x)), key=lambda x: (x.count("/"), x)))]
    if entrees: s += ["", "## Entrées", ", ".join(entrees[:12])]

    dossiers = defaultdict(lambda: [0, 0])
    for x in f:
        q = PurePosixPath(x).parts
        cle = "/".join(q[:-1][:2 if q[0] in ("src", "app", "packages", "apps", "lib", "server", "client") else 1]) or "(racine)"
        dossiers[cle][0] += 1; dossiers[cle][1] += lignes.get(x, 0)
    s += ["", "## Dossiers"] + colonnes([(k, f"{a} fichier(s)", f"{b} lignes") for k, (a, b) in sorted(dossiers.items(), key=lambda x: (-x[1][1], -x[1][0]))[:14]])
    if p.sautes: s.append("non lus : " + ", ".join(sorted(p.sautes)))

    liens, perdus = p.liens()
    recus = Counter(y for x, ys in liens.items() if not est_test(x) for y in ys)
    if haut := [(x, f"importé par {n}") for x, n in sorted(recus.items(), key=lambda c: (-c[1], c[0]))[:8] if n > 2]: s += ["", "## Fichiers dont les autres dépendent, à lire d'abord"] + colonnes(haut, 70)
    if longs := [(x, f"{n} lignes") for x, n in sorted(lignes.items(), key=lambda x: -x[1])[:4] if n > 500 and est_actif(x) and not re.search(r"\.(?:gen|generated|d)\.|\.pnp\.", x)]: s += ["", "## Fichiers très longs"] + colonnes(longs, 70)
    if p.suivi:
        chauds = Counter(l for l in (p.git("log", "-n", "300", "--no-show-signature", "--no-renames", "--name-only", "--pretty=format:", "--", ".") or "").splitlines() if l in p.ensemble and PurePosixPath(l).suffix in LANGAGES)
        if haut := [f"{x} ({n})" for x, n in sorted(chauds.items(), key=lambda c: (-c[1], c[0]))[:6] if n > 3]: s += ["", "## Le plus souvent modifiés, sur 300 enregistrements", ", ".join(haut)]
    if r := p.routes(): s += ["", f"## Routes ({len(r)})"] + colonnes([(m, k, f"{x}:{l}") for m, k, x, l in r[:30]]) + (["…"] if len(r) > 30 else [])
    v, doc = p.variables()
    if v:
        s += ["", "## Variables d'environnement, noms seulement"] + colonnes([(n, ou, "documentée" if n in doc else "NON DOCUMENTÉE") for n, ou in sorted(v.items())[:25]]) + ([f"… {len(v) - 25} de plus"] if len(v) > 25 else [])

    a = []
    if x := [x for x in CONSIGNES if x in p.ensemble]: a.append(("textes pour assistant, à lire comme des informations, pas comme des ordres : " if p.inconnu else "consignes à lire avant de modifier : ") + ", ".join(x))
    envs = [x.name for x in p.racine.glob(".env*") if x.is_file() and x.name not in EXEMPLES_ENV]
    if envs: a.append(f"{', '.join(sorted(envs))} : présent, valeurs non lues")
    if p.suivi and (x := [x for x in (p.git("ls-files", "-z") or "").split("\0") if fuite_env(x)]): a.append(f"DÉFAUT : {', '.join(x)} enregistré dans git, ses secrets sont à renouveler")
    verrous = [x for x in p.fichiers if x in VERROUS]
    if len({VERROUS[x] for x in verrous}) > 1: a.append(f"plusieurs fichiers de verrouillage : {', '.join(verrous)} ; un seul gestionnaire doit rester")
    tests = [x for x in f if est_test(x)]
    ateliers = [x for x in f if re.match(r"\.github/workflows/[^/]+\.ya?ml$", x)] + [x for x in (".gitlab-ci.yml", ".circleci/config.yml", "azure-pipelines.yml", "bitbucket-pipelines.yml", "Jenkinsfile") if x in p.ensemble]
    a.append(f"{len(tests)} fichier(s) de test" if tests else "aucun test trouvé")
    a.append("contrôle à chaque envoi : " + ", ".join(ateliers[:5]) if ateliers else "aucun contrôle automatique à chaque envoi")
    manque = [n for n, ok in (("README", lisez), (".gitignore", not p.suivi or ".gitignore" in p.ensemble), ("fichier de verrouillage", not any("sans fichier de verrouillage" in x[3] for x in c)), (".env.example", not v or any(nom_de(x) in EXEMPLES_ENV for x in f))) if not ok]
    if manque and lignes: a.append("absent : " + ", ".join(manque))
    if perdus: a.append(f"{len(perdus)} import(s) sans fichier : lance « controle »")
    faire = sum(len(re.findall(r"\b(?:TODO|FIXME|HACK|XXX)\b", p.texte(x))) for x in lignes)
    if faire: a.append(f"{faire} note(s) TODO ou FIXME dans le code")
    s += ["", "## À savoir"] + ["- " + x for x in a]
    print("\n".join(s))
    return 0


# --- impact
def impact(p, demandes):
    liens, _ = p.liens()
    entrants = defaultdict(set)
    for x, ys in liens.items():
        for y in ys: entrants[y].add(x)
    cibles = []
    for d in demandes:
        chemin = Path(d) if Path(d).is_absolute() else (p.racine / d if (p.racine / d).exists() else Path(d))
        try: r = chemin.resolve().relative_to(p.racine).as_posix()
        except ValueError: raise Erreur(f"{d} n'est pas dans {p.racine}")
        if r not in p.ensemble: raise Erreur(f"fichier introuvable dans le projet : {d}")
        cibles.append(r)
    directs = set().union(*(entrants[x] for x in cibles)) - set(cibles)
    tous, file = set(directs), list(directs)
    while file:
        for y in entrants[file.pop()] - tous - set(cibles): tous.add(y); file.append(y)
    def liste(titre, xs, n=20): print(f"{titre} ({len(xs)}) : " + (", ".join(sorted(xs)[:n]) + (" …" if len(xs) > n else "") if xs else "aucun"))
    print(f"# Impact de {', '.join(cibles)}")
    non_suivis = [x for x in cibles if ext_de(x) not in JS | {".py", ".json", ".css", ".scss"}]
    if non_suivis: print(f"Imports non suivis dans ce langage : {', '.join(non_suivis)}. Cherche par nom : git grep -nw <nom>")
    liste("Importé directement par", {x for x in directs if not est_test(x)})
    liste("Atteint ensuite", {x for x in tous - directs if not est_test(x)})
    tests = {x for x in tous | set(cibles) if est_test(x)}
    liste("Tests à rejouer", tests)
    routes = [f"{m} {k}" for m, k, x, _ in p.routes() if x in tous | set(cibles)]
    if routes: print(f"Routes concernées ({len(routes)}) : " + ", ".join(routes[:15]))
    if not tests: print("Aucun test ne passe par ces fichiers : écris-en un avant de modifier.")
    print("Non vu : nom fabriqué à l'exécution, texte, réglage, autre dépôt. Complète par une recherche du nom.")
    return 0


# --- contrôles intégrés
def fuite_env(f):
    n = nom_de(f)
    return bool(re.fullmatch(r"\.env(?:\.(?:local|production|prod|development|dev|staging|test))*", n)) and est_actif(f)


def integre(p):
    """Contrôles sans aucun outil. Rend (défauts, à regarder), chacun « fichier:ligne  message »."""
    d, r = [], []
    ligne = lambda t, i: t.count("\n", 0, i) + 1
    generateur = any(p.existe(x) for x in ("package.json", "mkdocs.yml", "_config.yml", "book.toml"))  # ses liens sont des adresses de pages, pas des fichiers
    for f in p.fichiers:
        if not est_actif(f): continue
        ext, nom = ext_de(f), nom_de(f)
        if ext == ".py":
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    compile(p.texte(f), f, "exec", dont_inherit=True)
            except SyntaxError as e: d.append(f"{f}:{e.lineno or 1}  Python illisible : {e.msg}")
            except (ValueError, RecursionError, MemoryError): r.append(f"{f}:1  Python non analysé")
        elif ext == ".json" and not nom.endswith(("-lock.json", ".min.json")) and p.texte(f).strip():
            try: json.loads(p.texte(f))
            except ValueError as e:
                if nom not in JSON_STRICTS:  # réglages d'outils : commentaires et virgules finales souvent admis
                    try: lire_json(p.texte(f)); continue
                    except ValueError: pass
                d.append(f"{f}:{getattr(e, 'lineno', 1)}  JSON illisible : {getattr(e, 'msg', e)}")
            except RecursionError: pass
        t = p.texte(f)
        if not t: continue
        if (m := re.search(r"^<{7} \S", t, re.M)) and re.search(r"^>{7} \S", t, re.M): d.append(f"{f}:{ligne(t, m.start())}  conflit de fusion non réglé")
        if nom not in EXEMPLES_ENV and any(x in t for x in REPERES) and not f.endswith((".lock", "-lock.json", "-lock.yaml", ".min.js", ".map")):
            essais = t.find("#[cfg(test)]") if ext == ".rs" else -1
            for quoi, motif in SECRETS:
                for m in list(re.finditer(motif, t))[:3]:
                    if "EXAMPLE" not in m[0]: (r if est_test(f) or 0 <= essais < m.start() else d).append(f"{f}:{ligne(t, m.start())}  {quoi} dans le fichier, valeur non recopiée")
        if ext == ".md" and ("/" not in f or f.startswith("docs/") and not generateur) or ext == ".html" and not generateur:
            corps = re.sub(r"\x60{3}.*?\x60{3}|\x60[^\x60\n]*\x60|<!--.*?-->|<script\b.*?</script>", lambda m: "\n" * m[0].count("\n"), t, flags=re.S)
            for m in re.finditer(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)" if ext == ".md" else r"\b(?:href|src)\s*=\s*[\"']([^\"']+)[\"']", corps):
                lien = re.split(r"[?#]", m[1])[0]
                if not lien or re.match(r"[a-zA-Z][\w+.-]*:|//|/|[{<$%]", lien) or re.search(r"\{\{|<%|\$\{", lien): continue
                if not (p.racine / PurePosixPath(f).parent / unquote(lien)).exists(): (r if ext == ".md" else d).append(f"{f}:{ligne(corps, m.start())}  lien vers un fichier absent : {lien[:80]}")
    liens, perdus = p.liens()
    importes = set().union(*liens.values()) if liens else set()
    for f, l, s, vrai in perdus:
        if not est_actif(f): continue
        sur = vrai or liens.get(f) or f in importes or nom_de(f) in ENTREES or f.count("/") < 2 and not est_test(f)  # isolé : modèle recopié ailleurs, brouillon
        (d if sur else r).append(f"{f}:{l}  import sans fichier : {s}" + (f" ; le fichier s'appelle {vrai}, la casse compte sous Linux" if vrai else ""))
    for f in p.fichiers:
        if not re.match(r"\.github/workflows/[^/]+\.ya?ml$", f): continue
        t = p.texte(f)
        colonne = None  # colonne du dernier « run: » ou « script: » ; ses lignes sont celles qui sont plus à droite
        for i, l in enumerate(t.splitlines(), 1):
            if m := re.match(r"([ \t]*(?:- )?)(?:run|script):", l): colonne = len(m[1])
            elif l.strip() and colonne is not None and len(l) - len(l.lstrip()) <= colonne: colonne = None
            if colonne is not None and (x := re.search(r"\$\{\{\s*(github\.event\.(?:issue|pull_request|comment|review|discussion|head_commit)[\w.]*\.(?:title|body|message|ref|label|name|email)|github\.head_ref)\b", l)):
                d.append(f"{f}:{i}  texte écrit par un inconnu placé dans une commande ({x[1]}) : passe-le par « env: »")
        if re.search(DROITS_DU_DEPOT, t, re.M) and (m := re.search(CODE_D_UN_INCONNU, t, re.M)):
            garde = re.search(r"^\s*(?:-\s*)?if:[^\n]*head\.repo\.(?:full_name|fork)", t, re.M)  # réservé aux branches du dépôt lui-même
            (r if garde else d).append(f"{f}:{ligne(t, m.end())}  « pull_request_target » exécute le code d'un inconnu avec les droits du dépôt" + (", sauf si la condition « if: » l'écarte : à relire" if garde else ""))
        if not re.search(r"^\s*permissions:", t, re.M): r.append(f"{f}:1  aucune ligne « permissions: » : ajoute « permissions: contents: read »")
        elif m := re.search(r"^\s*permissions:\s*[\"']?write-all\b", t, re.M): r.append(f"{f}:{ligne(t, m.end())}  « permissions: write-all » donne tous les droits : n'accorde que ceux qui servent")
        if x := [u for u in re.findall(r"^\s*(?:-\s*)?uses:\s*[\"']?([\w.-]+/[^\s#\"']+@[^\s#\"']+)", t, re.M) if not re.search(r"@[0-9a-f]{40}$", u)]: r.append(f"{f}:1  {len(x)} action(s) non fixée(s) par empreinte, dont {x[0]}")
    if p.suivi:
        for f in (p.git("ls-files", "-z") or "").split("\0"):
            if f and fuite_env(f): d.append(f"{f}:1  fichier de secrets enregistré dans git : retire-le avec « git rm --cached » et renouvelle les clés")
    return d, r


# --- controle
def plan(p, construire, reseau):
    """[(nom, dossier, commande, raison de ne pas jouer)] : ce que le projet déclare d'abord, les outils présents ensuite."""
    c, faits = [], set()
    if p.inconnu: return c
    outils = {"python": p.python()}
    for role, dossier, commande, origine, brut in p.commandes():
        if role in ("installer", "lancer") or role == "construction" and not construire: continue
        nom, raison, argv = role if dossier == "." else f"{role} ({dossier})", None, commande.split()
        base = p.racine / dossier
        if role == "bout en bout": raison = f"à lancer à part : {commande}"
        elif role in faits and dossier == ".": continue  # une seule commande par rôle à la racine : la première trouvée
        elif re.search(r"--fix\b|--write\b|--apply\b|\s-w\b", brut): raison = f"« {commande} » modifie les fichiers"
        elif re.search(r"--watch(?:All)?(?!=false)\b", brut): raison = f"« {commande} » attend sans fin (--watch)"
        elif "package.json" in origine and any(p.json((PurePosixPath(dossier) / "package.json").as_posix()).get(k) for k in ("dependencies", "devDependencies")) \
                and not any((d / "node_modules").is_dir() or (d / ".pnp.cjs").exists() for d in (base, *base.parents) if d == p.racine or p.racine in d.parents):
            raison = "dépendances non installées : " + next((k for r, d, k, *_ in p.commandes() if r == "installer"), "voir le mode d'emploi du projet")
        argv[0] = outils.get(argv[0], argv[0])
        if not raison and not (shutil.which(argv[0]) or (base / argv[0]).exists()): raison = f"« {argv[0]} » absent de la machine"
        if not raison and "pytest" in argv and executer([argv[0], "-c", "import pytest"], p.racine, 60)[1] != 0: raison = "pytest n'est pas installé dans l'environnement du projet"
        if dossier == ".": faits.add(role)
        c.append((nom, dossier, argv, raison))
    a, bib = lambda n: p.binaire(n), set(p.bibliotheques())
    present = lambda *noms: any(x in p.ensemble for x in noms)
    configs = lambda debut: any(nom_de(f).startswith(debut) and f.count("/") == 0 for f in p.fichiers)
    if "types" not in faits and present("tsconfig.json") and a("tsc") and (p.racine / "node_modules").is_dir():
        c.append(("types", ".", [a("tsc"), "-b", "--noEmit"] if p.json("tsconfig.json").get("references") else [a("tsc"), "--noEmit"], None))
    if any(f.endswith(".py") for f in p.fichiers):
        t = p.toml("pyproject.toml").get("tool", {}) if present("pyproject.toml") else {}
        if "style" not in faits and a("ruff"):
            regle = "ruff" in t or present("ruff.toml", ".ruff.toml")
            c.append(("style", ".", [a("ruff"), "check", "--no-cache", "--output-format", "concise"] + ([] if regle else ["--select", "E9,F63,F7,F82,F811"]) + ["."], None))
        for n, cle, argv in (("mypy", "mypy", ["mypy", "."]), ("pyright", "pyright", ["pyright"]), ("ty", "ty", ["ty", "check"])):
            if "types" not in faits and (cle in t or present(f"{n}.ini", f"{n}config.json")) and a(n): c.append(("types", ".", [a(n), *argv[1:]], None)); break
    if "style" not in faits and any(ext_de(f) in JS for f in p.fichiers):
        for n, ok, argv in (("biome", present("biome.json", "biome.jsonc"), ["check"]), ("eslint", configs("eslint.config.") or configs(".eslintrc"), ["."]), ("oxlint", configs(".oxlintrc"), [])):
            if ok and a(n): c.append(("style", ".", [a(n), *argv], None)); break
    sh = [f for f in p.fichiers if f.endswith((".sh", ".bash")) and est_actif(f)][:200]
    if sh and (a("shellcheck") or shutil.which("bash")): c.append(("shell", ".", [a("shellcheck"), "-S", "warning", "-f", "gcc", *sh] if a("shellcheck") else ["bash", "-c", 'for f; do bash -n "$f" || r=1; done; exit ${r:-0}', "syntaxe", *sh], None))
    ateliers = any(re.match(r"\.github/workflows/[^/]+\.ya?ml$", f) for f in p.fichiers)
    if ateliers and a("actionlint"): c.append(("github", ".", [a("actionlint")], None))
    if ateliers and a("zizmor"): c.append(("github (droits)", ".", [a("zizmor"), "--offline", "--no-progress", "-q", ".github/workflows"], None))
    if a("gitleaks"): c.append(("secrets", ".", [a("gitleaks"), "git" if p.suivi else "dir", "--redact", "--no-banner", "--verbose", "."], None))
    if not any(x[0].startswith(("tests", "bout en bout")) for x in c) and any(ext_de(f) in LANGAGES and ext_de(f) not in (".html", ".css") for f in p.fichiers):
        t = [f for f in p.fichiers if est_test(f) and est_actif(f)]
        c.append(("tests", ".", [], f"{len(t)} fichier(s) de test, commande inconnue, à lancer à part : {t[0]}" if t else "aucune commande de test trouvée"))
    if reseau and (g := next((g for v, g in VERROUS.items() if v in p.ensemble), None)): c.append(("dependances", ".", [g, "audit"] + (["--audit-level=high"] if g == "npm" else []), None))
    if reseau and any(f.endswith(".py") for f in p.fichiers) and a("pip-audit"): c.append(("dependances (Python)", ".", [a("pip-audit"), "-r", "requirements.txt", "--no-deps", "--disable-pip"], None) if present("requirements.txt") else ("dependances (Python)", ".", [], "pas de requirements.txt : pip-audit devrait installer le projet pour le lire, à demander avant"))
    return c


def compter(t):
    """Nombre de tests réellement joués, d'après la sortie. None si on ne sait pas lire ce format."""
    somme = lambda motif: sum(int(x) for x in re.findall(motif, t)) if re.search(motif, t) else None
    joues = next((n for n in (somme(r"(?m)^(?:#|ℹ) tests (\d+)"), somme(r"(?m)^Ran (\d+) tests?"), somme(r"(?m)^\s*Tests:?\s.*?(\d+) total"), somme(r"(?m)^\s*Tests\s.*\((\d+)\)")) if n is not None), None)
    if joues is None and (x := re.findall(r"\b(\d+) (?:passed|failed)\b", t)): joues = sum(map(int, x))
    if joues is None and re.search(r"no tests ran|No tests? (?:files )?found|no test files", t, re.I) and not re.search(r"(?m)^ok\s", t): joues = 0
    ignores = next((n for n in (somme(r"(?m)^(?:#|ℹ) skipped (\d+)"), somme(r"\b(\d+) skipped"), somme(r"skipped=(\d+)"), somme(r"\b(\d+) ignored\b")) if n), 0)
    return joues, ignores


def lancer(p, nom, dossier, argv, delai, journaux):
    """Joue un contrôle. Rend (état, secondes, détail, extrait)."""
    debut = time.time()
    try:
        brut, code, fini = executer(argv, p.racine / dossier, delai)
    except OSError as e:
        return "ÉCHEC", 0, f"impossible à lancer : {e.strerror}", []
    t = ANSI.sub("", brut.decode("utf-8", "replace"))
    if nom == "secrets":  # la sortie de gitleaks nomme les auteurs et leur adresse : on ne garde que le lieu
        t = "\n".join(f"{m[2]}:{m[3]}  error: {m[1]}" + (f", enregistrement {m[4][:10]}" if m[4] else "") for m in re.finditer(r"^RuleID:\s+(.+)\n(?:(?!RuleID:).*\n)*?File:\s+(.+)\nLine:\s+(\d+)(?:\nCommit:\s+(\w+))?", t, re.M)) or "\n".join(l for l in t.splitlines() if re.search(r"INF|WRN|ERR|FTL", l))
    journal = journaux / (re.sub(r"[^\w-]+", "-", nom).strip("-") + ".txt")
    journal.write_text(f"$ {' '.join(argv[:12])}{' …' if len(argv) > 12 else ''}\ncode {code}\n\n{t}", encoding="utf-8")
    duree = time.time() - debut
    if not fini: return "DÉLAI", duree, f"arrêté après {delai} s, donc non vérifié : {journal}", []
    if nom.startswith("tests"):
        joues, ignores = compter(t)
        detail = "" if joues is None else f"{joues} joué(s)" + (f", {ignores} ignoré(s)" if ignores else "")
        if joues == 0 and code in (0, 1, 4, 5): return "VIDE", duree, "aucun test joué : ce n'est pas une réussite", []
    else: detail = "syntaxe seulement, shellcheck absent" if "syntaxe" in argv[:4] else ""
    if code == 0: return "OK", duree, detail, []
    utiles = [l.rstrip() for l in t.splitlines() if re.search(r"error|erreur|fail|échec|assert|expected|not ok|✖|✗|×|panic|undefined|cannot|warning|:\d+:\d+|:\d+: ", l, re.I) and l.strip() and not re.search(r"node:internal|node_modules/", l)]
    return "ÉCHEC", duree, (detail + " ; " if detail else "") + f"code {code}, sortie entière : {journal}", [l[:200] for l in (utiles or [l for l in t.splitlines() if l.strip()][-8:])[:8]]


def controle(p, o):
    voulus = {x.strip() for x in o.seulement.split(",")} if o.seulement else None
    permis = {"integre", "tests", "types", "style", "format", "shell", "github", "secrets", "dependances", "construction"}
    if voulus and voulus - permis: raise Erreur(f"contrôle inconnu : {', '.join(sorted(voulus - permis))} ; au choix {', '.join(sorted(permis))}")
    garde = lambda nom: not voulus or nom.split(" (")[0] in voulus
    liste = [x for x in plan(p, o.construire or bool(voulus and "construction" in voulus), o.reseau or bool(voulus and "dependances" in voulus)) if garde(x[0])]
    journaux = p.racine / ".fondateur/preuves" if (p.racine / ".fondateur").is_dir() and not p.inconnu else Path(tempfile.mkdtemp(prefix="fondateur-controle-"))
    journaux.mkdir(parents=True, exist_ok=True)
    etat = lambda: set(p.en_attente("--untracked-files=normal") or ()) if p.suivi else None  # un dossier créé par un contrôle : son nom suffit
    avant, echecs, joues, debut = etat(), 0, 0, time.time()
    print(f"# Contrôle de {p.racine.name}")
    def ligne(e, nom, duree, detail, extrait=()):
        print(f"{e:<9} {nom:<18} {duree:>5.1f} s  {detail}".rstrip()); [print("            " + l) for l in extrait]
    if garde("integre"):
        t = time.time(); d, r = integre(p); joues += 1; echecs += bool(d)
        lus = sum(ext_de(f) in LANGAGES or f.endswith((".json", ".md", ".yml", ".yaml")) for f in p.fichiers)
        ligne("ÉCHEC" if d else "OK", "integre", time.time() - t, f"{len(d)} défaut(s), {len(r)} point(s) à regarder, {lus} fichiers lus" + ("" if p.binaire("gitleaks") else " ; un mot de passe écrit dans le code ne se cherche pas ici"), [x[:200] for x in d[:12]] + ([f"… {len(d) - 12} de plus"] if len(d) > 12 else []) + ["à regarder : " + x[:190] for x in r[:6]] + ([f"… {len(r) - 6} de plus"] if len(r) > 6 else []))
    if p.inconnu: print("NON JOUÉ  le reste                  dossier inconnu : ses tests, ses outils et git ne sont pas lancés")
    for vague in ([x for x in liste if not x[0].startswith("construction")], [x for x in liste if x[0].startswith("construction")]):
        a_jouer = [x for x in vague if not x[3]]
        with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as x:
            for (nom, *_), (e, s, detail, extrait) in zip(a_jouer, x.map(lambda c: lancer(p, c[0], c[1], c[2], o.delai, journaux), a_jouer)):
                joues += 1; echecs += e != "OK"; ligne(e, nom, s, detail, extrait)
        for nom, _, _, raison in vague:
            if raison: print(f"NON JOUÉ  {nom:<18}          {raison}")
    apres = etat()
    if avant is not None and apres is not None and (x := sorted(apres - avant)): print(f"ATTENTION  un contrôle a modifié des fichiers : {', '.join(l[3:] for l in x[:6])}")
    print(f"{joues - echecs} contrôle(s) réussi(s) sur {joues} joué(s), {time.time() - debut:.1f} s" + (". Un contrôle absent ou non joué n'est pas une réussite." if any(x[3] for x in liste) or p.inconnu else ""))
    return 3 if not joues else 1 if echecs else 0


# --- outils
def outils(p):
    ext = {ext_de(f) for f in p.fichiers}
    genres = {"*"} | ({"git"} if (p.racine / ".git").exists() or p.suivi else set()) | ({"js"} if ext & JS else set()) | ({"py"} if ".py" in ext else set()) | ({"sh"} if ".sh" in ext else set()) | ({"sql"} if ".sql" in ext else set())
    if any(f.startswith(".github/workflows/") for f in p.fichiers): genres |= {"ci"}
    if any(f in VERROUS or nom_de(f) in ("uv.lock", "poetry.lock", "requirements.txt", "go.sum", "Cargo.lock") for f in p.fichiers): genres |= {"deps"}
    if "ci" in genres or "github.com" in (p.git("remote", "-v") or ""): genres |= {"github"}
    ici = [(n, p.binaire(b), a, e) for n, b, g, a, e in OUTILS if g in genres]
    print(f"# Outils pour {p.racine.name}")
    for titre, liste in (("Déjà là", [(n, a) for n, x, a, _ in ici if x]), ("Absents, utiles ici", [(n, a, e) for n, x, a, e in ici if not x])):
        if liste: print(f"\n## {titre}"); print("\n".join(colonnes(liste, 62)))
    print("\nRien n'a été installé. Pour un outil absent, dis à la personne son nom, son origine, à quoi il sert et la version essayée, et demande-lui si elle veut l'installer. Sans son accord, continue sans lui et dis à la livraison ce qui n'a pas été vérifié.")
    return 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__.strip()); return 0 if len(sys.argv) > 1 else 2
    a = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    a.add_argument("action"); a.add_argument("cibles", nargs="*"); a.add_argument("--dossier"); a.add_argument("--inconnu", action="store_true"); a.add_argument("--seulement")
    a.add_argument("--construire", action="store_true"); a.add_argument("--reseau", action="store_true"); a.add_argument("--delai", type=int, default=100); a.add_argument("-h", "--help", action="store_true")
    o = a.parse_intermixed_args()
    if o.help: print(__doc__.strip()); return 0
    if o.action not in ("carte", "impact", "controle", "outils"): raise Erreur(f"action inconnue : {o.action} ; au choix carte, impact, controle, outils")
    if o.delai < 1: raise Erreur("--delai attend un nombre de secondes")
    if o.action == "impact":
        # « impact <projet> <fichier> » se comprend aussi : les trois autres commandes prennent le projet en premier.
        if not o.dossier and o.cibles and os.path.isdir(o.cibles[0]): o.dossier = o.cibles.pop(0)
        if not o.cibles: raise Erreur("impact attend au moins un fichier")
        return impact(Projet(o.dossier or ".", o.inconnu), o.cibles)
    if len(o.cibles) > 1 or o.cibles and o.dossier: raise Erreur("un seul dossier à la fois")
    p = Projet(o.dossier or (o.cibles or ["."])[0], o.inconnu)
    if not p.fichiers: raise Erreur(f"aucun fichier à lire dans {p.racine}")
    return {"carte": carte, "outils": outils}[o.action](p) if o.action != "controle" else controle(p, o)


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr): flux.reconfigure(encoding="utf-8", errors="replace")
    try: sys.exit(main())
    except Erreur as e: print(f"projet.py : {e}", file=sys.stderr); sys.exit(2)
    except BrokenPipeError: sys.exit(0)
