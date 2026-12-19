# Auditoria · task-manager-api

## Fase 1 · Análise

Python · Flask 3.0.0 · Flask-SQLAlchemy · SQLite · gerenciador de tarefas · app.py. Blueprints e modelos já existem. Preservar os registros de rotas; extrair lógica de tarefas e relatórios. Cobrir usuários, login, categorias, busca, estatísticas, relatórios e saúde.

## Fase 2 · Auditoria

Base `6d1ce62`. CRITICAL: 1 · HIGH: 1 · MEDIUM: 3 · LOW: 2.

| ID | Severidade | Arquivo e linhas | Evidência e impacto | Correção e verificação |
|---|---|---|---|---|
| P3-1 | CRITICAL | `models/user.py:16-24` | O serializador público inclui o campo de senha armazenado. | Selecionar campos públicos explicitamente e conferir os corpos de todas as rotas de usuário. |
| P3-2 | HIGH | `app.py:13` | O segredo da aplicação está fixado no código. | Carregar a configuração por ambiente e validar inicialização. |
| P3-3 | MEDIUM | `routes/task_routes.py:42-51` | A listagem carrega usuário e categoria dentro da iteração sobre tarefas. | Pré-carregar os relacionamentos e comparar a representação pública. |
| P3-4 | MEDIUM | `routes/user_routes.py:29` | A consulta por chave usa Query.get, API legada no SQLAlchemy 2. | Usar session.get e testar usuário existente e ausente. |
| P3-5 | MEDIUM | `utils/helpers.py:43-50` | A conversão de datas captura toda exceção. | Restringir a captura ao erro de entrada esperado e testar os dois formatos aceitos. |
| P3-6 | LOW | `utils/helpers.py:64` | O limite de título é literal mesmo existindo constantes no módulo. | Unificar limites e conferir comprimentos de fronteira. |
| P3-7 | LOW | `models/user.py:34-38` | O predicado de papel repete a conversão de uma comparação em booleano. | Retornar a comparação diretamente e testar os dois resultados. |

## Limites do diagnóstico

A leitura estática cobre os arquivos da aplicação na base e os sinais do catálogo. Os ensaios HTTP usam dados de demonstração, em série, e verificam os cenários registrados no log. Concorrência, quedas do processo e indisponibilidade do SQLite ficaram fora do ensaio.

## Fase 3 · Após confirmação

15 arquivos Python na base, incluindo inicializadores de pacotes. P3-1 e P3-7 foram tratados em models/user.py e P3-2 em config.py. P3-3 usa joinedload em controllers/task.py e P3-4 usa session.get nos controllers. P3-5 e P3-6 foram corrigidos em utils/helpers.py. A suíte cobre as rotas de login, usuários, tarefas, relatórios e categorias.

[Execução original](antes.log) · [Execução refatorada](depois.log)
