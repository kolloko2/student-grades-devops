# Схема реляционной базы данных

Схема управляется последовательными миграциями Alembic (`migrations/versions/001` .. `004`).

## Таблицы и связи
1. `users`: `id` (PK), `username` (UNIQUE), `password_hash`, `role`, `created_at`.
2. `groups`: `id` (PK), `code` (UNIQUE), `faculty`, `admission_year`.
3. `students`: `id` (PK), `full_name`, `student_card` (UNIQUE), `group_id` (FK -> `groups.id` ON DELETE RESTRICT).
4. `disciplines`: `id` (PK), `code` (UNIQUE), `title`, `credits`.
5. `curriculum_items`: `id` (PK), `group_id` (FK -> `groups.id`), `discipline_id` (FK -> `disciplines.id`), `semester`, `control_type`, UNIQUE `(group_id, discipline_id, semester)`.
6. `grades`: `id` (PK), `student_id` (FK -> `students.id`), `curriculum_item_id` (FK -> `curriculum_items.id`), `score`, `attempt`, `graded_at`, `comment` (добавлено миграцией `004`).
