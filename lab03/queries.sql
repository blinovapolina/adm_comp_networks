-- 1. Роль узла. Выполнить на pg1, pg2 и через HAProxy.
SELECT current_setting('lab.node') AS node, pg_is_in_recovery() AS replica;
SHOW transaction_read_only;

-- 2. Создать таблицу и добавить показания на лидере.
CREATE TABLE readings (
    id int PRIMARY KEY,
    sensor text NOT NULL,
    value_c numeric(4,1) NOT NULL
);
INSERT INTO readings VALUES (1,'rack-a',21.4), (2,'rack-b',22.1), (3,'rack-c',20.8);
SELECT * FROM readings ORDER BY id;

-- 3. На реплике проверить чтение и получить отказ при записи.
SELECT * FROM readings ORDER BY id;
INSERT INTO readings VALUES (9,'test',19);

-- 4. На лидере проверить синхронную репликацию до и после опыта.
SELECT application_name, state, sync_state,
       pg_wal_lsn_diff(sent_lsn, replay_lsn) AS lag_bytes
FROM pg_stat_replication;

-- 5. После остановки лидера подключиться через HAProxy.
SELECT current_setting('lab.node') AS node, pg_is_in_recovery() AS replica;
INSERT INTO readings VALUES (4,'rack-d',23.6);
SELECT * FROM readings ORDER BY id;

-- 6. На вернувшемся узле проверить источник WAL и четвёртую строку.
SELECT status, sender_host, received_tli FROM pg_stat_wal_receiver;
SELECT * FROM readings ORDER BY id;

-- 7. Сравнить результаты на обоих узлах.
SELECT count(*), md5(string_agg(r::text, '|' ORDER BY id)) AS checksum
FROM readings AS r;
