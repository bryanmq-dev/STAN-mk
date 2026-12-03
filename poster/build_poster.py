"""Genera el póster FETEC de STAN (A1 de feria, 55 x 77 cm) sobre la plantilla oficial.

Uso: python3 build_poster.py <plantilla.docx> <salida.docx>
Reutiliza estilos y logos de la plantilla; reescribe document.xml con el tamaño A1.
"""
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
DIAG = HERE.parent / "diagramas"
IMGS = {  # rId -> (ruta, nombre en media)
    "rIdArq": (DIAG / "arquitectura-stan-lienzo.png", "arquitectura.png"),
    "rIdFlujo": (DIAG / "flujo-titulacion-lienzo.png", "flujo.png"),
    "rIdVisor": (HERE / "img" / "visor-observaciones.png", "visor.png"),
    "rIdDash": (HERE / "img" / "B01-dashboard-estudiante.png", "dash.png"),
    "rIdMatr": (HERE / "img" / "C06c-revisar-matrices.png", "matrices.png"),
    "rIdGantt": (HERE / "img" / "D01c-cronograma-gantt.png", "gantt.png"),
}
CAPTURAS = [  # franja "STAN en uso": capturas reales 1440x763
    ("rIdDash", "Panel del estudiante: estado, fechas y flujo de graduación"),
    ("rIdMatr", "El docente revisa las matrices de consistencia"),
    ("rIdGantt", "Cronograma con fechas de entrega y recordatorios"),
]
GUINDO, GRIS, TINTA = "6B0F2A", "55555C", "1F1F22"
EMU = 914400
# Póster A1 de feria: 55 x 77 cm. K escala tipografía y espaciados respecto del diseño base.
PAGE_W, PAGE_H, MARGIN = 31181, 43654, 1134  # twips (55 cm, 77 cm, 2 cm)
USABLE = PAGE_W - 2 * MARGIN
K = 2.5

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')


def run(text, size=17, bold=False, color=TINTA, font="Calibri", italic=False):
    rpr = (f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
           + ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "")
           + f'<w:color w:val="{color}"/><w:sz w:val="{round(size * K)}"/><w:szCs w:val="{round(size * K)}"/>')
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(runs, align="both", before=0, after=40, bullet=False, line=252, tabs=()):
    before, after = round(before * K), round(after * K)
    ind = f'<w:ind w:left="{round(200 * K)}" w:hanging="{round(160 * K)}"/>' if bullet else ""
    if bullet:
        runs = run("▪ ", color=GUINDO, size=15) + runs
    tab_xml = "".join(f'<w:tab w:val="left" w:pos="{t}"/>' for t in tabs)
    tab_xml = f"<w:tabs>{tab_xml}</w:tabs>" if tabs else ""
    return (f'<w:p><w:pPr><w:spacing w:before="{before}" w:after="{after}" w:line="{line}" '
            f'w:lineRule="auto"/>{ind}{tab_xml}<w:jc w:val="{align}"/></w:pPr>{runs}</w:p>')


_pic_id = [100]


def image(rid, width_in, ratio):
    """Imagen en línea; ratio = alto/ancho."""
    _pic_id[0] += 1
    n = _pic_id[0]
    cx, cy = int(width_in * EMU), int(width_in * ratio * EMU)
    return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{n}" name="img{n}"/>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="img{n}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')


def cell(content, span=1, pct=None, fill=None, valign="top"):
    tcpr = f'<w:tcW w:w="{pct or 1250 * span}" w:type="pct"/>'
    if span > 1:
        tcpr += f'<w:gridSpan w:val="{span}"/>'
    if fill:
        tcpr += f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
    tcpr += f'<w:vAlign w:val="{valign}"/>'
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{content}</w:tc>"


def row(*cells, height=None):
    trpr = f'<w:trPr><w:trHeight w:val="{height}"/></w:trPr>' if height else ""
    return f"<w:tr>{trpr}{''.join(cells)}</w:tr>"


def header(text, span):
    return cell(para(run(text, 22, True, "FFFFFF", "Calibri"), "center", 30, 30), span, fill=GUINDO, valign="center")


def sub(text):
    return para(run(text, 19, True, GUINDO, "Calibri"), "left", 60, 30)


def logo(rid, size_in, name):
    cx = int(size_in * EMU)
    return para(
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cx}"/>'
        f'<wp:docPr id="{90 + len(name)}" name="{name}"/><a:graphic><a:graphicData '
        f'uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr>'
        f'<pic:cNvPr id="{90 + len(name)}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
        f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>'
        f'<a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cx}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
        f'</a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>',
        "center", 0, 0)


