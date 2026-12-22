const { randomBytes, scryptSync } = require('node:crypto');

const SALT_BYTES = 16;
const KEY_LENGTH = 64;

// Hash com salt e custo (scrypt). Formato: scrypt$<salt hex>$<hash hex>.
function hashPassword(password) {
    const salt = randomBytes(SALT_BYTES).toString('hex');
    const hash = scryptSync(password, salt, KEY_LENGTH).toString('hex');
    return `scrypt$${salt}$${hash}`;
}

function createUserModel(db) {
    return {
        findIdByEmail: async (email) => (await db.get('SELECT id FROM users WHERE email=?', [email]))?.id,
        // Sem senha informada, a coluna fica nula: não há senha padrão.
        create: ({ name, email, password }) =>
            db.run('INSERT INTO users(name,email,pass) VALUES (?,?,?)', [name, email, password ? hashPassword(password) : null]),
        remove: (id) => db.run('DELETE FROM users WHERE id=?', [id]),
    };
}

module.exports = { createUserModel, hashPassword };
