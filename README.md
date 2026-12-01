# ToDo API — Матрица Эйзенхауэра

Учебный REST API на FastAPI для работы со списком задач. Задачи распределяются по четырём квадрантам матрицы Эйзенхауэра, фильтруются по статусу и тексту, а отдельный endpoint возвращает статистику.

## Технологии

- Python 3.10+
- FastAPI
- Uvicorn

## Структура проекта

```text
ToDo-API-BSBO/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Установка и запуск

1. Клонируйте репозиторий и перейдите в каталог проекта:

   ```bash
   git clone https://github.com/ВАШ_ЛОГИН/ToDo-API-BSBO.git
   cd ToDo-API-BSBO
   ```

2. Создайте и активируйте виртуальное окружение.

   **Windows (PowerShell):**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **Windows (Git Bash):**

   ```bash
   python -m venv venv
   source venv/Scripts/activate
   ```

   **Linux/macOS:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

4. В `main.py` замените значение `STUDENT_NAME` на своё ФИО.

5. Запустите сервер из корневого каталога проекта:

   ```bash
   uvicorn main:app --reload
   ```

API будет доступно по адресу `http://127.0.0.1:8000`. Интерактивная документация Swagger UI: `http://127.0.0.1:8000/docs`.

## Endpoints

| Метод | URL | Назначение |
|---|---|---|
| GET | `/` | Информация об API и параметры приложения |
| GET | `/tasks` | Получить все задачи |
| GET | `/tasks/quadrant/{quadrant}` | Получить задачи квадранта Q1–Q4 |
| GET | `/tasks/stats` | Получить статистику по квадрантам и статусам |
| GET | `/tasks/status/{status}` | Получить задачи со статусом `completed` или `pending` |
| GET | `/tasks/search?q=проект` | Найти задачи по названию или описанию; минимум 2 символа |
| GET | `/tasks/{task_id}` | Получить задачу по ID |

## Примеры запросов

```text
GET http://127.0.0.1:8000/
GET http://127.0.0.1:8000/tasks
GET http://127.0.0.1:8000/tasks/quadrant/Q1
GET http://127.0.0.1:8000/tasks/stats
GET http://127.0.0.1:8000/tasks/status/completed
GET http://127.0.0.1:8000/tasks/search?q=проект
GET http://127.0.0.1:8000/tasks/1
```

## Данные и статистика

В текущей учебной версии задачи находятся в списке `tasks_db` в оперативной памяти. После перезапуска приложения исходные демонстрационные данные загружаются заново. Статистика рассчитывается на основе фактического содержимого этого списка при каждом запросе.

В проекте используется четыре демонстрационные задачи: по одной на каждый квадрант; одна задача имеет статус `completed`, три — `pending`.

## Обработка ошибок

- `400 Bad Request` — неверный квадрант или поисковый запрос короче двух символов.
- `404 Not Found` — задача с указанным ID или допустимый статус/ресурс не найден.
- `422 Unprocessable Entity` — FastAPI не смог преобразовать или проверить параметры запроса, например ID, который не является целым числом.

## Автор

Ваше ФИО
