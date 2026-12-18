# Сводка лабораторных работ (тема № 8: «Учёт успеваемости студентов»)

Команда группы 241-372: Кодзаев Н. П., Парамонычева А. В., Палехова М. А.
Репозиторий: `https://github.com/kolloko2/student-grades-devops`

| Работа | Реализация и проверяемый результат | Артефакты |
|---|---|---|
| ЛР 1 | HTTP API, встроенный веб-интерфейс (`/`), авторизация (Bearer), 5 сущностей, правила выставления оценок, JSON-логирование, ТЗ по ГОСТ 34.602-89, GitFlow, разрешение конфликта, тег `v0.1.0` | `docs/TECHNICAL_SPEC.md`, `reports/LR1_Kodzaev_241_372.docx` |
| ЛР 2 | Две Debian 12 VM без GUI, статическая сеть, SSH по ключам, PostgreSQL 15 с ограниченной ролью `grades`, systemd-служба `grades.service`, iptables firewall, перезагрузка и SIGKILL | `docs/screenshots/lab2/`, `reports/LR2_Kodzaev_241_372.docx` |
| ЛР 3 | Makefile, Ruff, Bandit, 9 pytest-тестов (покрытие 96,46%), 4 миграции Alembic (001-004), pip-audit, мутационный тест, PostgreSQL backup/delete/restore (1 -> 0 -> 1) | `docs/screenshots/lab3/`, `reports/LR3_Kodzaev_241_372.docx` |
| ЛР 4 | Dockerfile (UID 10001, pinned Trixie), Compose (приватная БД, volume, limits, healthcheck), `make container-check` + Trivy, пересоздание, SIGTERM=0, восстановление в новый volume, 2 реплики за Nginx + failover | `docs/screenshots/lab4/`, `reports/LR4_Kodzaev_241_372.docx` |
| ЛР 5 | GitHub Actions CI (`verify`, `containers`, `secrets`, `publish`, Run `50302325161`), CODEOWNERS и защита `main`, демонстрация отказа дефектного PR (`demo/ci-rejection`, Run `50302356776`) и защиты тестов (`demo/acceptance-tampering`, Run `50302371180`) | `docs/screenshots/lab5/`, `reports/LR5_Kodzaev_241_372.docx` |
| ЛР 6 | Self-hosted runner, отдельный deployer, локальный registry `127.0.0.1:5000`, автодеплой `v0.1.0`/`v0.1.1` (Run `50302765579`/`50305155335`), проверка `/version` и сценария оценок, 6 негативных проверок и ручной откат (Run `50305553842`) | `docs/screenshots/lab6/`, `reports/LR6_Kodzaev_241_372.docx` |
| ЛР 7 | Ansible playbook (2 окружения staging/production), повторный прогон (`changed=0`), устранение ручного drift, workflow `infrastructure.yml` (Run `50306288482`) | `docs/screenshots/lab7/`, `reports/LR7_Kodzaev_241_372.docx` |
| ЛР 8 | JSON-логи без секретов, `X-Request-ID`, метрики `grades_*` + `grades_academic_debts`, Prometheus + alerts + Grafana + node-exporter, инцидент отказа БД, диагностика и регрессионный тест | `docs/screenshots/lab8/`, `reports/LR8_Kodzaev_241_372.docx` |
