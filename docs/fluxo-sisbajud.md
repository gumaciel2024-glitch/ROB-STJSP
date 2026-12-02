# Mapeamento do SISBAJUD — etapa inicial

Fonte: quatro capturas de tela e orientações fornecidas pelo responsável pelo projeto em 02/12/2026. Não inclui imagens nem dados processuais.

## Requisitos
- Windows, sessão autenticada manualmente por usuário autorizado.
- Partida: Minutas Pendentes.
- Bloqueio simples, sem repetição; protocolo exclusivamente mediante autorização.
- Visibilidade: não alterar seleção existente; conferir antes de salvar, pois a captura mostra Não para ordem sigilosa.

## Correspondência
| Campo | Origem |
|---|---|
| Tipo de ordem | Bloqueio de valores |
| Juiz solicitante | A — Magistrado |
| Tribunal | TJSP, verificar contexto |
| Vara/Juízo | Código 76834, confirmar opção selecionada |
| Número do processo | B |
| Tipo/natureza da ação | Execução fiscal |
| CPF/CNPJ do exequente | Não fornecido; verificar se pode ficar vazio |
| Nome do exequente | C |
| Agendar protocolo | Não |
| Repetição | Não repetir |
| Nome do executado | D, conferência |
| CPF/CNPJ do executado | E |
| Valor da CDA | F |

## Fluxo observado
1. Minutas Pendentes: botão + Nova.
2. Cadastrar: tipo Bloqueio de valores; visibilidade inalterada.
3. Dados básicos: campos conforme tabela.
4. Réus/executados: campo CPF/CNPJ, botão de inclusão e campo de valor aplicado a todos. A tela após inclusão não foi fornecida.
5. Conferir dados e autorização antes de qualquer ato efetivo. O botão Salvar aparece no cadastro, mas seu comportamento posterior não foi demonstrado. Não confundir salvar minuta com protocolizar.

## Pendências de levantamento
- Captura após incluir CPF/CNPJ fictício ou com dados mascarados, incluindo nome retornado e campo de valor habilitado.
- Comportamento dos seletores de magistrado, vara e natureza da ação.
- Tela após salvar e etapa de autorização/protocolo.
- Confirmar se há mais de um executado por processo e como tratar duplicidades.
- Identificar ambiente autorizado de testes e elementos HTML/DOM; imagens não identificam seletores confiáveis.

Nenhuma integração real implementada nesta atualização. Não armazenar credenciais ou dados reais no repositório público.

## Complemento — inclusão do executado e valor (02/12/2026)

As novas capturas e a descrição do responsável confirmam dois controles distintos: botão azul de inclusão do documento e botão azul de aplicação do valor. A tabela resultante mostra identificação, relacionamentos, atingidas, valor do bloqueio, opções de conta salário e conta única, e ações. O tipo de ordem exibido é Solidária. A conferência humana deve comparar identificação e valor com a planilha, sem alterar opções adicionais não autorizadas. Para múltiplos executados, a semântica do valor coletivo ainda precisa ser confirmada. Não foram incluídos dados pessoais nem imagens no repositório.

A etapa de salvamento e autorização permanece pendente de levantamento. Não houve integração real nem teste no sistema.
