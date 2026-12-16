# Лабораторная работа № 3. HA Postgres Cluster

[Отчёт](lab03.pdf) · [SQL-запросы](queries.sql) · [Статистика HAProxy](http://127.0.0.1:7001/)

## Первый запуск

Нужны Docker Compose v2 и `psql`. Выполните команды из папки `lab03`.

```sh
cp -n env.example .env
docker compose build pg1 haproxy
docker compose up -d --wait pg1
docker compose up -d --wait pg2
docker compose up -d --wait haproxy
docker compose ps
```

## Подключение

В новой вкладке терминала задайте параметры подключения и проверьте имя лидера.

```sh
source .env
export PGHOST=127.0.0.1 PGUSER=postgres PGDATABASE=postgres PGPASSWORD="$PG_ADMIN_PASSWORD"
psql -p 15432 -c "SHOW lab.node;"
```

| Лидер через HAProxy | Узел `pg1` | Узел `pg2` |
|---|---|---|
| `psql -p 15432` | `psql -p 5433` | `psql -p 5434` |

## Проверка на новом стенде

Выполняйте блоки `queries.sql` по отдельности. Если первым лидером стал `pg2`, поменяйте имена узлов в примере.

1. Проверьте роли (блок 1). Создайте таблицу на лидере (2), проверьте чтение и отказ в записи на реплике (3). На лидере дождитесь `streaming` и `sync` (4).
2. В терминале остановите лидера командой `docker compose stop pg1`. Проверьте журналы через `docker compose logs --tail 20 pg2 haproxy`. Подключитесь к новому лидеру через HAProxy и добавьте строку (5).
3. Верните узел командой `docker compose start pg1`. Проверьте новую строку на `pg1` (6) и сравните контрольные суммы на обоих узлах (7).

Для повторного запуска используйте `docker compose stop` и `docker compose start`. Сохраните `.env`. Если таблица уже заполнена, достаточно блоков 1 и 7.