RESUMEN = (
    "En la Carrera de Ingeniería de Sistemas Informáticos de UNIVALLE la titulación se gestionaba con "
    "correos, planillas y enlaces dispersos: el estudiante no sabía en qué estado estaba su proyecto, los "
    "revisores perdían el hilo de sus observaciones y la Dirección no tenía una vista de conjunto. STAN es "
    "una plataforma web que digitaliza el proceso completo, de la propuesta de tema a la defensa. El "
    "estudiante registra su matriz de consistencia (de uno a tres temas en 7mo, uno en 8vo); al aprobarse, "
    "el sistema habilita el proyecto y Dirección asigna un tutor y hasta dos tribunales. Cada versión del "
    "documento se revisa con observaciones marcadas sobre el propio PDF, que el estudiante subsana y el "
    "revisor aprueba. Las tareas, los formularios F1-F4 y el cronograma avisan solos de los vencimientos, "
    "y las defensas interna y externa cierran el proyecto. Siete roles —estudiante, docente, tutor, "
    "tribunal, Director, DTC y Comité de Evaluación— ven solo lo que les corresponde, con una guía "
    "interactiva en cada pantalla. STAN se aplicó como prueba base con los paralelos 7mo A y 8vo C."
)

METODOS = [
    ("Scrum", " en sprints de dos semanas (sprints 1 a 7, septiembre a diciembre de 2026), con historias de usuario y criterios de aceptación."),
    ("Validación continua", " con estudiantes, tutores y docentes reales: lo observado en cada sprint entra al siguiente."),
    ("Pruebas automáticas", " por historia y un proceso de integración continua en cada cambio."),
]
TECNO = [
    ("Servicio de datos: ", "Python 3.14, Django 6, Django REST Framework, JWT en cookies, PostgreSQL 16."),
    ("Interfaz: ", "React 19, TypeScript, TanStack Start, Tailwind CSS v4, shadcn/Radix, driver.js."),
    ("Calidad y despliegue: ", "Ruff, ESLint, SonarQube, Trivy, Docker, GitHub Actions, GHCR y Coolify."),
]
RESULTADOS = [
    ("Prueba base en 7mo A y 8vo C: ", "estudiantes, docentes, tutores y tribunales usaron el flujo real de propuesta, revisión y observación sobre el PDF."),
    ("Mejora con el uso: ", "lo detectado en la prueba (p. ej., observar la matriz por tutor y tribunal) se corrigió en los sprints siguientes."),
    ("STAN Beta 1.6.0 ", "en producción en stan.isilp.com, con 7 roles y los módulos de los sprints 1 a 7."),
    ("376 pruebas automáticas sin fallos ", "(333 del servicio de datos y 43 de la interfaz, 13-nov-2026)."),
    ("Seguridad: ", "sesión en cookies HttpOnly, límite de intentos, protección SSRF y sin archivos de tesis: solo enlaces."),
]


def bullets(items, size=16):
    return "".join(para(run(b, size, True, TINTA) + run(t, size), bullet=True, after=30) for b, t in items)


