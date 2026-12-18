# Учёт успеваемости студентов (DevOps, тема № 8)

Сквозной учебный проект команды группы 241-372 (Кодзаев Н. П., Парамонычева А. В., Палехова М. А.) по дисциплине «Методология и практики DevOps».

## Быстрый старт
```bash
make setup
cp .env.example .env
make migrate
make run
```
После запуска доступны:
- Веб-интерфейс: `http://127.0.0.1:8000/`
- Документация Swagger UI: `http://127.0.0.1:8000/docs`
- Проверка состояния: `http://127.0.0.1:8000/health`

## Обязательные команды проверки
```bash
make quality          # ruff check, ruff format --check, bandit
make test             # pytest с покрытием >= 40% и XML-отчётами
make verify           # полный локальный контур (включая pip-audit и мутационный тест)
make backup FILE=artifacts/backup.db
make restore FILE=artifacts/backup.db
make container-check  # проверка Compose, UID 10001, limits, health, Trivy
```

## Документация проекта
- Техническое задание (ГОСТ 34.602-89): `docs/TECHNICAL_SPEC.md`
- Описание HTTP API: `docs/API.md`
- Схема базы данных: `docs/SCHEMA.md`
- Правила GitFlow и приёмки: `docs/GIT_PROCESS.md`
- Эксплуатация и диагностика: `docs/OPERATIONS.md`
- Сводка лабораторных работ № 1-8: `docs/LABS_STATUS.md`
