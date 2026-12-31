# AGENTS.md

Lo que hay que saber antes de tocar nada en este repositorio. Vale para agentes de IA y para personas.

## Qué es esto

Un plugin de Claude Code con una sola skill, `multilang-repo-skill`, que guía a un agente para hacer
multiidioma un repositorio. El producto es sobre todo prosa normativa: reglas con identificador que
otro agente lee y sigue. Su único código ejecutable son cuatro scripts de apoyo y sus pruebas. Aparte,
`mods/skill-reader/` es un plugin independiente (un mod en JavaScript) con su propio manifiesto y versión.

```
.claude-plugin/plugin.json            manifiesto del plugin (nombre, versión, autor, licencia)
.claude-plugin/marketplace.json       marketplace con dos plugins: la skill (source: "./") y el mod
skills/multilang-repo-skill/SKILL.md  núcleo: se carga entero en cada invocación
skills/multilang-repo-skill/references/  módulos que el agente lee solo si se activan
skills/multilang-repo-skill/assets/      plantillas que el agente copia junto a su registro
skills/multilang-repo-skill/i18n/        traducciones espejo (en/, fr/, hi/, zh-Hans/), glosarios y ESTADO.md
skills/multilang-repo-skill/scripts/     verificar_adiciones.py, validar_catalogos.py, resolver_idioma.py,
                                      comprobar_paridad.py
skills/multilang-repo-skill/scripts/tests/  pruebas unittest de los cuatro scripts
tests/                                pruebas de las reglas de este documento (no forman parte de la skill)
mods/skill-reader/                    mod opcional «Lector de skills»; sus pruebas, en PRUEBAS.md
README.en.md, AGENTS.en.md            traducciones al inglés de estos dos documentos
CHANGELOG.md                          cambios por versión, con las excepciones aprobadas
docs/                                 auditoría, trazabilidad, validación e informe (no forman parte de la skill)
```

## Comandos

Ejecuta las pruebas sin tuberías detrás, para que el código de salida sea el de `unittest`:

```bash
cd skills/multilang-repo-skill/scripts && python3 -B -m unittest discover -s tests
```

Hoy son **211 pruebas** y salen todas en verde. Si ves menos, alguna no se está descubriendo.

Las reglas de este documento que no necesitan criterio humano (identificadores, versiones, límites, cifras) se comprueban
aparte, desde la raíz:

```bash
python3 -B -m unittest discover -s tests
```

```bash
claude plugin validate --strict .                 # manifiesto, marketplace y skill
wc -l skills/multilang-repo-skill/SKILL.md        # debe quedar por debajo de 500
```

Si tocas el mod (el CI solo ejecuta la última, la de Node):

```bash
claude plugin validate --strict ./mods/skill-reader
claude plugin test ./mods/skill-reader
node mods/skill-reader/tests/translation.node.test.mjs
```

Paridad de las traducciones: sin errores ni avisos, con la nota de IA en los dos documentos.

```bash
S=skills/multilang-repo-skill
python3 -B $S/scripts/comprobar_paridad.py --arbol $S $S/i18n/en --completo --estricto
python3 -B $S/scripts/comprobar_paridad.py --arbol $S $S/i18n/fr --completo --estricto --tolera-letras éÉ
python3 -B $S/scripts/comprobar_paridad.py --arbol $S $S/i18n/hi --completo --estricto
python3 -B $S/scripts/comprobar_paridad.py --arbol $S $S/i18n/zh-Hans --completo --estricto
python3 -B $S/scripts/comprobar_paridad.py --par README.md README.en.md --estricto --nota-ia "AI-assisted; requires human review."
python3 -B $S/scripts/comprobar_paridad.py --par AGENTS.md AGENTS.en.md --estricto --nota-ia "AI-assisted; requires human review."
```

`-B` evita que se cree `__pycache__` dentro de la skill: no debe acabar en el paquete.

## Restricciones innegociables

1. **Identificadores estables.** Las reglas se citan por identificador (R1–R20, D1–D31, P1–P15,
   T1–T7, C1–C9, S1–S6, G1–G9, M1–M7, Doc1–Doc9). No renumeres ni reutilices uno. Una regla nueva
   recibe el siguiente libre y se añade a `references/identificadores.md`; una retirada deja una
   línea que lo dice (como S5). Cada identificador se define una sola vez y todo lo citado existe.
2. **Carga progresiva.** `SKILL.md` por debajo de 500 líneas, con el núcleo (precedencia, permisos,
   seguridad, evidencia, modos) siempre en él. Las referencias cuelgan directamente de `SKILL.md`, a
   un solo nivel, y cada una aparece en su tabla de Recursos con el momento en que se lee. Única excepción: `references/idioma-de-la-respuesta.md`, que se lee desde el bloque delimitado «Idioma de la respuesta», porque el texto original de `SKILL.md` no puede cambiar fuera de ese bloque. Una
   referencia de más de 100 líneas lleva índice al principio.
