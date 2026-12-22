================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4 (^4.18.2, lock 4.22.1) + SQLite em memória (sqlite3 5.1.7)
Files:   3 analyzed | ~180 lines of code
Commit:  6d1ce62 (base original, antes da refatoração)

> Execução da Fase 2 refeita em 2026-12-21 por Claude Code (modelo Opus 5.5) seguindo o `SKILL.md` atual sobre uma cópia de `git archive 6d1ce62`. Saída bruta, varredura de sinais e prova de que nenhum arquivo foi alterado: [execucao-2026-12-21/](execucao-2026-12-21/). A versão anterior deste relatório (7 findings, commit `ab2bfe1`) foi produzida com Codex e omitia `dbPass` e a chave `pk_live_` de `src/utils.js`; esta versão a substitui.

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 3 | LOW: 4

## Findings

### [CRITICAL] Credencial ou segredo hardcoded (AP-01)
File: src/utils.js:1-7, src/AppManager.js:18
Description: o objeto `config` contém usuário e senha do banco (`dbPass`), chave de gateway de pagamento com prefixo `pk_live_` e usuário SMTP, todos literais (valores omitidos); o seed grava um usuário com senha literal.
Impact: credenciais de produção e do gateway expostas a qualquer pessoa com acesso ao repositório; rotação exige deploy.
Recommendation: `src/config.js` lendo `process.env`, com a chave do gateway obrigatória apenas quando o gateway real for usado (Playbook T-01).

### [CRITICAL] God Class (AP-03)
File: src/AppManager.js:4-139
Description: `AppManager` abre o banco (5-8), cria esquema e seed (10-23), registra as 3 rotas (25-138) e implementa checkout, aprovação de pagamento, relatório financeiro e exclusão dentro dos callbacks.
Impact: nenhuma regra pode ser testada sem subir Express e SQLite; qualquer mudança toca a classe inteira.
Recommendation: separar `models/` (persistência por domínio), `controllers/`, `routes.js` e composition root em `app.js` (Playbook T-03).

### [CRITICAL] Dado sensível exposto em log (AP-04)
File: src/AppManager.js:45
Description: o checkout registra no console o número completo do cartão e a chave do gateway de pagamento.
Impact: dados de cartão e credencial vão para logs (violação de PCI DSS e vazamento da chave).
Recommendation: logar apenas o desfecho e o identificador da matrícula (Playbook T-05).

### [CRITICAL] Hash de senha fraco e senha padrão (AP-05)
File: src/utils.js:17-23, src/AppManager.js:68
Description: `badCrypto` repete os 2 primeiros caracteres do Base64 da senha e trunca em 10 caracteres (reversível e com colisões triviais); sem senha informada, o usuário recebe a senha padrão `"123456"`.
Impact: senhas recuperáveis a partir do banco; contas criadas no checkout ficam com senha conhecida.
Recommendation: `crypto.scrypt` com salt; sem senha informada, não gravar senha (Playbook T-04).

### [CRITICAL] Endpoints administrativos sem autorização (AP-06)
File: src/AppManager.js:80-129, src/AppManager.js:131-137
Description: `GET /api/admin/financial-report` expõe nomes de alunos e valores pagos e `DELETE /api/users/:id` apaga usuários, ambos sem autenticação.
Impact: qualquer cliente lê dados financeiros e pessoais e remove contas.
Recommendation: middleware `requireAdmin` nas rotas administrativas; enquanto a API não tiver autenticação, documentar o risco e restringir a exposição de rede (Playbook T-15).

### [HIGH] Regra de negócio no handler HTTP (AP-07)
File: src/AppManager.js:28-78, src/AppManager.js:86-127
Description: o handler de checkout decide aprovação de pagamento, cria usuário, matrícula, pagamento e auditoria; o handler do relatório agrega receita por curso com contadores manuais.
Impact: regras de pagamento e de receita só existem acopladas ao Express.
Recommendation: model de matrícula com `enroll()` transacional e model de relatório com a agregação (Playbook T-06).

