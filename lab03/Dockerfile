FROM postgres:15-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3-venv curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m venv /opt/patroni \
 && /opt/patroni/bin/pip install --no-cache-dir \
      'patroni[zookeeper]==4.1.0' 'psycopg2-binary==2.9.10'

ENV PATH="/opt/patroni/bin:$PATH"
COPY postgres0.yml postgres1.yml /etc/patroni/
USER postgres
STOPSIGNAL SIGTERM
ENTRYPOINT ["patroni"]
