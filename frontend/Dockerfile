FROM nginxinc/nginx-unprivileged:1.27-alpine

# Remove default NGINX config and apply custom reverse-proxy config
RUN rm -f /etc/nginx/conf.d/default.conf
COPY --chown=101:101 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 index.html /usr/share/nginx/html/index.html

EXPOSE 8082

CMD ["nginx", "-g", "daemon off;"]