### [HIGH] Acoplamento forte sem injeção de dependência (AP-08)
File: src/AppManager.js:5-8, src/app.js:8-10
Description: o construtor instancia `new sqlite3.Database(':memory:')`; `app.js` depende da classe concreta para banco e rotas.
Impact: impossível substituir a persistência em teste ou trocar o banco sem reescrever a classe.
Recommendation: `createStore()` montado no composition root e injetado nas rotas (Playbook T-07).

### [HIGH] Estado global mutável (AP-09)
File: src/utils.js:9-15, src/utils.js:25, src/AppManager.js:59
Description: `globalCache` e `totalRevenue` são variáveis de módulo exportadas e alteradas pelos handlers (`logAndCache` após cada checkout).
Impact: crescimento de memória sem limite e estado compartilhado invisível entre requisições.
Recommendation: remover o cache ou encapsulá-lo em objeto injetado (Playbook T-08).

### [HIGH] Escritas dependentes fora de transação (AP-10)
File: src/AppManager.js:50-61, src/AppManager.js:69-71, src/AppManager.js:131-137
Description: usuário, matrícula, pagamento e auditoria são gravados em callbacks independentes sem `BEGIN/COMMIT`; a exclusão do usuário não trata matrículas e pagamentos dependentes (a própria resposta admite "ficaram sujos").
Impact: falha intermediária deixa matrícula sem pagamento ou usuário sem matrícula; registros órfãos distorcem o relatório.
Recommendation: transação única com `ROLLBACK` e chaves estrangeiras com `ON DELETE` definido (Playbook T-09).

### [MEDIUM] Query N+1 (AP-12)
File: src/AppManager.js:83-127
Description: para cada curso, uma consulta de matrículas; para cada matrícula, uma consulta de usuário e outra de pagamento.
Impact: 1 + C + 2E consultas por chamada do relatório.
Recommendation: uma consulta com `LEFT JOIN` entre cursos, matrículas, usuários e pagamentos (Playbook T-10).

### [MEDIUM] Validação de entrada ausente (AP-13)
File: src/AppManager.js:29-35
Description: só verifica presença dos campos; `card` não é validado como string (`cc.startsWith` lança erro para número), `c_id` e e-mail não têm tipo/formato verificados.
Impact: entrada malformada derruba o handler com 500 ou grava dados inválidos.
Recommendation: função de parsing na borda retornando 400 (Playbook T-12).

### [MEDIUM] Erros ignorados e tratamento não centralizado (AP-14)
File: src/AppManager.js:57-61, src/AppManager.js:92-93, src/AppManager.js:104-106, src/AppManager.js:133-136
Description: callbacks ignoram `err` (auditoria, matrículas, usuário, pagamento, exclusão) e respondem sucesso; erro na consulta de matrículas causa `TypeError` em `enrollments.length`; não há middleware de erro do Express.
Impact: falhas de persistência viram sucesso aparente ou derrubam o processo.
Recommendation: promises com `catch(next)` e middleware `(err, req, res, next)` central (Playbook T-11).

### [LOW] Magic numbers e literais de domínio (AP-18)
File: src/AppManager.js:46, src/utils.js:19, src/utils.js:22
Description: aprovação de pagamento por `startsWith("4")`; laço de `10000` iterações e corte em `10` caracteres no "hash".
Impact: regra do gateway simulado escondida em literal.
Recommendation: constante nomeada (`APPROVED_CARD_PREFIX`) no model de pagamento (Playbook T-14).

### [LOW] Nomes opacos (AP-19)
File: src/AppManager.js:26, src/AppManager.js:29-33, src/utils.js:12, src/utils.js:17
Description: `self = this`, variáveis `u`, `e`, `p`, `cid`, `cc`; `logAndCache` faz duas coisas e `badCrypto` descreve o defeito, não a intenção.
Impact: fluxo de checkout difícil de seguir; confusão entre usuário, e-mail e curso.
Recommendation: desestruturação com nomes descritivos preservando as chaves externas (`usr`, `eml`, `c_id`) (Playbook T-14).

