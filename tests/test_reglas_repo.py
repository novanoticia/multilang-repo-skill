"""Comprueba en el propio repositorio las reglas de AGENTS.md que se pueden comprobar sin criterio humano.

Uso, desde la raíz del repositorio:
    python3 -B -m unittest discover -s tests

No forma parte de la skill ni de su paquete. Solo biblioteca estándar (Python 3.8+) y git; no escribe ficheros.
"""

import ast
import json
import re
import subprocess
import sys
import unittest
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "multilang-repo-skill"
IDENTIFICADOR = r"(?:Doc|[RDPTCSGM])[0-9]+"
# Se lee desde el bloque «Idioma de la respuesta», no desde la tabla de Recursos (restricción 2).
FUERA_DE_LA_TABLA = {"idioma-de-la-respuesta.md"}


def leer(ruta):
    return ruta.read_text(encoding="utf-8")


def buscar(patron, texto):
    hallado = re.search(patron, texto, re.MULTILINE)
    if hallado is None:
        raise AssertionError("no se encuentra el patrón %r" % patron)
    return hallado.group(1)


def expandir(texto):
    """«D8–D10, D16» -> {D8, D9, D10, D16}."""
    ids = set(re.findall(r"\b%s\b" % IDENTIFICADOR, texto))
    for prefijo, desde, hasta in re.findall(r"\b(Doc|[RDPTCSGM])([0-9]+)–\1([0-9]+)\b", texto):
        ids.update(prefijo + str(n) for n in range(int(desde), int(hasta) + 1))
    return ids


def referencias():
    return sorted((SKILL / "references").glob("*.md"))


def definiciones():
    """Identificador -> ficheros (relativos a la skill) donde una línea lo define."""
    definidos = defaultdict(list)
    for ruta in [SKILL / "SKILL.md"] + referencias():
        for identificador in re.findall(r"^(?:##+ |\*\*)(%s)\b" % IDENTIFICADOR, leer(ruta), re.MULTILINE):
            definidos[identificador].append(ruta.relative_to(SKILL).as_posix())
    return definidos


def versionados():
    salida = subprocess.run(["git", "ls-files", "-z"], cwd=str(RAIZ), stdout=subprocess.PIPE, check=True).stdout
    return [nombre for nombre in salida.decode("utf-8").split("\0") if nombre]


class Identificadores(unittest.TestCase):
    """Restricción 1."""

    def test_cada_identificador_se_define_una_sola_vez(self):
        repetidos = {i: donde for i, donde in definiciones().items() if len(donde) > 1}
        self.assertEqual(repetidos, {})

    def test_el_indice_situa_cada_identificador_en_su_fichero(self):
        indice = defaultdict(set)
        tabla = leer(SKILL / "references" / "identificadores.md").split("## Cambios respecto")[0]
        for celdas in re.findall(r"^\|[^|]*\|[^|]*\|([^|]*)\|([^|]*)\|$", tabla, re.MULTILINE):
            fichero = re.match(r"\s*([\w./-]+\.md)", celdas[1])
            if fichero:
                for identificador in expandir(celdas[0]):
                    indice[identificador].add(fichero.group(1))
        self.assertEqual(dict(indice), {i: set(donde) for i, donde in definiciones().items()})

    def test_agents_enumera_los_identificadores_definidos(self):
        lista = buscar(r"citan por identificador \(([^)]*)\)", leer(RAIZ / "AGENTS.md"))
        self.assertEqual(expandir(lista), set(definiciones()))

    def test_todo_identificador_citado_existe(self):
        definidos = set(definiciones())
        rutas = [SKILL / "SKILL.md", RAIZ / "AGENTS.md", RAIZ / "README.md"]
        rutas += referencias() + sorted((SKILL / "assets").glob("*.md"))
        perdidos = {r.relative_to(RAIZ).as_posix(): sorted(expandir(leer(r)) - definidos) for r in rutas}
        self.assertEqual({ruta: ids for ruta, ids in perdidos.items() if ids}, {})


class CargaProgresiva(unittest.TestCase):
    """Restricción 2."""

    def test_skill_queda_por_debajo_de_500_lineas(self):
        self.assertLess(len(leer(SKILL / "SKILL.md").splitlines()), 500)

    def test_cada_referencia_esta_en_la_tabla_de_recursos(self):
        recursos = leer(SKILL / "SKILL.md").split("\n## Recursos\n")[1]
        enlazadas = set(re.findall(r"^\| \[[^]]*\]\(references/([^)]+)\)", recursos, re.MULTILINE))
        existentes = {p.relative_to(SKILL / "references").as_posix() for p in (SKILL / "references").rglob("*") if p.is_file()}
        self.assertEqual(enlazadas, existentes - FUERA_DE_LA_TABLA)

    def test_la_referencia_de_idioma_se_lee_desde_su_bloque(self):
        bloque = buscar(r"<!-- i18n:inicio -->([\s\S]*?)<!-- i18n:fin -->", leer(SKILL / "SKILL.md"))
        for nombre in FUERA_DE_LA_TABLA:
            self.assertIn("references/" + nombre, bloque)

    def test_las_referencias_largas_empiezan_por_un_indice(self):
        sin_indice = [r.name for r in referencias()
                      if len(leer(r).splitlines()) > 100 and "\n## Contenido\n" not in "\n".join(leer(r).splitlines()[:20])]
        self.assertEqual(sin_indice, [])


