const { database } = require('../config');
const sqlite3 = require('sqlite3');
const { promisify } = require('node:util');

async function createStore() {
    const db = new sqlite3.Database(database);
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

    await exec(`
        PRAGMA foreign_keys = ON;
        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE);
        CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER);
        CREATE TABLE enrollments (id INTEGER PRIMARY KEY,
            user_id INTEGER REFERENCES users ON DELETE SET NULL, course_id INTEGER REFERENCES courses);
        CREATE TABLE payments (id INTEGER PRIMARY KEY,
            enrollment_id INTEGER REFERENCES enrollments ON DELETE CASCADE, amount REAL, status TEXT);
        CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME);
        INSERT INTO users VALUES (1, 'Leonan', 'leonan@fullcycle.com.br');
        INSERT INTO courses VALUES (1,'Clean Architecture',997,1),(2,'Docker',497,1);
        INSERT INTO enrollments VALUES (1,1,1);
        INSERT INTO payments VALUES (1,1,997,'PAID');
    `);

    // One SQLite connection: never interleave a second request inside a transaction.
    let tail = Promise.resolve();
    function enqueue(operation) {
        const result = tail.then(operation);
        tail = result.catch(() => undefined);
        return result;
    }

    async function enroll({ name, email, courseId, approved }) {
        const course = await get('SELECT price FROM courses WHERE id=? AND active=1', [courseId]);
        if (!course) return null;
        if (!approved) return { denied: true };
        await exec('BEGIN');
        try {
            const user = await get('SELECT id FROM users WHERE email=?', [email]);
            const userId = user ? user.id : await run('INSERT INTO users(name,email) VALUES (?,?)', [name, email]);
            const id = await run('INSERT INTO enrollments(user_id,course_id) VALUES (?,?)', [userId, courseId]);
            await run("INSERT INTO payments(enrollment_id,amount,status) VALUES (?,?,'PAID')", [id, course.price]);
            await run("INSERT INTO audit_logs(action,created_at) VALUES (?,datetime('now'))",
                [`Checkout curso ${courseId} por ${userId}`]);
            await exec('COMMIT');
            return { id };
        } catch (error) {
            await exec('ROLLBACK');
            throw error;
        }
    }

    async function report() {
        const rows = await all(`
            SELECT c.id, c.title, e.id AS enrollment, u.name, p.amount, p.status
            FROM courses c LEFT JOIN enrollments e ON e.course_id=c.id
            LEFT JOIN users u ON u.id=e.user_id LEFT JOIN payments p ON p.enrollment_id=e.id
            ORDER BY c.id, e.id
        `);
        const courses = new Map();
        for (const row of rows) {
            if (!courses.has(row.id)) courses.set(row.id, { course: row.title, revenue: 0, students: [] });
            const item = courses.get(row.id);
            if (row.status === 'PAID') item.revenue += row.amount;
            if (row.enrollment) item.students.push({ student: row.name || 'Unknown', paid: row.amount || 0 });
        }
        return [...courses.values()];
    }

    return {
        enroll: input => enqueue(() => enroll(input)),
        report: () => enqueue(report),
        remove: id => enqueue(() => run('DELETE FROM users WHERE id=?', [id]))
    };
}

module.exports = { createStore };
