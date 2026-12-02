# Portafolio de Emilio Fonseca

Portafolio bilingüe (ES/EN) de Emilio Fonseca, **AI Engineer** en MN Home Center, donde diseñó y construyó **Chek**, la plataforma de ventas gamificada con IA. Se publica con GitHub Pages en https://emiliougarte65.github.io/portafolio-web/.

## Qué hay

- **Portada** (`index.html`, `en/index.html`) con el catálogo de 22 proyectos.
- **Fichas de proyecto** en `proyectos/<slug>/` y `en/projects/<slug>/`. Cada ficha explica el proyecto; no son apps en vivo. La ficha de Chek vive en `proyectos/distrito/` y `en/projects/distrito/` (se conservó esa dirección para no romper enlaces).
- **CV** en `cv/`: páginas `cv/index.html` y `cv/en/index.html` (se editan a mano), PDF de una página en ES y EN, Markdown con el perfil completo y JSON Resume.
- **Para buscadores e IA**: `llms.txt`, `llms-full.txt`, `humans.txt`, `sitemap.xml` y `robots.txt`.

## Cómo verlo en local

`python -m http.server 4173` en esta carpeta y abrir `http://localhost:4173/`.

## Cómo se actualiza el CV

El CV de AI Engineer se genera fuera del repo, en la carpeta hermana `CV-AI-Engineer-2026-12-02` (`generar_cv.py`). Después, `python tools/build_public_cv.py` lo copia a `cv/`: PDFs en las rutas nuevas (`Emilio-Fonseca-CV-AI-Engineer-ES.pdf` / `-EN.pdf`) y en las viejas (`Emilio-Fonseca-CV-ES.pdf`, `-EN.pdf`, `-ES-modern.pdf`, `-EN-modern.pdf`), `resume.json` / `resume.es.json` y `cv-ai-engineer-es.md` / `-en.md`. El archivo `.nojekyll` hace que GitHub Pages sirva los `.md` tal cual.

Reglas del contenido del CV: de Chek y de MN Home Center no se publican cifras; solo «una suma considerable en ventas», una vez por pieza. El PDF de una página va sin cifras. Los datos de los proyectos propios (Inferencia, Predictor Mundial, Dexter) son los mismos que dicen sus fichas.

## Otras herramientas

`tools/` tiene los scripts que arman las fichas y el catálogo (`build_showcase_additions.py`, `complete_original_showcases.py`, `inject_subpages_seo.py`, `check_site.py` y otros). La revisión local está documentada en `docs/`.
