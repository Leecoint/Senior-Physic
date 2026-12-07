CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE conversations (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE messages (
    id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')), content TEXT NOT NULL
);
CREATE TABLE notes (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '',
    strokes TEXT NOT NULL DEFAULT '[]', updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY, note_id INTEGER NOT NULL REFERENCES notes ON DELETE CASCADE,
    position INTEGER NOT NULL, text TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
);
CREATE TABLE collections (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE resources (
    id INTEGER PRIMARY KEY, collection_id INTEGER REFERENCES collections,
    title TEXT NOT NULL, asset_path TEXT NOT NULL, downloaded INTEGER NOT NULL DEFAULT 0
);
INSERT INTO settings VALUES ('language', '"en"'), ('wifi', 'true'), ('bluetooth', 'true'),
    ('battery', '100'), ('volume', '65'), ('brightness', '100'), ('network', 'null'), ('paired_device', 'null');
