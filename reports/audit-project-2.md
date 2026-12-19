# Auditoria · ecommerce-api-legacy

## Fase 1 · Análise

Node.js · Express 4 · SQLite em memória · LMS com checkout · src/app.js. AppManager concentra inicialização e callbacks de checkout, relatório e exclusão. Verificar matrícula e pagamento aprovados, recusa e curso ausente, totais financeiros e efeitos da exclusão.

## Fase 2 · Auditoria

Base `6d1ce62`. CRITICAL: 1 · HIGH: 2 · MEDIUM: 2 · LOW: 2.

| ID | Severidade | Arquivo e linhas | Evidência e impacto | Correção e verificação |
|---|---|---|---|---|
| P2-1 | CRITICAL | `src/AppManager.js:45` | O checkout registra dados de pagamento e credencial no console. | Registrar somente o desfecho com identificador de operação. |
| P2-2 | HIGH | `src/AppManager.js:43-61` | Matrícula, pagamento e auditoria são gravados em etapas independentes. | Agrupar a unidade de trabalho e testar rollback em falha intermediária. |
| P2-3 | HIGH | `src/AppManager.js:4-28` | A mesma classe abre banco, cria esquema e registra rotas. | Separar construção da aplicação, persistência e controllers. |
| P2-4 | MEDIUM | `src/AppManager.js:83-106` | O relatório dispara consultas por curso e por matrícula. | Buscar os relacionamentos em lote e conferir receita de cursos inclusive vazios. |
| P2-5 | MEDIUM | `src/AppManager.js:129-135` | O callback de exclusão ignora erros de persistência e responde sucesso. | Tratar erro e conferir consistência de matrículas e pagamentos após exclusão. |
| P2-6 | LOW | `src/AppManager.js:29-33` | Nomes locais abreviados confundem identificação de usuário, e-mail e curso. | Preservar as chaves públicas e usar nomes internos descritivos. |
| P2-7 | LOW | `src/AppManager.js:26` | Uma variável self permite alternar entre o contexto do gerenciador e do callback SQLite. | Encapsular lastID no repositório e remover a captura de this no fluxo de negócio. |

## Limites do diagnóstico

A leitura estática cobre os arquivos da aplicação na base e os sinais do catálogo. Os ensaios HTTP usam dados de demonstração, em série, e verificam os cenários registrados no log. Concorrência, quedas do processo e indisponibilidade do SQLite ficaram fora do ensaio.

## Fase 3 · Após confirmação

3 fontes JavaScript. P2-1 e P2-6 foram tratados em src/controllers/courses.js. P2-2, P2-4, P2-5 e P2-7 usam src/models/store.js. P2-3 separou src/app.js e src/routes.js dos controllers. A suíte verifica curso ausente, recusa, pagamento, receita e exclusão. A transação tem rollback explícito. O ensaio HTTP de recusa ocorre antes das escritas.

[Execução original](antes.log) · [Execução refatorada](depois.log)
