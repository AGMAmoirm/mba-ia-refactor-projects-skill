# Reconhecer o projeto

Comece pelo manifesto e lockfile, valide a versão contra o runtime usado e siga o script de inicialização até onde as rotas são registradas. Conte os handlers por método e caminho, incluindo blueprints ou routers montados. Siga uma escrita e uma leitura até o armazenamento. Uma pasta chamada models pode conter somente SQL ou também validação e formatação. Descreva a responsabilidade observada.

Identifique quem abre conexões, quando há commit, como o banco é criado, se há seed e qual estado deve sobreviver ao reinício. Anote formatos JSON, datas, mensagens e status consumidos pelos clientes. Registre limitações com que a linha de base já se inicia. Use credenciais fictícias e dados descartáveis nos ensaios.
