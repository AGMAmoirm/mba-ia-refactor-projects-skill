const { port } = require('./config');
const express = require('express');
const { createStore } = require('./models/store');
const routes = require('./routes');

async function start() {
    const store = await createStore();
    const app = express();
    app.use(express.json());
    app.use('/api', routes(store));
    app.use((error, req, res, next) => {
        if (error.status === 400) return res.status(400).send('Bad Request');
        res.status(500).send('Erro DB');
    });
    app.listen(port, () => console.log('LMS na porta', port));
}

start().catch(() => {
    console.error('Falha na inicialização do LMS');
    process.exitCode = 1;
});
