#!/usr/bin/env python3
"""Video de fondo de STAN para FETEC 2026 (30 s, 1920x1080, sin voz, en loop).

Genera index.html + compositions/*.html. Grilla musical: 96 bpm, B = 0,625 s;
cada escena dura un número entero de beats (suma 48 = 30 s), así los cortes caen en beat.
Las capturas son reales (assets/img, 1440x763). Zonas resaltadas en % de la captura.
"""
from pathlib import Path

ROOT = Path(__file__).parent
(ROOT / "compositions").mkdir(exist_ok=True)
B = 0.625
W, H = 1920, 1080
FX, FY, FW = 700, 170, 1100          # marco de la captura
FH = round(FW * 763 / 1440)          # 583

CSS = """
#root{position:absolute;inset:0;background:#f9f9f9;font-family:Inter,sans-serif;color:#1a1c1c;overflow:hidden}
#root *{box-sizing:border-box}
.txt{position:absolute;left:120px;top:230px;width:540px}
.kick{font-size:28px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#6B0F2A}
.ttl{margin-top:18px;font-size:56px;line-height:64px;font-weight:700;letter-spacing:-0.025em;color:#1a1c1c}
.ttl em{font-style:normal;color:#6B0F2A}
.sub{margin-top:28px;font-size:30px;line-height:42px;color:#55555c}
.frame{position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 30px 70px rgba(78,5,26,.18),0 0 0 2px #e4d3d6}
.frame img{position:absolute;left:0;top:0;width:100%%;height:100%%}
.ring{position:absolute;border-radius:12px;opacity:0;box-shadow:0 0 0 4px #fff,0 0 0 9px #6B0F2A,0 0 0 4000px rgba(26,28,28,.35)}
.foot{position:absolute;left:120px;bottom:60px;font-size:28px;font-weight:600;color:#55555c;letter-spacing:.02em}
.foot b{color:#6B0F2A}
""" % (FX, FY, FW, FH)

IN = "{opacity:0,y:24},{opacity:1,y:0,duration:0.35,ease:'power3.out'}"
scenes = []  # (sid, beats)


