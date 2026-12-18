# Описание HTTP API («Учёт успеваемости студентов»)

## Служебные маршруты и веб-интерфейс
- `GET /` : встроенный HTML-интерфейс для работы с группами, студентами, дисциплинами, учебным планом, оценками и авторизацией.
- `GET /docs` : интерактивная документация Swagger UI (OpenAPI).
- `GET /health` : проверка доступности приложения и БД (`SELECT 1`), возвращает `200 OK` или `503 Service Unavailable`.
- `GET /version` : версия релиза (`APP_VERSION`) и идентификатор экземпляра (`INSTANCE_ID`).
- `GET /metrics` : метрики Prometheus (в контейнерах закрыты снаружи правилом Nginx `deny all`).

## Авторизация
- `POST /auth/register` : регистрация пользователя (`username`, `password >= 8`, `role`).
- `POST /auth/login` : выдача подписанного Bearer-токена (`access_token`).
- `GET /auth/me` : профиль текущего авторизованного пользователя (требуется `Authorization: Bearer <token>`).

## Основные сущности (операции POST требуют Bearer-токен)
- `POST /groups`, `GET /groups` : учебные группы (`code`, `faculty`, `admission_year`).
- `POST /students`, `GET /students` : студенты (`full_name`, `student_card`, `group_id`; фильтры `group_id`, `full_name`).
- `GET /students/{student_id}/summary` : сводка успеваемости студента (`total_grades`, `passed_items`, `academic_debts`, `gpa`).
- `POST /disciplines`, `GET /disciplines` : дисциплины (`code`, `title`, `credits`).
- `POST /curriculum`, `GET /curriculum` : учебные планы (`group_id`, `discipline_id`, `semester`, `control_type`; фильтры `group_id`, `semester`).
- `POST /grades`, `GET /grades` : выставление и просмотр оценок (`student_id`, `curriculum_item_id`, `score` 2..5, `comment`; фильтры `student_id`, `curriculum_item_id`, `debts_only`).
