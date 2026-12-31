# MultiLang Repo Skill

[![Versión en main](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fnovanoticia%2Fmultilang-repo-skill%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&prefix=v&label=main&color=blue)](https://github.com/novanoticia/multilang-repo-skill/blob/main/.claude-plugin/plugin.json)
[![Última versión publicada](https://img.shields.io/github/v/release/novanoticia/multilang-repo-skill?display_name=tag&label=release&color=green)](https://github.com/novanoticia/multilang-repo-skill/releases/latest)

Skill para Claude Code que guía a un agente para hacer multiidioma un repositorio: programas,
bibliotecas, servidores, CLI, skills, plugins, instrucciones para modelos, proyectos híbridos y
repositorios que ya usan i18next, gettext o ICU.

El agente descubre el proyecto, separa el texto para personas de los contratos de máquina, pregunta
solo lo que decide la persona, diseña en proporción al proyecto, comprueba con evidencias de nivel
declarado y publica solo lo autorizado, acción por acción.

## Instalación

Como plugin, desde este repositorio:

```
/plugin marketplace add novanoticia/multilang-repo-skill
/plugin install multilang-repo-skill@multilang-repo-skill
```

O copiando la carpeta de la skill a mano: `skills/multilang-repo-skill/` va en `~/.claude/skills/`
(para todos tus proyectos) o en `.claude/skills/` de un repositorio. Comprueba que aparece con
`/skills`.

El repositorio ofrece aparte un mod opcional para Claude Code, el
[Lector de skills](mods/skill-reader/README.md): muestra un `SKILL.md` y pide su traducción al español,
inglés, francés o chino simplificado solo cuando pulsas «Traducir», con cargo a tu uso. No hace falta para la skill ni se instala con ella:

```
/plugin install novanoticia-lector-skills@multilang-repo-skill
```

## Ejemplos

1. «Haz multiidioma este repositorio: español (referencia) e inglés. Modo guiado.»
2. «Antes de tocar nada, audita el soporte de idiomas de este repo y dime qué textos están
   hardcodeados y cuáles son contratos de máquina.» (solo análisis: no modifica nada)
3. «Añade francés y pt-BR a la app, que ya usa i18next. Modo autónomo; puedes subir la rama `i18n`
   cada vez que termines una tarea, nada más.»
4. «idioma=en Make this repository multilingual: Spanish (reference) and French. Guided mode.» (la
   skill responde en inglés).

## Idiomas

La skill está en español (idioma de referencia) y tiene traducciones al inglés (`en`), francés (`fr`), chino
mandarín simplificado (`zh-Hans`) e hindi (`hi`, `experimental`). Para pedir la respuesta en uno de ellos,
escribe p. ej. `idioma=en` o `idioma=fr` (o `lang=…`) en la primera línea de tu mensaje; la marca vale
para toda la conversación y elige el idioma de la respuesta, no los idiomas a los que se traduce tu
repositorio (eso se acuerda en la conversación). Sin marca no cambia nada respecto a 9.0.0: la skill sigue respondiendo en el
idioma en que escribes (R16) y usa los ficheros en español. Un idioma no disponible (también el chino tradicional: `zh-Hant`, `zh-TW`) da un aviso y
continúa como sin marca. Las traducciones son `borrador-ia` sin revisión humana
(estado en [skills/multilang-repo-skill/i18n/ESTADO.md](skills/multilang-repo-skill/i18n/ESTADO.md)).
Este README también está en [inglés](README.en.md). <!-- i18n:exento -->

## Qué incluye

```
skills/multilang-repo-skill/
├── SKILL.md       núcleo: activación, precedencia, permisos, seguridad, evidencia, modos, escala, módulos, flujo y cierre
├── references/    13 módulos que se leen solo si se activan
├── assets/        5 plantillas (datos y alcance, registro de sesión, inventario, escenarios, evidencias)
├── i18n/          traducciones (espejo de lo anterior: en, fr, zh-Hans, hi), glosarios y estado de las traducciones
└── scripts/       verificar_adiciones.py, validar_catalogos.py, resolver_idioma.py, comprobar_paridad.py y sus pruebas
```

Los scripts usan solo la biblioteca estándar de Python 3.8+ y nunca modifican ficheros. Para ejecutar
sus pruebas:

```
cd skills/multilang-repo-skill/scripts && python3 -B -m unittest discover -s tests
```

## Estado

Versión 9.3.0 (a fecha 2026-12-31). Lo comprobado, con su nivel (detalle de 9.0.0 y adenda de 9.1.x en
[docs/VALIDACION.md](docs/VALIDACION.md)):

- **9.0.0:** validador de skills, comprobaciones estructurales y de identificadores sin errores
  (`local`); 78 pruebas de los scripts con Python 3.14 y 3.9 y sabotaje con 32 de 32 mutantes
  detectados (`local`); activación real en Claude Code y escenarios de comportamiento simulados (17
  ejecuciones, tres versiones de la skill), calificados por agentes distintos de los que los
  ejecutaron (`plataforma`, `simulada`).
- **9.1.0:** 138 pruebas con Python 3.9, 3.10, 3.13 y 3.14 (`local`); `comprobar_paridad.py` con 38 de
  38 mutantes detectados (`local`); paridad estructural de los 18 ficheros de `i18n/en/` con sus
  originales (`local`); `claude plugin validate --strict` sin errores (`local`).
- **9.1.1:** una frase del bloque de idioma, tras un fallo de los escenarios (E-13). Segunda ronda de
  escenarios de selección de idioma: 7 PASS y 1 FAIL en 8 ejecuciones simuladas (`simulada`); el fallo, E-04,
  se corrige en la 9.1.2 (detalle en [docs/ESCENARIOS-9.1.0.md](docs/ESCENARIOS-9.1.0.md)).
- **9.1.2:** una viñeta del bloque de idioma, para que el aviso de traducción salga solo con `idioma=en`
  (E-04). Tercera ronda de escenarios: E-04 pasa 4 de 4 y las 11 ejecuciones, 11 de 11 (`simulada`); no prueba
  que el fallo intermitente esté resuelto.
- **9.1.3:** una frase que aclara que `idioma=` elige el idioma de la respuesta y no los idiomas a los que se
  traduce un repositorio. No se ha medido por escenarios (`pendiente`).
- **9.1.4:** el bloque «Idioma de la respuesta» se acorta (de 1 862 a 1 700 bytes) y su detalle pasa a una
  referencia nueva. Regresión (`simulada`, rondas 4 a 6): sin fallos reproducibles, pero E-10 cita el marcador `<!-- i18n:inicio -->` en 5 de 8 ejecuciones (8 de 8 con la 9.1.3), lo que desde el 2026-10-13 ya no cuenta como fallo y E-13 falló 1 de 6 (0 de 5 con la 9.1.3); sugiere un efecto de la 9.1.4, sin demostrarlo.
- **9.2.0:** idiomas `fr`, `zh-Hans` y `hi` (19 ficheros cada uno, `borrador-ia`; hindi `experimental`); `zh-Hant`/`zh-TW` no caen en `zh-Hans`. Regresión de la ronda 7 (`simulada`): 30 ejecuciones, 30 PASS (E-21 por equivalente, no literal), calificadas por tres evaluadores independientes (detalle en [docs/ESCENARIOS-9.2.0.md](docs/ESCENARIOS-9.2.0.md)).
- **9.2.1:** `validar_catalogos.py` deja de dar por buenos catálogos que no ha leído. 158 pruebas con Python 3.9 a 3.14
  (`local`) y con 3.8, 3.11 y 3.14 (`ci`). El texto de la skill no cambia y no se han repetido los escenarios.
- **9.3.0:** `validar_catalogos.py` detecta más errores (plurales, atributos HTML, caracteres invisibles y claves con punto)
  y se corrigen cuatro frases de las traducciones, una en francés y tres en hindi. 211 pruebas con Python 3.8, 3.11, 3.12 y
  3.13 (`local`) y con 3.8 y 3.14 (`ci`). El texto español de la skill no cambia y no se han repetido los escenarios.

Uso real (`plataforma`): a fecha 2026-12-22 constan dos proyectos, ambos con la skill instalada como plugin en
Claude Code e invocada sobre el repositorio:

- `whatsapp-ai-changelog-plugin`, 2026-10-11, invocada con la 9.1.0: PR [#1](https://github.com/novanoticia/whatsapp-ai-changelog-plugin/pull/1), [#2](https://github.com/novanoticia/whatsapp-ai-changelog-plugin/pull/2) y [#3](https://github.com/novanoticia/whatsapp-ai-changelog-plugin/pull/3),
  publicados en sus versiones 1.6.0, 1.7.0 y 1.7.1.
- `pablo-things3`, 2026-12-22, con la 9.2.0: PR [#5](https://github.com/novanoticia/pablo-things3/pull/5).

La invocación consta en los registros de esas sesiones, que no se publican; los PR muestran el resultado, pero no
demuestran por sí solos qué skill se usó. El nivel se refiere al uso de esta skill, no al resultado: esas traducciones
siguen sin revisión humana y su activación en cada plataforma no consta como probada.

Límites: no ha tenido revisión humana y su uso real se limita a esos dos proyectos; los escenarios son simulaciones con
entre una y diez ejecuciones cada uno. Las traducciones (en, fr, zh-Hans, hi) son `borrador-ia` que ninguna persona ha
revisado. La activación y los 17 escenarios de 9.0.0 se midieron con la `description` y el texto de 9.0.0:
9.1.x los cambia (`description` de 966 a 1023 caracteres y un bloque nuevo en `SKILL.md`) y no se han
repetido (`pendiente`, `plataforma`). La subida a claude.ai no se ha probado (su ayuda limita `description` a 200
caracteres y esta tiene 1023).

## Documentación

- [CHANGELOG.md](CHANGELOG.md): cambios por versión, con las excepciones aprobadas y cómo retirarlas.
- [docs/INFORME-ENTREGA.md](docs/INFORME-ENTREGA.md): resumen, estructura y uso.
- [docs/AUDITORIA.md](docs/AUDITORIA.md): auditoría de las versiones anteriores del marco (v1–v8).
- [docs/TRAZABILIDAD.md](docs/TRAZABILIDAD.md): cambios respecto a v7 y destino de cada propuesta de v8.
- [docs/VALIDACION.md](docs/VALIDACION.md): cómo se validó y con qué resultados.

Esos documentos citan `evaluacion/` y `entrega/`, carpetas del entorno de trabajo donde se hicieron
las pruebas; las herramientas y los datos brutos de evaluación no se publican aquí.

## Licencia

[MIT](LICENSE).

---

Elaborado con asistencia de IA; requiere revisión humana.