def write(sid, beats, body, js):
    dur = beats * B
    html = f"""<template>
<style>{CSS}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {dur});
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    (ROOT / "compositions" / f"{sid}.html").write_text(html, encoding="utf-8")
    scenes.append((sid, beats))


FOOT = '<div class="foot"><b>STAN</b> · Ingeniería de Sistemas Informáticos · UNIVALLE</div>'


def shot_scene(sid, beats, kicker, title, sub, imgs, rings):
    """imgs: [(archivo, beat_de_entrada)], rings: [(x1,x2,y1,y2 en %, beat_in, beat_out)]."""
    dur = beats * B
    tags = "".join(f'<img id="{sid}-i{k}" src="assets/img/{f}.webp" alt="">' for k, (f, _) in enumerate(imgs))
    rs = ""
    js = [f"tl.fromTo('#{sid}-k',{IN},0.05);",
          f"tl.fromTo('#{sid}-t',{IN},0.15);",
          f"tl.fromTo('#{sid}-s',{IN},0.35);",
          f"tl.fromTo('#{sid}-f',{{opacity:0,x:60,scale:0.97}},{{opacity:1,x:0,scale:1,duration:0.5,ease:'power3.out'}},0.1);",
          # deriva lenta del marco (<= 2 %) para que la pantalla no quede quieta
          f"tl.to('#{sid}-f',{{scale:1.02,duration:{dur - 0.6:.3f},ease:'none'}},0.6);"]
    for k, (_, bi) in enumerate(imgs):
        js.append(f"tl.set('#{sid}-i{k}',{{opacity:{1 if k == 0 else 0}}},0);")
        if k:
            js.append(f"tl.fromTo('#{sid}-i{k}',{{opacity:0}},{{opacity:1,duration:0.35,immediateRender:false}},{bi * B - 0.04:.3f});")
    for j, (x1, x2, y1, y2, bi, bo) in enumerate(rings):
        pad = 6
        x, y = FW * x1 / 100 - pad, FH * y1 / 100 - pad
        w, h = FW * (x2 - x1) / 100 + 2 * pad, FH * (y2 - y1) / 100 + 2 * pad
        rs += f'<div class="ring" id="{sid}-r{j}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"></div>'
        js.append(f"tl.fromTo('#{sid}-r{j}',{{opacity:0}},{{opacity:1,duration:0.25,immediateRender:false}},{bi * B:.3f});")
        js.append(f"tl.fromTo('#{sid}-r{j}',{{opacity:1}},{{opacity:0,duration:0.25,immediateRender:false}},{bo * B - 0.25:.3f});")
    body = (f'<div class="txt"><div class="kick" id="{sid}-k">{kicker}</div><div class="ttl" id="{sid}-t">{title}</div>'
            f'<div class="sub" id="{sid}-s">{sub}</div></div>'
            f'<div class="frame" id="{sid}-f">{tags}{rs}</div>{FOOT}')
    write(sid, beats, body, js)


# 1 · Gancho (5 beats): el problema, en guindo
chips = [("correo_reenviado_v3.eml", 160, 640, -4), ("planilla_titulacion_FINAL.xlsx", 1180, 220, 3),
         ("enlace_tesis (2).pdf", 1260, 760, -2), ("¿ya revisaron?", 260, 250, 2)]
body = '<div style="position:absolute;inset:0;background:#6B0F2A"></div>'
body += "".join(
    f'<div id="s1-c{i}" style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg);padding:14px 22px;border-radius:12px;'
    f'background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.22);color:rgba(255,255,255,.8);font-size:28px;font-weight:600;white-space:nowrap">{t}</div>'
    for i, (t, x, y, r) in enumerate(chips))
body += ('<div id="s1-q" style="position:absolute;left:0;right:0;top:410px;text-align:center;color:#fff;font-size:92px;line-height:104px;font-weight:800;letter-spacing:-0.03em">'
         '¿En qué etapa va<br>tu proyecto de grado?</div>')
js = ["tl.fromTo('#s1-q',{scale:1.05},{scale:1,duration:0.5,ease:'power3.out'},0);"]  # visible desde el frame 0 (póster)
js += [f"tl.fromTo('#s1-c{i}',{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3,ease:'power2.out'}},{0.5 + 0.25 * i:.2f});" for i in range(4)]
js += [f"tl.to('#s1-c{i}',{{y:-24,duration:2.2,ease:'none'}},{0.8 + 0.25 * i:.2f});" for i in range(4)]
write("s1", 5, body, js)

# 2 · Revelación (5 beats): STAN
body = ('<div id="s2-w" style="position:absolute;inset:0;background:#6B0F2A"></div>'
        '<div id="s2-n" style="position:absolute;left:0;right:0;top:300px;text-align:center;font-size:230px;line-height:230px;font-weight:800;letter-spacing:-0.04em;color:#6B0F2A">STAN</div>'
        '<div id="s2-l" style="position:absolute;left:0;right:0;top:560px;text-align:center;font-size:40px;line-height:52px;font-weight:600;color:#1a1c1c">Sistema de Trazabilidad de Avance<br>y Notificación de Titulación</div>'
        '<div id="s2-u" style="position:absolute;left:0;right:0;top:720px;text-align:center;font-size:30px;font-weight:700;letter-spacing:.1em;color:#55555c">UNIVALLE · INGENIERÍA DE SISTEMAS INFORMÁTICOS</div>')
js = ["tl.fromTo('#s2-w',{xPercent:0},{xPercent:-100,duration:0.5,ease:'power3.inOut'},0);", "tl.set('#s2-w',{display:'none'},0.55);",
      "tl.fromTo('#s2-n',{opacity:0,y:40,scale:1.08},{opacity:1,y:0,scale:1,duration:0.6,ease:'power3.out'},0.25);",
      f"tl.fromTo('#s2-l',{IN},0.7);", f"tl.fromTo('#s2-u',{IN},0.95);"]
write("s2", 5, body, js)

# 3 · Proceso (6 beats): cinco etapas que se completan
st = ["Propuesta", "Anteproyecto", "Desarrollo", "Revisión", "Defensa"]
x0, gap = 260, 350
body = ('<div style="position:absolute;left:0;right:0;top:220px;text-align:center;font-size:64px;line-height:76px;font-weight:700;letter-spacing:-0.025em">'
        'De la propuesta a la defensa,<br><span style="color:#6B0F2A">en un solo flujo</span></div>')
for i, n in enumerate(st):
    cx = x0 + i * gap
    if i < 4:
        body += (f'<div style="position:absolute;left:{cx + 50}px;top:599px;width:{gap - 100}px;height:4px;background:#e4d3d6"></div>'
                 f'<div id="s3-l{i}" style="position:absolute;left:{cx + 50}px;top:599px;width:{gap - 100}px;height:4px;background:#6B0F2A;transform-origin:left;transform:scaleX(0)"></div>')
    body += (f'<div id="s3-d{i}" style="position:absolute;left:{cx - 46}px;top:555px;width:92px;height:92px;border-radius:50%;border:4px solid #e4d3d6;background:#fff;'
             f'display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:700;color:#6B0F2A">{i + 1}</div>'
             f'<div style="position:absolute;left:{cx - 140}px;width:280px;top:670px;text-align:center;font-size:30px;font-weight:700">{n}</div>')
body += FOOT
js = []
for i in range(5):
    t = 0.3 + i * 0.45
    js.append(f"tl.fromTo('#s3-d{i}',{{backgroundColor:'#ffffff',color:'#6B0F2A',borderColor:'#e4d3d6',scale:1}},"
              f"{{backgroundColor:'#6B0F2A',color:'#ffffff',borderColor:'#6B0F2A',scale:1.08,duration:0.25,ease:'power2.out'}},{t:.2f});")
    js.append(f"tl.to('#s3-d{i}',{{scale:1,duration:0.2}},{t + 0.25:.2f});")
    if i < 4:
        js.append(f"tl.fromTo('#s3-l{i}',{{scaleX:0}},{{scaleX:1,duration:0.3,ease:'power1.inOut'}},{t + 0.25:.2f});")
write("s3", 5, body, js)

# 4-7 · Pantallas reales
shot_scene("s4", 6, "Propuesta de tema", "El estudiante propone,<br><em>el docente aprueba</em>",
           "De 1 a 3 temas en 7mo; uno en 8vo.",
           [("B02b-registrar-matrices", 0), ("C06c-revisar-matrices", 3)],
           [(20, 79, 39, 72, 1, 3), (20, 56, 18.5, 22.5, 4, 6)])
shot_scene("s5", 6, "Revisión", "Observaciones<br><em>sobre el mismo PDF</em>",
           "Tutor y tribunales marcan; el estudiante corrige y lo vuelven a revisar.",
           [("C01-visor-revisor", 0)],
           [(58, 71, 25, 36, 1, 3), (7, 37, 19, 87, 3.5, 6)])
shot_scene("s6", 6, "Cronograma", "Recordatorios<br><em>antes de cada entrega</em>",
           "Avisos automáticos un día antes, seis horas antes y al vencer.",
           [("D01c-cronograma-gantt", 0)],
           [(20.6, 77, 31, 87, 1, 3.5), (78, 96, 30, 98, 3.5, 6)])
shot_scene("s7", 5, "Dirección", "Todos los proyectos<br><em>de un vistazo</em>",
           "Asignación de tutor y tribunales, estados y alertas por proyecto.",
           [("D03b-estudiantes-kanban", 0)],
           [(20.6, 96, 36, 84, 1, 5)])

# 8 · Resultados (5 beats)
kp = [("7mo A y 8vo C", "prueba base con estudiantes reales"), ("7 roles", "cada uno ve lo que le corresponde"),
      ("376", "pruebas automáticas sin fallos"), ("Beta 1.6", "en producción · stan.isilp.com")]
body = ('<div class="kick" style="position:absolute;left:0;right:0;text-align:center;top:180px">Resultados preliminares</div>'
        '<div style="position:absolute;left:0;right:0;top:240px;text-align:center;font-size:64px;line-height:76px;font-weight:700;letter-spacing:-0.025em">'
        'Probado con estudiantes<br><span style="color:#6B0F2A">de 7mo y 8vo semestre</span></div>')
for i, (v, d) in enumerate(kp):
    x = 150 + i * 415
    body += (f'<div id="s8-k{i}" style="position:absolute;left:{x}px;top:520px;width:380px;height:240px;border-radius:20px;background:#fff;'
             f'box-shadow:0 20px 50px rgba(78,5,26,.12),0 0 0 2px #e4d3d6;padding:34px 30px">'
             f'<div style="font-size:{58 if len(v) < 9 else 46}px;line-height:70px;font-weight:800;letter-spacing:-0.03em;color:#6B0F2A">{v}</div>'
             f'<div style="font-size:28px;line-height:36px;color:#55555c;margin-top:14px">{d}</div></div>')
body += FOOT
js = [f"tl.fromTo('#s8-k{i}',{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.35,ease:'power3.out'}},{0.2 + i * 0.3:.2f});" for i in range(4)]
write("s8", 5, body, js)

# 9 · Cierre (4 beats): vuelve al guindo para cerrar el loop con el gancho
body = ('<div id="s9-w" style="position:absolute;inset:0;background:#6B0F2A"></div>'
        '<div id="s9-n" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:200px;line-height:200px;font-weight:800;letter-spacing:-0.04em;color:#fff">STAN</div>'
        '<div id="s9-u" style="position:absolute;left:0;right:0;top:570px;text-align:center;font-size:40px;font-weight:600;color:#ffd9df">stan.isilp.com</div>'
        '<div id="s9-f" style="position:absolute;left:0;right:0;top:700px;text-align:center;font-size:30px;font-weight:700;letter-spacing:.12em;color:rgba(255,255,255,.8)">FERIA TECNOLÓGICA FETEC 2026</div>')
js = ["tl.fromTo('#s9-w',{xPercent:100},{xPercent:0,duration:0.45,ease:'power3.inOut'},0);",
      "tl.fromTo('#s9-n',{opacity:0,scale:0.94},{opacity:1,scale:1,duration:0.45,ease:'power3.out'},0.35);",
      f"tl.fromTo('#s9-u',{IN},0.6);", f"tl.fromTo('#s9-f',{IN},0.8);"]
write("s9", 5, body, js)

# index.html
assert sum(b for _, b in scenes) == 48, sum(b for _, b in scenes)
TOTAL = 48 * B
t, hosts = 0.0, []
for sid, beats in scenes:
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t:.3f}" '
                 f'data-duration="{beats * B:.3f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
    t += beats * B
index = f"""<!doctype html>
<html lang="es" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #f9f9f9; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="music" src="assets/audio/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
(ROOT / "index.html").write_text(index, encoding="utf-8")
print("ok", TOTAL, [(s, b * B) for s, b in scenes])