### [LOW] `console.log` como log (AP-20)
File: src/AppManager.js:45, src/utils.js:13, src/app.js:13
Description: logs sem nível nem estrutura.
Impact: sem filtragem por severidade; facilita o vazamento de AP-04.
Recommendation: logger com níveis e campos estruturados (Playbook T-14).

### [LOW] Imports e código mortos (AP-21)
File: src/AppManager.js:2, src/utils.js:10, src/utils.js:25
Description: `totalRevenue` é importado e exportado mas nunca atualizado nem lido.
Impact: sugere um total de receita que não existe.
Recommendation: remover (Playbook T-14).

================================
Total: 16 findings
================================

## Limites do diagnóstico
- Leitura estática dos 3 arquivos-fonte da base; nenhum endpoint foi chamado nesta execução.
- Nenhuma API deprecated encontrada (AP-16): Express 4 usado com `res.status().send()`/`res.json()` e `Buffer.from` (não `new Buffer`).
- O banco é `:memory:`; persistência entre reinícios não é requisito do código original.

## Plano proposto para a Fase 3
T-01 (config) → T-05 (log do cartão) → T-04 (hash) → T-08/T-09 (estado e transação) → T-03/T-07 (models, controllers, routes, composition root) → T-10 (JOIN) → T-11/T-12 (erro central e validação) → T-14 (constantes e nomes). T-15 depende de um mecanismo de autenticação que a API não possui: registrar como pendência.

---

## Fase 3 · Rastreabilidade (código já refatorado neste repositório)

A Fase 3 foi executada anteriormente (commits `831f516` e `0063c95`) e ajustada em 2026-12-21; ela **não** foi reexecutada sobre a base nesta sessão. Situação no código atual de `ecommerce-api-legacy/src/`:

| Finding | Onde foi tratado | Evidência observável |
|---|---|---|
| AP-01 | `config.js` só lê `PORT`; `utils.js` removido; seed sem senha | nenhum literal de credencial no código |
| AP-03 | `app.js` (composition root), `routes.js`, `controllers/courses.js`, `models/{database,userModel,enrollmentModel,reportModel,store}.js` | 7 chamadas HTTP da suíte |
| AP-04 | `controllers/courses.js` não registra cartão nem chave | — |
| AP-05 | `models/userModel.js` (`scrypt` com salt; sem senha padrão) | senha do checkout gravada como `scrypt$…` (168 caracteres) |
| AP-06 | **Pendente**: sem autenticação na API original; adicionar exigiria mudar o contrato | registrado como limitação |
| AP-07 | `models/enrollmentModel.js` e `models/reportModel.js` | receita +497 após checkout |
| AP-08 | `createStore()` injetado em `routes(store)` | — |
| AP-09 | `globalCache`/`totalRevenue` removidos; fila de serialização encapsulada em `models/database.js` | — |
| AP-10 | `enrollmentModel.enroll()` com `BEGIN/COMMIT/ROLLBACK`; FKs `ON DELETE SET NULL/CASCADE` | receita preservada após `DELETE /api/users/2` |
| AP-12 | `reportModel.financialReport()` com uma consulta | relatório com curso sem matrícula |
| AP-13 | `controllers/courses.js` valida `card` como string | cartão de recusa → 400 |
| AP-14 | `routes.js` (`catch(next)`) + middleware de erro em `app.js` | curso inexistente → 404 |
| AP-18 | `APPROVED_CARD_PREFIX` em `models/enrollmentModel.js` | — |
| AP-19 | nomes descritivos; sem `self = this` | — |
| AP-20 | um único log de inicialização | — |
| AP-21 | `utils.js` removido | — |

[Execução original (48 requisições)](antes.log) · [Execução refatorada (53 requisições)](depois.log)
