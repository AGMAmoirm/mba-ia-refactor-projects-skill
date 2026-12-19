# Transformações exemplificadas

Os fragmentos ilustram o limite da mudança. Adapte-os à biblioteca do projeto.

| Achado | Antes | Depois | Prova |
|---|---|---|---|
| Exposição | `log.info(card)` | `log.info({paymentStatus})` | O log guarda o resultado e omite o instrumento de pagamento. |
| SQL interpolado | `db.execute(sql_com_email)` | `db.execute("SELECT id FROM users WHERE email=?", (email,))` | Um e-mail válido retorna o mesmo usuário. |
| Handler monolítico | `route(req){ db.save(req.body); ... }` | `route(req){ return reply(service.create(parse(req))) }` | Repetir o contrato HTTP. |
| Escritas parciais | `save(order); commit(); save(items)` | `with transaction(): save(order); save(items)` | Simular falha interna e conferir rollback. |
| N+1 | `[load_items(p.id) for p in orders]` | `items = load_items_for(order_ids)` | Comparar lista e número de consultas. |
| Captura ampla | `except: return None` | `except ValueError: return None` | Entrada inválida e falha operacional seguem caminhos distintos. |
| API legada | `User.query.get(uid)` | `db.session.get(User, uid)` | Conferir o usuário existente e o ausente. |
| Regra duplicada | `validate_create(x); validate_edit(x)` | `validate_fields(x, partial=is_edit)` | Ausência de campo obrigatório no cadastro e atualização parcial. |
| Número mágico | `len(title) <= 200` | `len(title) <= MAX_TITLE_LENGTH` | Testar a fronteira. |
| Nome opaco | `let cid = body.c_id` | `const courseId = body.c_id` | Campo externo permanece compatível. |
