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

## Construção da Skill

A skill para Codex separa análise, auditoria com confirmação humana e execução validada. As referências cobrem detecção de stack, catálogo de dez padrões, modelo de relatório, responsabilidades MVC e dez transformações exemplificadas. As três cópias têm o mesmo conteúdo. O ponto de entrada e os contratos descobertos na fase 1 orientam a intervenção em cada stack.

O catálogo cobre segredos expostos, SQL interpolado, classes com múltiplas responsabilidades, gravações parciais, N+1, erros suprimidos, APIs legadas, regras duplicadas, limites mágicos e nomes opacos. Os sinais são observáveis no código. O playbook mostra como transformar cada caso sem depender de nomes locais. A revisão foi pausada após os relatórios. A fase 3 começou depois da autorização para prosseguir.

## Resultados

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Antes → depois |
|---|---:|---:|---:|---:|---|
| Loja | 3 | 1 | 2 | 2 | Quatro arquivos planos → views/routes, controllers e models por domínio, com conexão por requisição |
| LMS | 1 | 2 | 2 | 2 | AppManager e utilitários → routes, controllers/courses e models/store com transação SQLite |
| Tarefas | 1 | 1 | 3 | 2 | Blueprints com lógica inline → routes, controllers, models e services/reports |

O desafio no LMS foi impedir que duas requisições compartilhassem uma transação na conexão única. As operações passam por uma fila local e o relatório usa uma consulta conjunta. Na loja, o pedido verifica a quantidade acumulada por produto antes de escrever. Em Tarefas, a skill preservou os blueprints e carregou relações em conjunto.

### Parecer independente

O avaliador revisou o commit `0063c95` e aprovou a entrega sem bloqueios. Após o primeiro parecer, delimitamos o diagnóstico nos três relatórios, centralizamos os erros de persistência e reutilizamos Task.is_overdue() no Task Manager. A revisão foi estática. Em ensaio separado, o mesmo commit passou nas 53 requisições em clone limpo e bancos novos, cobrindo 44 combinações de método e rota, inclusive a mudança de atraso após concluir uma tarefa.

### Checklist de validação

| Critério | Loja | LMS | Tarefas |
|---|---|---|---|
| Fase 1 · linguagem, framework, domínio e inventário de fontes na base | ✅ Python/Flask, loja, 4 | ✅ JS/Express, cursos, 3 | ✅ Python/Flask, tarefas, 15 |
| Fase 2 · relatório por severidade, arquivo e linhas, mínimo de cinco, pausa para revisão | ✅ 8 | ✅ 7 | ✅ 7 |
| APIs legadas identificadas na auditoria | Sem ocorrência registrada | Sem ocorrência registrada | ✅ Query.get substituído |
| Fase 3 · MVC, configuração própria e tratamento central de erros | ✅ config.py e app.py | ✅ src/config.js e src/app.js | ✅ config.py e app.py |
| Boot e rotas exercitadas após a intervenção | ✅ 23 chamadas | ✅ 7 chamadas | ✅ 23 chamadas |

[Log original, 48 requisições](reports/antes.log) · [Log após a migração, 53 requisições](reports/depois.log) · [Cenários e asserções](tests/contracts.py)

Os endpoints administrativos de reset e SQL da loja agora respondem 403. A linha de base omitiu essas duas operações. Os serializadores ocultam senhas e a saúde da loja omite segredos. Cadastre um usuário de teste para login. As senhas dos usuários de demonstração da loja são aleatórias em bancos novos. No primeiro login válido de dados antigos, a loja e o gerenciador de tarefas atualizam o armazenamento de senha. No LMS, o checkout simula pagamento e descarta os dados do cartão. Excluir um usuário preserva o histórico financeiro com matrícula desvinculada.

## Como Executar

Use Docker Desktop com Compose v2 e Python 3.12 para o cliente HTTP. Execute os comandos na raiz do repositório com as portas 8431 a 8433 disponíveis.

No PowerShell, use o código de saída do Compose para iniciar a suíte.

```powershell
docker compose up -d --build --wait
if ($LASTEXITCODE -eq 0) {
    python tests/contracts.py
}
```

No Bash, encadeie os comandos.

```sh
docker compose up -d --build --wait && python3 tests/contracts.py
```

O Compose aguarda respostas HTTP válidas dos três serviços. A loja e o gerenciador de tarefas devem retornar `status: ok` em `/health`. O LMS deve responder à consulta de relatório financeiro com uma lista. Se a subida falhar, consulte `docker compose ps` e `docker compose logs` antes de repetir o ensaio.

Na revisão de 21/12/2026, a suíte passou nas 53 chamadas em cada uma das três subidas com bancos novos, sem pausa manual entre a subida e o início dos testes.

Use bancos de demonstração descartáveis. A suíte cria e altera dados e exclui o usuário 2 do LMS. A loja e as tarefas usam volumes próprios. O LMS é mantido em memória durante o processo. Para encerrar os serviços use `docker compose down`. As variáveis LOJA_PORT, CURSOS_PORT e TAREFAS_PORT ajustam as portas do Compose e do teste.

- [Loja](http://localhost:8431/health)
- [LMS · relatório financeiro](http://localhost:8432/api/admin/financial-report)
- [Tarefas](http://localhost:8433/health)

### Reproduzir a auditoria com Codex

Com Codex configurado, abra um terminal na raiz. Para observar os problemas originais com a skill disponível, use um clone de trabalho do commit `ab2bfe1` (auditoria anterior à refatoração). Execute cada comando em uma sessão separada. Revise o relatório antes de autorizar a transformação.

```powershell
codex -C code-smells-project '$refactor-arch audite esta aplicação e aguarde minha confirmação.'
codex -C ecommerce-api-legacy '$refactor-arch audite esta aplicação e aguarde minha confirmação.'
codex -C task-manager-api '$refactor-arch audite esta aplicação e aguarde minha confirmação.'
```

[Skill](code-smells-project/.agents/skills/refactor-arch/SKILL.md) · [Enunciado original](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce62/README.md)
