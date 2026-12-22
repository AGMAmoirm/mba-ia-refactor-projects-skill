---
name: refactor-arch
description: Audita a arquitetura de qualquer API backend (Python, Node.js ou outra stack), classifica anti-patterns por severidade com arquivo e linha exatos, pausa para confirmação humana e, só após "y", refatora para MVC validando boot e endpoints. Use quando pedirem auditoria arquitetural, detecção de code smells, relatório de anti-patterns ou refatoração para MVC.
---

# refactor-arch

Skill em 3 fases sequenciais. Cada fase lê apenas a referência de que precisa (progressive disclosure):

| Fase | Referências obrigatórias |
|---|---|
| 1 · Análise | [references/analise.md](references/analise.md) |
| 2 · Auditoria | [references/catalogo.md](references/catalogo.md) e [references/relatorio.md](references/relatorio.md) |
| 3 · Refatoração | [references/mvc.md](references/mvc.md) e [references/playbook.md](references/playbook.md) |

## Regras gerais

1. **Agnóstica de stack.** Nunca assuma linguagem, framework ou nomes de arquivo. Tudo o que for afirmado sobre o projeto precisa vir de um arquivo lido nesta sessão.
2. **Fases 1 e 2 são somente leitura.** Não crie, edite, mova nem apague arquivos da aplicação antes da resposta `y` na pergunta do fim da Fase 2. A única escrita permitida antes disso é o relatório de auditoria, quando o usuário pedir um destino (ex.: `reports/audit-project-N.md`).
3. **Evidência exata.** Todo finding cita `arquivo:linha` ou `arquivo:linha_inicial-linha_final` conferidos no conteúdo lido. Se não conseguir confirmar a linha, não reporte o finding.
4. **Segredos.** Reporte a existência e a localização de credenciais, mas nunca copie o valor completo para o relatório ou para o terminal: escreva `SECRET_KEY literal (valor omitido)`.
5. **Sem ataque.** Identifique vulnerabilidades pela leitura do código. Não execute payloads de injeção nem chame endpoints destrutivos.

## Fase 1 · Análise do projeto

Siga [references/analise.md](references/analise.md):

1. Leia manifestos e lockfiles para detectar linguagem, framework (com versão declarada), dependências e banco.
2. Localize o entry point e siga o registro de rotas até os handlers.
3. Inventarie os arquivos-fonte da aplicação (regras de contagem em `analise.md`), as tabelas/modelos e os endpoints (método + caminho).
4. Classifique a arquitetura atual e descreva o domínio em uma linha.

Imprima **exatamente** este bloco (preencha todos os campos; use `não identificado` quando não houver evidência):

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão do runtime, se declarada>
Framework:     <framework e versão do manifesto>
Dependencies:  <dependências de runtime relevantes>
Domain:        <domínio da aplicação e entidades principais>
Architecture:  <classificação + justificativa curta>
Entry point:   <arquivo de inicialização>
Source files:  <N> files analyzed | ~<L> lines of code
DB tables:     <tabelas ou modelos>
Endpoints:     <N> (<MÉTODO /caminho, ...>)
================================
```

Logo abaixo, liste os arquivos analisados com a contagem de linhas de cada um.

## Fase 2 · Auditoria

1. Percorra **todos** os padrões de [references/catalogo.md](references/catalogo.md), na ordem do catálogo, aplicando os sinais de detecção a cada arquivo inventariado na Fase 1. Não pule a seção de segredos nem a tabela de APIs deprecated.
2. Para cada ocorrência confirmada, registre ID do padrão, severidade, `arquivo:linhas`, descrição, impacto e recomendação apontando a transformação do playbook (`T-xx`).
3. Agrupe ocorrências da mesma causa em um finding com várias localizações; separe causas diferentes no mesmo arquivo.
4. Ordene CRITICAL → HIGH → MEDIUM → LOW e, dentro da severidade, pela ordem do catálogo.
5. Gere o relatório **exatamente** no formato de [references/relatorio.md](references/relatorio.md). Se o usuário indicou destino, grave-o lá; caso contrário apenas imprima.
6. Confira o checklist de completude de `relatorio.md` antes de prosseguir.

Termine a Fase 2 imprimindo **literalmente** a linha abaixo e **pare**, aguardando a resposta do usuário:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

- Resposta `y` (ou `yes`/`sim`): siga para a Fase 3.
- Resposta `n`, outra resposta ou ausência de resposta (ex.: execução não interativa): encerre com `Refactoring cancelled. No application files were modified.` sem tocar em nenhum arquivo.

## Fase 3 · Refatoração e validação

Somente após `y`. Use [references/mvc.md](references/mvc.md) para a estrutura-alvo e [references/playbook.md](references/playbook.md) para cada transformação.

1. **Linha de base.** Suba a aplicação original com dados descartáveis e registre a resposta (status e campos) de cada endpoint do inventário da Fase 1.
2. **Planeje** a estrutura-alvo adaptada à stack: em projeto monolítico, crie as camadas; em projeto parcialmente organizado, preserve o que já cumpre o papel (blueprints, routers, models) e mova apenas o que viola as regras de `mvc.md`.
3. **Transforme** uma responsabilidade por vez, na ordem: configuração e segredos → models/persistência → controllers → routes/views → error handler central → composition root. Após cada passo, garanta que a aplicação ainda importa/inicia.
4. **Comportamentos intencionais.** Remoção de campos sensíveis, bloqueio de endpoints perigosos e troca de hash de senha mudam o contrato; registre cada um no resumo final.
5. **Valide**: suba a aplicação refatorada, chame todos os endpoints do inventário e compare com a linha de base (status, campos, efeitos persistidos). Depois, reaplique os sinais do catálogo nos arquivos novos.

Imprima ao final:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios da aplicação>

## Findings addressed
<ID do finding> -> <arquivo corrigido> (<transformação T-xx>)

## Intentional behavior changes
<lista ou "nenhuma">

## Validation
  ✓ Application boots without errors        (<comando usado>)
  ✓ All endpoints respond correctly          (<N>/<N> endpoints)
  ✓ Zero anti-patterns remaining             (ou: ✗ <findings remanescentes e motivo>)
================================
```

Use `✗` com explicação sempre que um item não for comprovado por execução real. Nunca marque `✓` com base apenas em leitura estática.
