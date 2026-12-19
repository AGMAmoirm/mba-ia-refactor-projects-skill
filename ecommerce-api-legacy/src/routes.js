const express = require('express');
const { checkout, report, removeUser } = require('./controllers/courses');

module.exports = function routes(store) {
    const router = express.Router();
    const handle = action => (req, res, next) => action(store, req, res).catch(next);
    router.post('/checkout', handle(checkout));
    router.get('/admin/financial-report', handle(report));
    router.delete('/users/:id', handle(removeUser));
    return router;
};
