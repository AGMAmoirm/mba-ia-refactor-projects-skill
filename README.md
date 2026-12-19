# Auditoria e refatoração arquitetural com Codex

## Análise Manual

Base oficial `6d1ce62`. As linhas a seguir referem-se à versão anterior à refatoração. Cada relatório registra o impacto e a correção proposta.

### code-smells-project

Python · Flask 3.1.1 · sqlite3 · e-commerce · app.py. [Relatório completo](reports/audit-project-1.md).

- **CRITICAL** · `app.py:59-77` · SQL recebido pelo handler administrativo é executado pelo banco.
- **CRITICAL** · `models.py:105-111` · O login monta a consulta concatenando campos da requisição.
- **CRITICAL** · `app.py:47-56` · A rota de manutenção permite reinicializar a base sem controle de acesso.
- **HIGH** · `database.py:4-11` · Uma conexão global é compartilhada entre requisições.
- **MEDIUM** · `models.py:174-189` · Uma consulta adicional busca os itens de cada pedido.
- **MEDIUM** · `controllers.py:264-275` · O handler de saúde consulta diretamente as tabelas.
- **LOW** · `controllers.py:8-11` · Mensagens de diagnóstico usam print e concatenações locais.
- **LOW** · `models.py:187-189` · cursor2 descreve a ordem de criação, não seu papel.

### ecommerce-api-legacy

Node.js · Express 4 · SQLite em memória · LMS com checkout · src/app.js. [Relatório completo](reports/audit-project-2.md).

- **CRITICAL** · `src/AppManager.js:45` · O checkout registra dados de pagamento e credencial no console.
- **HIGH** · `src/AppManager.js:43-61` · Matrícula, pagamento e auditoria são gravados em etapas independentes.
- **HIGH** · `src/AppManager.js:4-28` · A mesma classe abre banco, cria esquema e registra rotas.
- **MEDIUM** · `src/AppManager.js:83-106` · O relatório dispara consultas por curso e por matrícula.
- **MEDIUM** · `src/AppManager.js:129-135` · O callback de exclusão ignora erros de persistência e responde sucesso.
- **LOW** · `src/AppManager.js:29-33` · Nomes locais abreviados confundem identificação de usuário, e-mail e curso.
- **LOW** · `src/AppManager.js:26` · Uma variável self permite alternar entre o contexto do gerenciador e do callback SQLite.

### task-manager-api

Python · Flask 3.0.0 · Flask-SQLAlchemy · SQLite · gerenciador de tarefas · app.py. [Relatório completo](reports/audit-project-3.md).

- **CRITICAL** · `models/user.py:16-24` · O serializador público inclui o campo de senha armazenado.
- **HIGH** · `app.py:13` · O segredo da aplicação está fixado no código.
- **MEDIUM** · `routes/task_routes.py:42-51` · A listagem carrega usuário e categoria dentro da iteração sobre tarefas.
- **MEDIUM** · `routes/user_routes.py:29` · A consulta por chave usa Query.get, API legada no SQLAlchemy 2.
- **MEDIUM** · `utils/helpers.py:43-50` · A conversão de datas captura toda exceção.
- **LOW** · `utils/helpers.py:64` · O limite de título é literal mesmo existindo constantes no módulo.
- **LOW** · `models/user.py:34-38` · O predicado de papel repete a conversão de uma comparação em booleano.

## Construção da skill

A skill para Codex separa análise, auditoria com confirmação humana e execução validada. As referências cobrem detecção de stack, catálogo de dez padrões, modelo de relatório, responsabilidades MVC e dez transformações exemplificadas. As três cópias têm o mesmo conteúdo. O ponto de entrada e os contratos descobertos na fase 1 orientam a intervenção em cada stack.

## Como executar

Abra cada aplicação como diretório de trabalho e invoque a skill no Codex, por exemplo:

```powershell
cd code-smells-project
codex '$refactor-arch audite este projeto e apresente o relatório antes de alterar arquivos.'
```

Repita em `ecommerce-api-legacy` e `task-manager-api`. Requer Codex configurado. As instruções ficam em `.agents/skills/refactor-arch/SKILL.md` de cada projeto.

## Resultados

A auditoria identificou 22 achados nos três aplicativos. A fase de refatoração aguarda confirmação do responsável após a leitura dos relatórios.

