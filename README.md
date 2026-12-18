# TravelMatch — информационная система подбора корпоративных поездок

Курсовой проект по дисциплине «Базы данных» (Вариант 13).

- **Разработчики:** Чудакова Анастасия, Ильина Екатерина
- **Руководитель проекта:** В. В. Шкабура
- **СУБД:** PostgreSQL 16
- **Клиентская часть:** Python 3.11, Tkinter, `psycopg2`

## Структура проекта
- `docs/курсовая бд_4.docx` — пояснительная записка
- `sql/01_schema_ddl.sql` — таблицы, ключи, ограничения и индексы
- `sql/02_triggers_plpgsql.sql` — триггеры и функции PL/pgSQL
- `sql/03_queries_dml.sql` — 5 типов SQL-запросов
- `app/travelmatch_app.py` — клиентское приложение (АРМ тревел-менеджера)
- `diagrams/` — схемы, ER-диаграмма, IDEF0 и макет интерфейса

## Запуск
1. Создайте базу `travelmatch_db` в PostgreSQL 16.
2. Выполните по порядку `sql/01_schema_ddl.sql` и `sql/02_triggers_plpgsql.sql`.
3. Установите зависимость: `pip install -r requirements.txt`.
4. Задайте переменные окружения (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`) и запустите `python app/travelmatch_app.py`.