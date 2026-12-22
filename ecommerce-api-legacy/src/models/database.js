const sqlite3 = require('sqlite3');
const { promisify } = require('node:util');

const SCHEMA = `
    PRAGMA foreign_keys = ON;
    CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT);
    CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER);
    CREATE TABLE enrollments (id INTEGER PRIMARY KEY,
        user_id INTEGER REFERENCES users ON DELETE SET NULL, course_id INTEGER REFERENCES courses);
    CREATE TABLE payments (id INTEGER PRIMARY KEY,
        enrollment_id INTEGER REFERENCES enrollments ON DELETE CASCADE, amount REAL, status TEXT);
    CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME);
`;

// Dados de demonstração. O usuário semeado não tem senha: o login não faz parte desta API.
const SEED = `
    INSERT INTO users (id, name, email, pass) VALUES (1, 'Leonan', 'leonan@fullcycle.com.br', NULL);
    INSERT INTO courses VALUES (1,'Clean Architecture',997,1),(2,'Docker',497,1);
    INSERT INTO enrollments VALUES (1,1,1);
    INSERT INTO payments VALUES (1,1,997,'PAID');
`;

async function openDatabase(filename) {
    const db = new sqlite3.Database(filename);
    const exec = promisify(db.exec.bind(db));
    const get = promisify(db.get.bind(db));
    const all = promisify(db.all.bind(db));
    function run(sql, params) {
        return new Promise((resolve, reject) => {
            db.run(sql, params, function (error) {
                if (error) reject(error);
                else resolve(this.lastID);
            });
        });
    }

    await exec(SCHEMA);
    await exec(SEED);

    // Uma única conexão SQLite: nunca intercalar uma segunda requisição dentro de uma transação.
    let tail = Promise.resolve();
    function serialize(operation) {
        const result = tail.then(operation);
        tail = result.catch(() => undefined);
        return result;
    }

    return { exec, get, all, run, serialize };
}

module.exports = { openDatabase };
