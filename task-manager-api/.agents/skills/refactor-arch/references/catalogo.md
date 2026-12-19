# Catálogo de auditoria

| Padrão | Sinal verificável | Severidade de referência |
|---|---|---|
| Segredo ou dado confidencial exposto | Literal de credencial ou campo confidencial chega ao log ou serializador público | CRITICAL |
| SQL com valor interpolado | Entrada do request concatenada ao SQL executado | CRITICAL |
| Componente com responsabilidades incompatíveis | Inicializa banco, define rotas, decide regras e serializa respostas | HIGH |
| Escritas dependentes fora de transação | Falha intermediária deixa parte do caso de uso persistida | HIGH |
| N+1 | Laço sobre resultados dispara nova consulta a cada item | MEDIUM |
| Erro suprimido | Captura ampla mascara falha ou transforma indisponibilidade em ausência | MEDIUM |
| API obsoleta | Chamada incompatível com a direção documentada da versão usada | MEDIUM |
| Regra duplicada | Vários fluxos validam os mesmos campos independentemente | MEDIUM |
| Limite mágico | Literal de domínio disperso sem nome | LOW |
| Nomes opacos ou ruído de apresentação | Variáveis locais abreviadas ou prints concatenados tornam o fluxo ambíguo | LOW |

Calibre a severidade pelo impacto comprovável naquele caminho. Para APIs obsoletas verifique versões: no SQLAlchemy 2, Query.get permanece legado e Session.get é o substituto. Diferencie falha confirmada e hipótese. Identifique riscos pela leitura e recomende correções sem reproduzir ataques.
