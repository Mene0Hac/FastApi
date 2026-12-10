CREATE SCHEMA IF NOT EXISTS todo_part6;

CREATE TABLE IF NOT EXISTS todo_part6.users (
    id              SERIAL PRIMARY KEY,
    nickname        VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role            VARCHAR(10)  NOT NULL DEFAULT 'user',
    CONSTRAINT ck_users_role CHECK (role IN ('user', 'admin'))
);

CREATE UNIQUE INDEX IF NOT EXISTS ix_users_nickname
    ON todo_part6.users (nickname);
CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email
    ON todo_part6.users (email);

CREATE TABLE IF NOT EXISTS todo_part6.tasks (
    id           SERIAL PRIMARY KEY,
    title        VARCHAR(256) NOT NULL,
    description  TEXT,
    is_important BOOLEAN NOT NULL DEFAULT FALSE,
    deadline_at  DATE,
    is_urgent    BOOLEAN NOT NULL DEFAULT FALSE,
    quadrant     VARCHAR(2) NOT NULL DEFAULT 'Q4',
    completed    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    user_id      INTEGER NOT NULL,
    CONSTRAINT ck_tasks_quadrant CHECK (quadrant IN ('Q1', 'Q2', 'Q3', 'Q4')),
    CONSTRAINT fk_tasks_user_id_users
        FOREIGN KEY (user_id) REFERENCES todo_part6.users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS ix_tasks_deadline_at
    ON todo_part6.tasks (deadline_at);
CREATE INDEX IF NOT EXISTS ix_tasks_user_id
    ON todo_part6.tasks (user_id);
CREATE INDEX IF NOT EXISTS ix_tasks_completed_deadline
    ON todo_part6.tasks (completed, deadline_at);
CREATE INDEX IF NOT EXISTS ix_tasks_quadrant
    ON todo_part6.tasks (quadrant);
