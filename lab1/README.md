# Лабораторная работа № 1. Логирование и мониторинг Nextcloud

Дисциплина «Администрирование компьютерных сетей»

[Отчёт по лабораторной работе (PDF)](report_lab1.pdf)

Развёртывание стенда выполнено через Docker Compose. Grafana Alloy передаёт журнал Nextcloud в Loki, а Zabbix опрашивает состояние сервиса. В Grafana эти данные используются в таблице логов и панели состояния.

## Запуск стенда

Откройте PowerShell в папке репозитория и выполните команды.

```powershell
if (-not (Test-Path -LiteralPath '.env')) {
    Copy-Item -LiteralPath 'env.example' -Destination '.env'
}
docker compose config --quiet
docker compose up -d
docker compose ps -a
```

| Сервис | Адрес |
| --- | --- |
| Nextcloud | http://localhost:8080 |
| Grafana | http://localhost:3000 |
| Zabbix | http://localhost:8082 |

При первичной настройке Nextcloud используется SQLite. Порядок настройки HTTP-проверки Zabbix, источников данных и двух дашбордов Grafana приведён в отчёте.
