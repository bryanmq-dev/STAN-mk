# Sitio estático de la demostración: solo se publica web/ (el resto del repo son fuentes).
FROM nginxinc/nginx-unprivileged:1.29-alpine
COPY web/ /usr/share/nginx/html/
EXPOSE 8080
