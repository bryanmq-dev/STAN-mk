# STAN-mk

Material de presentación de STAN para FETEC 2026.

| Carpeta | Contenido |
|---|---|
| `web/` | **Lo que se publica**: guía interactiva, video, póster PDF, diagramas y grafo del código |
| `poster/` | Póster 55 × 77 cm y su generador (`build_poster.py`) |
| `video/` | Fuentes del video de 30 s (HyperFrames) |
| `diagramas/` | Fuentes archify de arquitectura y flujo |
| `web/grafo.html` | Grafo visual de cómo se relaciona el código (graphify) |

## Desplegar

En Coolify: aplicación desde este repositorio, *Build Pack* **Dockerfile**, puerto **8080**, y asignarle el dominio.

Prueba local: `docker build -t stan-mk . && docker run --rm -p 8080:8080 stan-mk`

## Códigos QR

Con el dominio ya asignado: `./qr.sh https://tu-dominio` (necesita `qrencode`); quedan en `qr/`.
