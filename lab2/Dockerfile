FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ansible-core ca-certificates curl supervisor && rm -rf /var/lib/apt/lists/*
RUN groupadd --system caddy && useradd --system --gid caddy --home-dir /var/lib/caddy --create-home --shell /usr/sbin/nologin caddy
WORKDIR /lab
COPY caddy-program.conf /etc/supervisor/conf.d/lab.conf
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
