# Imagen del frontend - Plataforma de Objetos Perdidos
FROM nginx:1.27-alpine

# Configuración: sirve la web y hace de proxy hacia la API
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Páginas, estilos y scripts
COPY index.html publicar.html objeto.html /usr/share/nginx/html/
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js

EXPOSE 80

# Docker revisa que Nginx responda
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -q --spider http://127.0.0.1/ || exit 1
