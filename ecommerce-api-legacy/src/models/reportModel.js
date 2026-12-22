function createReportModel(db) {
    // Uma consulta com JOIN substitui as consultas por curso e por matrícula (N+1).
    async function financialReport() {
        const rows = await db.all(`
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

    return { financialReport };
}

module.exports = { createReportModel };