3. **Frontmatter válido.** `name` igual al nombre de la carpeta, en kebab-case. `description` en
   YAML válido y como mucho de 1024 caracteres. Cuidado con «: » dentro del texto, que ya rompió el
   YAML una vez. Si cambias la descripción, vuelve a probar la activación.
4. **Scripts.** Solo biblioteca estándar de Python 3.8+. **Nunca escriben ficheros.**
   `resolver_idioma.py` es total: ninguna entrada lo hace fallar. El mensaje de la persona le llega
   desde un fichero temporal redirigido a la entrada estándar, nunca como argumento ni en un heredoc
   (un heredoc de delimitador fijo admite inyección; hay una prueba que lo demuestra).
5. **Prueba primero.** Un cambio de comportamiento en un script empieza por una prueba que falla.
   Comprueba que la prueba nueva detecta el fallo rompiendo el código a propósito antes de darla
   por buena.
6. **Coherencia antes que añadidos.** Casi todos los fallos encontrados fueron dos reglas correctas
   por separado que se contradecían (por ejemplo, cuándo parar en modo guiado y en autónomo). Antes
   de añadir una regla, busca las que tratan lo mismo y deja una sola fuente; si una referencia
   repite algo del núcleo, remite a él en vez de copiarlo con matices.
7. **Afirmaciones con nivel.** En la skill y en `docs/`, «comprobado» o «verificado» llevan su nivel
   (`estática`, `local`, `ci`, `simulada`, `plataforma`, `humana`). Nada diseñado se presenta como
   ejecutado. Si cambias algo que `docs/VALIDACION.md` mide, actualiza las cifras o marca la
   comprobación como pendiente.
8. **Nada personal ni local.** Sin rutas absolutas, nombres de usuario ni datos de quien ejecutó las
   pruebas. Las herramientas y los datos brutos de evaluación no se publican en este repositorio.
9. **Nota de IA solo donde toca.** Los documentos públicos para personas (README, CHANGELOG, notas de
   Release y las versiones `.en.md` de README y AGENTS) terminan una vez, en su idioma, con
   «Elaborado con asistencia de IA; requiere revisión humana.». Nunca en ficheros que consume una
   máquina (código, JSON, YAML).
10. **Prosa en español.** Los textos de la skill, los mensajes de los scripts y la documentación van
    en español con acentuación correcta; los nombres en el código, en ASCII. Excepción: `i18n/<idioma>/`
    (`en`, `fr`, `hi`, `zh-Hans`), `README.en.md` y `AGENTS.en.md` van en su idioma por diseño (restricción 11). Los mensajes de los
    scripts y `docs/` siguen en español.
11. **El español es la fuente; los demás idiomas son espejos.** Cada fichero de `i18n/<idioma>/` y cada `.en.md`
    empieza por `<!-- i18n fuente-sha256=… estado=… -->` con la huella de su original
    (`comprobar_paridad.py --hash FICHERO`). Si cambias un original, el comprobador marca su traducción
    como desfasada: retradúcela, o revisa que sigue siendo fiel y actualiza la huella. Identificadores,
    marcas de módulo, nombres de fichero, opciones, códigos de aviso y bloques de código no se
    traducen. Todo lo que traduce una IA es `borrador-ia` hasta que lo revise una persona identificada
    (`i18n/ESTADO.md`, `i18n/GLOSARIO.md`). Los cambios de `description` y de versión en `SKILL.md`
    se aprueban como reemplazos de `verificar_adiciones.py` frente al commit base de la versión.

## Publicar una versión

1. Sube a la vez `version` en `.claude-plugin/plugin.json` y `metadata.version` en el frontmatter de
   `SKILL.md`. Si no cambias `version`, quien ya tiene el plugin no recibe la actualización. Al cambiar
   `SKILL.md` cambia su huella: actualiza la cabecera de los cuatro `i18n/<idioma>/SKILL.md` y añade la entrada al
   `CHANGELOG.md`.
2. Pasa las pruebas de los scripts y de las reglas, `claude plugin validate --strict .` y la paridad de las traducciones.
3. Crea la Release con la etiqueta `vX.Y.Z` y adjunta `multilang-repo-skill.zip`, que contiene la
   carpeta `skills/multilang-repo-skill/` (con `i18n/`) en la raíz del ZIP, sin `__pycache__` ni
   `.DS_Store`. Comprueba el ZIP descomprimiéndolo en una carpeta vacía y pasando allí las pruebas.

---

Elaborado con asistencia de IA; requiere revisión humana.
