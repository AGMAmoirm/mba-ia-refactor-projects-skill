// Gateway simulado: cartões iniciados por este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';

function isPaymentApproved(card) {
    return card.startsWith(APPROVED_CARD_PREFIX);
}

function createEnrollmentModel(db, users) {
    // Matrícula, pagamento e auditoria formam uma única unidade de trabalho.
    async function enroll({ name, email, password, courseId, card }) {
        const course = await db.get('SELECT price FROM courses WHERE id=? AND active=1', [courseId]);
        if (!course) return null;
        if (!isPaymentApproved(card)) return { denied: true };
        await db.exec('BEGIN');
        try {
            const userId = (await users.findIdByEmail(email)) ?? (await users.create({ name, email, password }));
            const id = await db.run('INSERT INTO enrollments(user_id,course_id) VALUES (?,?)', [userId, courseId]);
            await db.run("INSERT INTO payments(enrollment_id,amount,status) VALUES (?,?,'PAID')", [id, course.price]);
            await db.run("INSERT INTO audit_logs(action,created_at) VALUES (?,datetime('now'))",
                [`Checkout curso ${courseId} por ${userId}`]);
            await db.exec('COMMIT');
            return { id };
        } catch (error) {
            await db.exec('ROLLBACK');
            throw error;
        }
    }

    return { enroll };
}

module.exports = { createEnrollmentModel, isPaymentApproved, APPROVED_CARD_PREFIX };
