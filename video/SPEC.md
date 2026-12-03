GOAL:    Fondo de stand FETEC 2026: en 30 s, quien pasa entiende qué es STAN, cómo fluye la titulación y que ya se probó con 7mo A y 8vo C.
OUTPUT:  HyperFrames 0.9.8, 1920x1080, 30 fps, 30 s exactos, en loop (empieza y termina en guindo). Sin voz ni subtítulos: el texto en pantalla cuenta todo.
GRID:    96 bpm, B = 0,625 s; escenas en beats 5·5·5·6·6·6·5·5·5 = 48. Música sintetizada (music.py), −14 LUFS, pico −2,2 dBFS.
LOOK:    guindo #6B0F2A (fondos de gancho y cierre, acentos), lienzo #f9f9f9, tinta #1a1c1c, gris #55555c. Inter 800/700/600.
         Títulos 56–92 px; texto de lectura ≥ 28 px. Capturas reales de STAN (assets/img) en marco con sombra guindo.
MOTION:  entradas 0,35 s power3.out, sin rebotes; barrido guindo entre gancho y marca; anillo guindo sobre la zona que se explica;
         deriva del marco ≤ 2 %. Frame 0 = póster (pregunta del gancho ya visible).
SHOTS:   s1 gancho «¿En qué etapa va tu proyecto de grado?» + correos/planillas sueltos · s2 STAN + nombre completo ·
         s3 cinco etapas · s4 matriz y aprobación · s5 observaciones sobre el PDF · s6 cronograma y recordatorios ·
         s7 tablero de Dirección · s8 resultados preliminares (7mo A y 8vo C, 7 roles, 376 pruebas, Beta 1.6) · s9 cierre STAN · stan.isilp.com.
SOURCES: 376 pruebas = 333 backend + 43 interfaz (STAN-Proyecto-de-Grado.docx, ejecución del 13-nov-2026). Sin minería de procesos ni investigación.
BUILD:   python3 build.py → index.html + compositions/; python3 -P music.py 30 work/music_raw.wav + loudnorm → assets/audio/music.wav.
QA:      npx hyperframes@0.9.8 check = Check passed (0 errores, 0 avisos); snapshots en work/snaps.