def build(tpl, out):
    arq_w, flujo_w, visor_w = 11.2, 7.4, 5.4
    body = []
    body.append(row(
        cell(logo("rId4", 2.6, "logo-univalle"), pct=1100, valign="center"),
        cell(para(run("STAN", 56, True, GUINDO, "Calibri"), "center", 0, 0)
             + para(run("Sistema de Trazabilidad de Avance y Notificación de Titulación", 26, True, TINTA, "Calibri"), "center", 0, 40)
             + para(run("Seguimiento digital del proceso de titulación, de la propuesta de tema a la defensa", 18, False, GRIS, italic=True), "center", 0, 0),
             span=2, pct=2800, valign="center"),
        cell(logo("rId5", 2.6, "logo-carrera"), pct=1100, valign="center"),
    ))
    body.append(row(header("DESCRIPCIÓN", 4)))
    body.append(row(cell(
        para(run(RESUMEN, 17), after=60)
        + para(run("Funcionamiento del sistema: arquitectura", 19, True, GUINDO, "Calibri")
               + '<w:r><w:tab/></w:r>' + run("Flujo del proceso de titulación", 19, True, GUINDO, "Calibri"),
               "left", 60, 30, tabs=[int((arq_w + 0.6) * 1440)])
        + para(image("rIdArq", arq_w, 2440 / 5828) + run("    ") + image("rIdFlujo", flujo_w, 3130 / 5110), "left", 0, 20),
        span=4)))
    body.append(row(header("MÉTODOS Y HERRAMIENTAS", 2), header("RESULTADOS PRELIMINARES", 2)))
    body.append(row(
        cell(sub("Metodología de desarrollo") + bullets(METODOS)
             + sub("Tecnología utilizada") + bullets(TECNO), span=2),
        cell(bullets(RESULTADOS)
             + para(image("rIdVisor", visor_w, 763 / 1440), "center", 40, 0)
             + para(run("Revisión con observaciones sobre el PDF (captura real de STAN).", 13, False, GRIS, italic=True), "center", 10, 0),
             span=2),
    ))
    shot_w = 5.7
    # la franja va centrada: cada pie arranca donde empieza su captura
    izq = (USABLE / 1440 - 0.35 - 3 * shot_w - 0.27) / 2
    tab_pos = [round((izq + i * (shot_w + 0.135)) * 1440) for i in range(3)]
    body.append(row(header("STAN EN USO", 4)))
    body.append(row(cell(
        para("".join(image(rid, shot_w, 763 / 1440) + (run("  ") if i < 2 else "") for i, (rid, _) in enumerate(CAPTURAS)), "center", 40, 10)
        + para("".join(('<w:r><w:tab/></w:r>' + run(c, 14, False, GRIS, italic=True)) for i, (_, c) in enumerate(CAPTURAS)),
               "left", 0, 30, tabs=tab_pos),
        span=4)))
    body.append(row(header("ASIGNATURA", 2), header("INTEGRANTES", 2)))
    body.append(row(
        cell(para(run("Nombre de la asignatura: ", 17, True) + run("Proyecto de Sistemas III", 17), "left", 40, 20)
             + para(run("Docente: ", 17, True) + run("José César Landívar Córdova", 17), "left", 0, 20)
             + para(run("Semestre: ", 17, True) + run("6to", 17), "left", 0, 40), span=2),
        cell(para(run("Mamani Quispe Bryan Iban", 17, True), "left", 40, 20)
             + para(run("Jhael Dubraska Arguedas Guerreros", 17, True), "left", 0, 20)
             + para(run("Carlos Eduardo Conde Mamani", 17, True), "left", 0, 20)
             + para(run("Eithan Li-Jhaim Aliaga Cori", 17, True), "left", 0, 20)
             + para(run("Ingeniería de Sistemas Informáticos — UNIVALLE La Paz", 15, False, GRIS), "left", 0, 20)
             + para(run("Aval: Ing. MsC. Limber Sanchez Mendoza, Director de Carrera", 15, False, GRIS), "left", 0, 40), span=2),
    ))
    body.append(row(cell(para(run("Feria Tecnológica FETEC 2026", 22, True, "FFFFFF", "Calibri"), "center", 40, 40),
                         span=4, fill=GUINDO, valign="center")))

    borders = "".join(f'<w:{s} w:val="single" w:sz="12" w:space="0" w:color="BFBFC6"/>'
                      for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    tbl = (f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>{borders}</w:tblBorders>'
           f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="{round(40 * K)}" w:type="dxa"/><w:left w:w="{round(100 * K)}" w:type="dxa"/>'
           f'<w:bottom w:w="{round(40 * K)}" w:type="dxa"/><w:right w:w="{round(100 * K)}" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{round(USABLE * c / 10800)}"/>' for c in (2376, 3024, 3024, 2376)) + '</w:tblGrid>'
           + "".join(body) + "</w:tbl>")
    sect = (f'<w:sectPr><w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/><w:pgMar w:top="{MARGIN}" w:right="{MARGIN}" '
            f'w:bottom="{MARGIN}" w:left="{MARGIN}" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>')
    doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>{tbl}'
           f'<w:p><w:pPr><w:spacing w:after="0" w:line="20" w:lineRule="exact"/></w:pPr></w:p>{sect}</w:body></w:document>')

    zin = zipfile.ZipFile(tpl)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = doc.encode()
            elif item.filename == "word/_rels/document.xml.rels":
                rels = "".join(
                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>'
                    for rid, (_, name) in IMGS.items())
                data = data.decode().replace("</Relationships>", rels + "</Relationships>").encode()
            z.writestr(item, data)
        for _, (src, name) in IMGS.items():
            z.write(src, f"word/media/{name}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
