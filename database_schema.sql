CREATE TABLE IF NOT EXISTS public.tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(256) NOT NULL,
    description TEXT,
    is_important BOOLEAN NOT NULL DEFAULT FALSE,
    deadline_at DATE NULL,
    is_urgent BOOLEAN NOT NULL DEFAULT FALSE,
    quadrant VARCHAR(2) NOT NULL DEFAULT 'Q4'
        CHECK (quadrant IN ('Q1', 'Q2', 'Q3', 'Q4')),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS ix_tasks_deadline_at ON public.tasks (deadline_at);
CREATE INDEX IF NOT EXISTS ix_tasks_completed_deadline ON public.tasks (completed, deadline_at);
CREATE INDEX IF NOT EXISTS ix_tasks_quadrant ON public.tasks (quadrant);

INSERT INTO public.tasks (
    title, description, is_important, deadline_at, is_urgent, quadrant, completed, completed_at
)
SELECT v.title, v.description, v.is_important, v.deadline_at, v.is_urgent,
       v.quadrant, v.completed, v.completed_at
FROM (VALUES
    ('Сдать проект по FastAPI', 'Завершить разработку API и написать документацию', TRUE, CURRENT_DATE + 2, TRUE, 'Q1', FALSE, NULL::timestamptz),
    ('Изучить SQLAlchemy', 'Прочитать документацию и попробовать примеры', TRUE, CURRENT_DATE + 6, FALSE, 'Q2', FALSE, NULL::timestamptz),
    ('Сходить на лекцию', NULL, FALSE, CURRENT_DATE + 1, TRUE, 'Q3', FALSE, NULL::timestamptz),
    ('Посмотреть сериал', 'Новый сезон любимого сериала', FALSE, CURRENT_DATE + 8, FALSE, 'Q4', TRUE, NOW()),
    ('Подготовить презентацию', 'Собрать материалы для защиты проекта', TRUE, CURRENT_DATE + 3, TRUE, 'Q1', FALSE, NULL::timestamptz),
    ('Повторить SQL', 'Практика SELECT, JOIN и GROUP BY', TRUE, CURRENT_DATE + 7, FALSE, 'Q2', FALSE, NULL::timestamptz),
    ('Разобрать почту', 'Ответить на сообщения одногруппников', FALSE, CURRENT_DATE + 2, TRUE, 'Q3', FALSE, NULL::timestamptz),
    ('Посмотреть фильм', 'Отдых после выполнения учебных задач', FALSE, CURRENT_DATE + 9, FALSE, 'Q4', FALSE, NULL::timestamptz),
    ('Задача без дедлайна', 'Проверка необязательной даты срока', TRUE, NULL, FALSE, 'Q2', FALSE, NULL::timestamptz)
) AS v(title, description, is_important, deadline_at, is_urgent, quadrant, completed, completed_at)
WHERE NOT EXISTS (SELECT 1 FROM public.tasks existing WHERE existing.title = v.title);
