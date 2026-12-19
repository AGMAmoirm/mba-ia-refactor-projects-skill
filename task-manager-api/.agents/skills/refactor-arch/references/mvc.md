# Fronteiras MVC para uma API

A rota registra o contrato HTTP e encaminha para o controller. O controller traduz parâmetros, invoca o caso de uso e escolhe resposta e status. A view pode ser um serializador JSON que seleciona explicitamente os campos públicos. O modelo conhece dados e regras de domínio. Repositórios agrupam consultas quando tornam a persistência testável. Um serviço coordena transações e efeitos que atravessam modelos.

Monte dependências no entrypoint. Preserve blueprints, módulos e classes que já desempenham bem essas funções. Em um relatório agregado, mantenha SQL e agregação no lado dos dados e formatação no limite da resposta. Verifique se uma alteração de forma conserva o significado de cada total.
