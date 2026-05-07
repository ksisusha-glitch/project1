DROP TABLE IF EXISTS task;

CREATE TABLE IF NOT EXISTS task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    due_date TEXT NOT NULL,
    priority INTEGER NOT NULL CHECK(priority >= 1 AND priority <= 5),
    completed INTEGER NOT NULL DEFAULT 0
);