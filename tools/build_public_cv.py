"""Publica en cv/ el CV de AI Engineer (2-dic-2026).

IMPORTANTE: desde el 2-dic-2026 este script YA NO genera el CV anónimo con ReportLab
(«Organización privada»). Ese generador viejo sigue en el historial de git. Ahora solo
COPIA el CV de AI Engineer, que es la fuente de verdad y vive fuera del repo en
  ../CV-AI-Engineer-2026-12-02/   (carpeta hermana de portafolio-web)
y deja en cv/:
  - Emilio-Fonseca-CV-AI-Engineer-ES.pdf / -EN.pdf   (rutas nuevas)
  - Emilio-Fonseca-CV-ES.pdf, -EN.pdf, -ES-modern.pdf y -EN-modern.pdf
    (rutas públicas viejas: así los enlaces antiguos reciben el CV nuevo)
  - resume.json (EN) y resume.es.json (ES)           (JSON Resume)
  - cv-ai-engineer-es.md / -en.md                    (perfil completo + FAQ de reclutadores,
    tomado del adjunto «-perfil-completo.md» que viene dentro de cada PDF)

Si se genera un CV nuevo, cambia CV_DIR o pásalo como primer argumento:
  python tools/build_public_cv.py "C:/ruta/a/CV-AI-Engineer-AAAA-MM-DD"
Las páginas cv/index.html y cv/en/index.html se editan a mano (no las toca este script).
"""
from pathlib import Path
import json
import shutil
import sys

import fitz  # PyMuPDF: lee los adjuntos incrustados en el PDF

ROOT = Path(__file__).resolve().parents[1]
CV_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / 'CV-AI-Engineer-2026-12-02'
BASE = 'CV-Emilio-Fonseca-AI-Engineer'
OUT = ROOT / 'cv'

# Destinos de cada PDF dentro de cv/
PDF_TARGETS = {
    'ES': ['Emilio-Fonseca-CV-AI-Engineer-ES.pdf', 'Emilio-Fonseca-CV-ES.pdf',
           'Emilio-Fonseca-CV-ES-modern.pdf'],   # _new.pdf se retiró el 2-dic-2026: nada lo enlazaba
    'EN': ['Emilio-Fonseca-CV-AI-Engineer-EN.pdf', 'Emilio-Fonseca-CV-EN.pdf',
           'Emilio-Fonseca-CV-EN-modern.pdf'],
}
JSON_TARGETS = {'ES': 'resume.es.json', 'EN': 'resume.json'}
MD_TARGETS = {'ES': 'cv-ai-engineer-es.md', 'EN': 'cv-ai-engineer-en.md'}
# Correcciones de traducción que trae el adjunto en inglés
MD_FIXES = {'EN': [('reconocimiento de voz · Android/TV', 'voice recognition · Android/TV')]}


def main():
    if not CV_DIR.is_dir():
        raise SystemExit(f'No encuentro la carpeta del CV: {CV_DIR}')
    for lang in ('ES', 'EN'):
        pdf = CV_DIR / f'{BASE}-{lang}.pdf'
        with fitz.open(pdf) as doc:
            if len(doc) != 1:
                raise RuntimeError(f'{pdf.name} debe ocupar una página.')
            name = f'{BASE}-{lang}-perfil-completo.md'
            if name not in doc.embfile_names():
                raise RuntimeError(f'{pdf.name} no trae el adjunto {name}.')
            md = doc.embfile_get(name).decode('utf-8')
        for target in PDF_TARGETS[lang]:
            shutil.copyfile(pdf, OUT / target)
        for old, new in MD_FIXES.get(lang, []):
            md = md.replace(old, new)
        (OUT / MD_TARGETS[lang]).write_text(md, encoding='utf-8', newline='\n')
        data = json.loads((CV_DIR / f'{BASE}-{lang}.json').read_text(encoding='utf-8'))
        (OUT / JSON_TARGETS[lang]).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('CV de AI Engineer publicado en cv/: PDFs (rutas nuevas y viejas), JSON Resume y Markdown.')


if __name__ == '__main__':
    main()
