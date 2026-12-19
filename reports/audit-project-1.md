# Auditoria · code-smells-project

## Fase 1 · Análise

Python · Flask 3.1.1 · sqlite3 · e-commerce · app.py. Rotas registradas na inicialização, controllers com acesso direto a dados e modelos procedurais de vários domínios. Contratos: catálogo, busca, usuários, login, pedidos, status, relatório e saúde.

## Fase 2 · Auditoria

Base `6d1ce62`. CRITICAL: 3 · HIGH: 1 · MEDIUM: 2 · LOW: 2.

| ID | Severidade | Arquivo e linhas | Evidência e impacto | Correção e verificação |
|---|---|---|---|---|
| P1-1 | CRITICAL | `app.py:59-77` | SQL recebido pelo handler administrativo é executado pelo banco. | Desativar a execução livre na interface HTTP e preservar resposta explícita para clientes antigos. |
| P1-2 | CRITICAL | `models.py:105-111` | O login monta a consulta concatenando campos da requisição. | Parametrizar a consulta e testar login válido e inválido com usuários fictícios. |
| P1-3 | CRITICAL | `app.py:47-56` | A rota de manutenção permite reinicializar a base sem controle de acesso. | Restringir manutenção e conferir que a requisição comum preserva os dados. |
| P1-4 | HIGH | `database.py:4-11` | Uma conexão global é compartilhada entre requisições. | Dar a cada unidade de trabalho sua conexão e controlar commit e rollback. |
| P1-5 | MEDIUM | `models.py:174-189` | Uma consulta adicional busca os itens de cada pedido. | Carregar itens em lote e comparar o JSON de pedidos com e sem itens. |
| P1-6 | MEDIUM | `controllers.py:264-275` | O handler de saúde consulta diretamente as tabelas. | Mover a leitura dos contadores para o modelo, preservando a resposta pública útil. |
| P1-7 | LOW | `controllers.py:8-11` | Mensagens de diagnóstico usam print e concatenações locais. | Usar logging parametrizado com contagem, sem incluir dados pessoais. |
| P1-8 | LOW | `models.py:187-189` | cursor2 descreve a ordem de criação, não seu papel. | Dar nome à consulta de itens ou eliminar o segundo cursor durante o carregamento em lote. |

## Limites do diagnóstico

A leitura estática cobre os arquivos da aplicação na base e os sinais do catálogo. Os ensaios HTTP usam dados de demonstração, em série, e verificam os cenários registrados no log. Concorrência, quedas do processo e indisponibilidade do SQLite ficaram fora do ensaio.

## Fase 3 · Após confirmação

4 fontes Python. P1-1 e P1-3 ficaram bloqueados em views/routes.py (403). P1-2 usa models/usuarios.py e P1-4 usa database.py. P1-5 e P1-8 foram resolvidos com JOIN em models/pedidos.py. P1-6 foi para models/catalogo.py e P1-7 teve os prints removidos. A suíte verifica cadastro, login, filtros, status, total, estoque e bloqueios.

[Execução original](antes.log) · [Execução refatorada](depois.log)
