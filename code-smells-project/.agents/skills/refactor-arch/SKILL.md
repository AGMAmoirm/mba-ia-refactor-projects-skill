---
name: refactor-arch
description: Auditar a arquitetura de uma aplicação, classificar achados com evidências e, após confirmação humana, refatorar para MVC preservando contratos.
---

## Fase 1 · Análise

Escolha a raiz da aplicação solicitada. Use [análise](references/analise.md) para identificar linguagem, framework e versões, armazenamento, domínio, entrypoint, rotas e responsabilidades existentes. Imprima resumo com arquivos efetivamente examinados e dependências. Registre o commit de origem e o inventário de contratos que serão usados na comparação.

## Fase 2 · Auditoria

Em modo de leitura, confronte o código com o [catálogo](references/catalogo.md). Para cada ocorrência confirmada, registre linhas do commit, consequência observável e correção. Agrupe repetições da mesma causa. Use o [modelo de relatório](references/relatorio.md) e mostre o plano de mudança e os testes propostos ao responsável. Se houver três projetos, apresente os três escopos e permita aprovação conjunta ou parcial.

**Pare e peça confirmação humana antes de editar arquivos da aplicação.** Sem resposta, mantenha a auditoria disponível para revisão. A autorização de uma auditoria não autoriza a fase 3. Grave o relatório no destino de entrega quando solicitado. Nunca inclua valores de chaves, senhas ou dados de pagamento no relatório.

## Fase 3 · Refatoração e validação

Após aprovação, capture a linha de base com dados descartáveis. Use [MVC](references/mvc.md) e o [playbook](references/playbook.md) para mudar uma responsabilidade por vez. Preserve o entrypoint público e as rotas. Registre alterações intencionais de comportamento, como remoção de campos confidenciais. Preserve compatibilidade com dados existentes ou documente a migração testada.

Suba a aplicação refatorada, teste cada rota do inventário e confira métodos, códigos, campos, efeitos persistidos e respostas de erro. Registre comandos, resultados reais, falhas ainda abertas e comparação estrutural. Diferencie leitura estática, execução e revisões independentes.
