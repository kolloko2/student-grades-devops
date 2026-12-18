# Инструкция эксплуатации, диагностики и восстановления

## Bare-metal стенд (ЛР2 и ЛР7)
- Узел приложения: `192.168.77.10` (`grades.service`, `/opt/grades`, `/etc/grades/grades.env`, порт `8000`).
- Узел БД PostgreSQL 15: `192.168.77.11` (БД `grades`, роль `grades`, порт `5432` открыт в iptables только для `192.168.77.10`).
- Проверка службы: `systemctl status grades`, `journalctl -u grades -n 50 --no-pager`, `ss -tulpn | grep 8000`.

## Контейнерный стенд, CD и мониторинг (ЛР4, ЛР6, ЛР8)
- Запуск: `docker compose --env-file /etc/grades/container.env -f compose.yaml -f compose.registry.yaml -f compose.monitoring.yaml up -d --scale app=2`.
- Релизная проверка: `python scripts/release_check.py http://127.0.0.1:8080 <sha>`.
- Диагностика инцидента:
  1. Проверить статус `/health` и заголовок `X-Request-ID`.
  2. Найти запись в JSON-логах по `request_id`: `docker compose ... logs --tail 150 app | grep <request_id>`.
  3. Проверить активные алерты Prometheus (`http://127.0.0.1:9090/api/v1/alerts`) и панель Grafana (`http://127.0.0.1:3000`).
  4. Восстановить отказавший компонент (например, `docker compose ... start db`) и подтвердить `200 OK` на `/health` и прохождение `release_check.py`.
- Откат релиза: запуск workflow `Deploy selected release` (`workflow_dispatch`) с указанием предыдущего принятого commit SHA.