class Frontmatter(unittest.TestCase):
    """Restricción 3. No sustituye a `claude plugin validate`, que analiza el YAML."""

    def setUp(self):
        self.cabecera = buscar(r"\A---\n([\s\S]*?)\n---\n", leer(SKILL / "SKILL.md"))

    def test_el_nombre_es_el_de_la_carpeta(self):
        self.assertEqual(buscar(r"^name: (.*)$", self.cabecera), SKILL.name)
        self.assertRegex(SKILL.name, r"\A[a-z0-9]+(?:-[a-z0-9]+)*\Z")

    def test_la_descripcion_cabe_y_no_rompe_el_yaml(self):
        descripcion = buscar(r"^description: (.*)$", self.cabecera)
        self.assertLessEqual(len(descripcion), 1024)
        self.assertNotIn(": ", descripcion)
        self.assertNotIn(" #", descripcion)


class Scripts(unittest.TestCase):
    """Restricción 4, solo las dependencias."""

    @unittest.skipUnless(hasattr(sys, "stdlib_module_names"), "necesita Python 3.10 o posterior")
    def test_solo_importan_la_biblioteca_estandar(self):
        rutas = sorted((SKILL / "scripts").rglob("*.py"))
        permitidos = set(sys.stdlib_module_names) | {r.stem for r in rutas}
        ajenos = set()
        for ruta in rutas:
            for nodo in ast.walk(ast.parse(leer(ruta))):
                nombres = []
                if isinstance(nodo, ast.Import):
                    nombres = [alias.name for alias in nodo.names]
                elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
                    nombres = [nodo.module]
                ajenos.update((ruta.name, n) for n in nombres if n.split(".")[0] not in permitidos)
        self.assertEqual(ajenos, set())


class Documentos(unittest.TestCase):
    """Restricciones 8 y 9, versión publicada y cifras que se quedan viejas."""

    def test_la_version_es_la_misma_en_todas_partes(self):
        version = json.loads(leer(RAIZ / ".claude-plugin" / "plugin.json"))["version"]
        numero = r"([0-9]+\.[0-9]+\.[0-9]+)"
        self.assertEqual({
            "SKILL.md": buscar(r'^  version: "%s"$' % numero, leer(SKILL / "SKILL.md")),
            "README.md": buscar(r"^Versión %s " % numero, leer(RAIZ / "README.md")),
            "README.en.md": buscar(r"^Version %s " % numero, leer(RAIZ / "README.en.md")),
            "CHANGELOG.md": buscar(r"^## %s — " % numero, leer(RAIZ / "CHANGELOG.md")),
        }, dict.fromkeys(["SKILL.md", "README.md", "README.en.md", "CHANGELOG.md"], version))

    def test_agents_dice_cuantas_pruebas_hay(self):
        cargador = unittest.TestLoader()
        total = cargador.discover(str(SKILL / "scripts" / "tests")).countTestCases()
        self.assertEqual(cargador.errors, [])
        self.assertEqual(int(buscar(r"\*\*([0-9]+) pruebas\*\*", leer(RAIZ / "AGENTS.md"))), total)
        self.assertEqual(int(buscar(r"\*\*([0-9]+) tests\*\*", leer(RAIZ / "AGENTS.en.md"))), total)

    def test_el_readme_dice_cuantos_modulos_y_plantillas_hay(self):
        reales = (len(referencias()), len(list((SKILL / "assets").glob("*.md"))))
        for nombre in ("README.md", "README.en.md"):
            texto = leer(RAIZ / nombre)
            dichos = (int(buscar(r"references/ +([0-9]+) ", texto)), int(buscar(r"assets/ +([0-9]+) ", texto)))
            self.assertEqual(dichos, reales, nombre)

    def test_los_documentos_publicos_terminan_una_vez_con_la_nota_de_ia(self):
        es, en = "Elaborado con asistencia de IA; requiere revisión humana.", "AI-assisted; requires human review."
        for nombre, nota in (("README.md", es), ("CHANGELOG.md", es), ("README.en.md", en), ("AGENTS.en.md", en)):
            lineas = leer(RAIZ / nombre).rstrip("\n").split("\n")
            self.assertEqual((lineas[-1], lineas.count(nota)), (nota, 1), nombre)

    def test_no_hay_rutas_personales_ni_ficheros_de_sistema(self):
        personal = re.compile(rb"/(?:Users|home)/[A-Za-z0-9]|[A-Za-z]:\\+Users\\")
        nombres = versionados()
        self.assertTrue(nombres)
        self.assertEqual([n for n in nombres if re.search(r"(?:^|/)(?:__pycache__/|\.DS_Store$)|\.py[co]$", n)], [])
        con_ruta = [n for n in nombres if (RAIZ / n).is_file() and not n.endswith(".png")
                    and personal.search((RAIZ / n).read_bytes())]
        self.assertEqual(con_ruta, [])


if __name__ == "__main__":
    unittest.main()
