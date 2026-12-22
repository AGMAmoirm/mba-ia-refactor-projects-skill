const { database } = require('../config');
const { openDatabase } = require('./database');
const { createUserModel } = require('./userModel');
const { createEnrollmentModel } = require('./enrollmentModel');
const { createReportModel } = require('./reportModel');

// Monta os models de cada domínio sobre a mesma conexão e serializa as operações.
async function createStore(filename = database) {
    const db = await openDatabase(filename);
    const users = createUserModel(db);
    const enrollments = createEnrollmentModel(db, users);
    const reports = createReportModel(db);

    return {
        enroll: (input) => db.serialize(() => enrollments.enroll(input)),
        report: () => db.serialize(() => reports.financialReport()),
        remove: (id) => db.serialize(() => users.remove(id)),
    };
}

module.exports = { createStore };
