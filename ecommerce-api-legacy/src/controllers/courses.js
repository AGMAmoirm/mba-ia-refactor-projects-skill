async function checkout(store, req, res) {
    const { usr: name, eml: email, c_id: courseId, card } = req.body;
    if (!name || !email || !courseId || !card || typeof card !== 'string') {
        return res.status(400).send('Bad Request');
    }
    const result = await store.enroll({ name, email, courseId, approved: card.startsWith('4') });
    if (!result) return res.status(404).send('Curso não encontrado');
    if (result.denied) return res.status(400).send('Pagamento recusado');
    res.json({ msg: 'Sucesso', enrollment_id: result.id });
}

async function report(store, req, res) {
    res.json(await store.report());
}

async function removeUser(store, req, res) {
    await store.remove(req.params.id);
    res.send('Usuário deletado');
}

module.exports = { checkout, report, removeUser };
