#!/bin/sh
# Genera los QR de la demostración. Uso: ./qr.sh https://tu-dominio
set -eu
base="${1:?Uso: ./qr.sh https://tu-dominio}"; base="${base%/}"
mkdir -p qr
for par in "guia|/" "grafo|/grafo.html" "video|/video.html" "poster|/media/STAN-Poster-FETEC-2026.pdf" "arquitectura|/diagramas/arquitectura-stan.html" "flujo|/diagramas/flujo-titulacion.html"; do
  nombre="${par%%|*}"; ruta="${par#*|}"
  qrencode -l H -s 24 -m 4 --foreground=6B0F2A -o "qr/$nombre.png" "$base$ruta"
  echo "qr/$nombre.png -> $base$ruta"
done
