# Правила внесения и приёмки изменений (GitFlow)

1. Ветки: `main` (релизная, защищена), `develop` (интеграционная), `feature/<issue>-<slug>` (задачи разработки), `release/vX.Y.Z` (подготовка релиза).
2. Порядок работы: задача (Issue) -> ветка `feature/*` от `develop` -> осмысленные коммиты -> локальная проверка `make verify` -> Pull Request -> CI-проверки (`verify`, `containers`, `secrets`) -> код-ревью -> слияние -> релизный PR в `main` -> тег версии (`v0.1.0` и далее).
3. Обязательные команды проверки: `make quality`, `make test`, `make verify`, для контейнерных изменений дополнительно `make container-check`.
4. Критические файлы приёмки (`.github/`, `tests/`, `Makefile`, `pyproject.toml`, `Dockerfile`, `compose*.yaml`, `infra/`, `scripts/`) защищены через `.github/CODEOWNERS` и правила защиты ветки `main`.
5. Запрещённые действия: прямой force-push в `main`, публикация секретов или `.env`, удаление тестов, отключение анализаторов и ослабление порогов покрытия ради прохождения CI.
