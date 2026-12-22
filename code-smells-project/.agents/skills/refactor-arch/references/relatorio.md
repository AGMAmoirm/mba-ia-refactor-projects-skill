# Fase 2 · Template do relatório de auditoria

O relatório é impresso no terminal e, quando houver destino pedido, gravado em Markdown com o mesmo conteúdo. Use exatamente esta estrutura e estes títulos.

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem> + <framework versão> + <banco>
Files:   <N> analyzed | ~<L> lines of code
Commit:  <hash analisado ou "working tree">

## Summary
CRITICAL: <a> | HIGH: <b> | MEDIUM: <c> | LOW: <d>

## Findings

### [CRITICAL] <Nome do anti-pattern> (AP-xx)
File: <arquivo>:<linha ou intervalo>[, <arquivo>:<linha>...]
Description: <o que o código faz, citando o trecho sem valores secretos>
Impact: <consequência observável para segurança, manutenção, teste ou performance>
Recommendation: <correção concreta> (Playbook T-xx)

### [HIGH] ...

### [MEDIUM] ...

### [LOW] ...

================================
Total: <a+b+c+d> findings
================================

## Limites do diagnóstico
<o que não foi verificado: concorrência, carga, dependências externas, hipóteses não confirmadas>

## Plano proposto para a Fase 3
<sequência de transformações (T-xx) e estrutura-alvo resumida>
````

## Regras

1. **Ordem**: CRITICAL → HIGH → MEDIUM → LOW; dentro da mesma severidade, pela ordem dos IDs do catálogo.
2. **Localização**: caminho relativo à raiz do projeto + linha exata (`app.py:7`) ou intervalo (`models.py:105-111`). Várias localizações da mesma causa vão na mesma linha `File:` separadas por vírgula.
3. **Um finding por causa**: não repita o mesmo padrão para cada linha; não junte padrões diferentes.
4. **Sem valores secretos**: escreva `SECRET_KEY literal (valor omitido)`, `chave de gateway com prefixo pk_live_ (valor omitido)`.
5. **Contagem coerente**: o `Summary` e o `Total` batem com a quantidade de blocos `### [SEVERIDADE]`.
6. **Deprecated**: quando houver AP-16, a recomendação cita o equivalente moderno e a versão que motivou a troca.

## Checklist de completude (antes da pergunta `[y/n]`)

- [ ] Todos os arquivos do inventário da Fase 1 foram lidos.
- [ ] AP-01 (segredos), AP-02 (SQL), AP-05 (hash), AP-11 (debug) e AP-16 (deprecated) foram verificados explicitamente.
- [ ] Cada finding tem arquivo e linha conferidos.
- [ ] Há pelo menos 5 findings ou a justificativa de por que há menos.
- [ ] Summary e Total conferem.

## Depois da Fase 3

Acrescente ao relatório salvo uma seção `## Fase 3 · Rastreabilidade` com uma linha por finding: `AP-xx (arquivo:linha original) -> arquivo corrigido -> teste/endpoint que comprova`. Uma resposta HTTP 200 sozinha não comprova total financeiro ou alteração persistida: cite o campo conferido.
