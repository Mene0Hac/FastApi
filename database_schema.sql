CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(256) NOT NULL,
    description TEXT,
    is_important BOOLEAN NOT NULL DEFAULT FALSE,
    is_urgent BOOLEAN NOT NULL DEFAULT FALSE,
    quadrant VARCHAR(2) NOT NULL
        CHECK (quadrant IN ('Q1', 'Q2', 'Q3', 'Q4')),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

INSERT INTO tasks (
    title, description, is_important, is_urgent, quadrant, completed, completed_at
)
SELECT v.title, v.description, v.is_important, v.is_urgent,
       v.quadrant, v.completed, v.completed_at
FROM (VALUES
    ('Сдать проект по FastAPI', 'Завершить разработку API и написать документацию', TRUE, TRUE, 'Q1', FALSE, NULL::timestamptz),
    ('Изучить SQLAlchemy', 'Прочитать документацию и попробовать примеры', TRUE, FALSE, 'Q2', FALSE, NULL::timestamptz),
    ('Сходить на лекцию', NULL, FALSE, TRUE, 'Q3', FALSE, NULL::timestamptz),
    ('Посмотреть сериал', 'Новый сезон любимого сериала', FALSE, FALSE, 'Q4', TRUE, NOW()),
    ('Подготовить презентацию', 'Собрать материалы для защиты проекта', TRUE, TRUE, 'Q1', FALSE, NULL::timestamptz),
    ('Повторить SQL', 'Практика SELECT, JOIN и GROUP BY', TRUE, FALSE, 'Q2', FALSE, NULL::timestamptz),
    ('Разобрать почту', 'Ответить на сообщения одногруппников', FALSE, TRUE, 'Q3', FALSE, NULL::timestamptz),
    ('Посмотреть фильм', 'Отдых после выполнения учебных задач', FALSE, FALSE, 'Q4', FALSE, NULL::timestamptz)
) AS v(title, description, is_important, is_urgent, quadrant, completed, completed_at)
WHERE NOT EXISTS (
    SELECT 1 FROM tasks existing WHERE existing.title = v.title
);
