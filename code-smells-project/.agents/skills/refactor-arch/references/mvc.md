# Fase 3 · Guidelines de arquitetura MVC para APIs

Em uma API JSON, a **View** é a camada de apresentação HTTP: o registro de rotas e a serialização da resposta. O alvo é:

```
Request → Route (View) → Controller → Model (dados + regras de domínio) → Banco
                 ↑                ↓
         Error handler central  Serializer/View (campos públicos)
```

## Responsabilidades por camada

| Camada | Faz | Não faz |
|---|---|---|
| **Config** (`config/settings.py`, `src/config.js`) | Lê variáveis de ambiente, define defaults seguros, constantes de domínio | Conter segredos literais; importar models ou rotas |
| **Models** (`models/`) | Acesso a dados (SQL parametrizado ou ORM), transações, regras de domínio puras (cálculo de total, atraso, validação de estado), serialização pública da entidade | Conhecer `request`/`response`, status HTTP, `jsonify`/`res` |
| **Views / Routes** (`views/routes.py`, `routes/`, `src/routes.js`) | Mapear método + caminho → função do controller; agrupar por domínio (blueprint/router) | Conter SQL, regra de negócio ou validação além de parsing de parâmetros de caminho |
| **Controllers** (`controllers/<dominio>`) | Ler e validar entrada, chamar models/services, escolher status e corpo da resposta | Montar SQL; repetir regra que pertence ao model; capturar exceções genéricas localmente |
| **Services** (opcional, `services/`) | Orquestrar casos de uso que atravessam vários models ou integram sistemas externos (e-mail, pagamento) | Lidar com HTTP |
| **Middlewares** (`middlewares/error_handler`) | Tratamento central de erros, autenticação, logging de requisição | Regra de domínio |
| **Entry point / composition root** (`app.py`, `src/app.js`) | Criar a app, carregar config, instanciar dependências e injetá-las, registrar rotas e error handler, iniciar o servidor | Definir rotas inline ou regras |

## Regras de dependência

1. Routes → Controllers → Services/Models → Banco. Nunca no sentido inverso.
2. Controllers recebem suas dependências (store/repositório/serviço) por parâmetro ou pelo composition root; não abrem conexão.
3. Uma conexão/sessão por requisição ou por unidade de trabalho, nunca um objeto global mutável compartilhado sem controle.
4. Um módulo de controller e um de model **por domínio** (produtos, usuários, pedidos...). Evite um único arquivo com todos os handlers.
5. Erros de domínio viram exceções específicas ou retornos explícitos; o error handler central traduz para HTTP. Mensagens ao cliente nunca incluem `str(e)` de exceções internas.
6. Serialização pública declara explicitamente os campos expostos (lista de permissão), nunca "todas as colunas".

## Estruturas-alvo de referência

Python/Flask:

```
<projeto>/
├── app.py                     # composition root: create_app(), registra blueprints e error handler
├── config.py | config/settings.py
├── database.py                # conexão por requisição / instância do ORM
├── models/<dominio>.py        # dados + regras de domínio
├── controllers/<dominio>.py   # fluxo HTTP por domínio
├── views/routes.py | routes/<dominio>_routes.py
├── services/<caso_de_uso>.py  # opcional
└── middlewares/error_handler.py (ou handler registrado no app.py)
```

Node.js/Express:

```
<projeto>/src/
├── app.js                     # composition root: cria store/repos, injeta nos routers, error middleware, listen
├── config.js                  # process.env + defaults seguros
├── models/<dominio>.js        # SQL parametrizado, transações
├── controllers/<dominio>.js   # (req, res) → chama model → responde
├── routes.js | routes/<dominio>.js
└── middlewares/errorHandler.js
```

## Adaptação ao nível de organização

- **Monolito sem camadas**: crie todas as camadas; mova código domínio a domínio, mantendo as URLs e os nomes de campos JSON.
- **God Class**: extraia primeiro a persistência (model/store), depois os handlers (controllers), por último o registro de rotas; a classe original desaparece.
- **Parcialmente organizado**: preserve blueprints/routers existentes como camada de rotas; mova a lógica inline para controllers e regras repetidas para os models; não renomeie pastas que já cumprem o papel.

## Critérios de pronto

- Nenhum SQL/ORM em arquivo de rota; nenhum `request`/`res` em model.
- Configuração só por ambiente; a app sobe sem segredos literais.
- Error handler central registrado; handlers não têm `try/except` genérico.
- Entry point único e explícito.
- Todos os endpoints do inventário respondem com os mesmos status e campos (exceto mudanças intencionais registradas).
- Em relatórios agregados, a agregação fica no model (SQL/`GROUP BY`) e a formatação no controller; confira que cada total mantém o significado original.
