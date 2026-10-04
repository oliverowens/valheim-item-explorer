FROM caddy:alpine

# Copy custom Caddy configuration
COPY Caddyfile /etc/caddy/Caddyfile

# Copy static website files to Caddy webroot
COPY . /srv

EXPOSE 80
