# Histórico de alterações

## 0.8.48 — 2026-12-14
- v0.8.48: similaridade nominal estritamente superior a 75% e CPF/CNPJ exato são pré-requisitos para ambas as rotinas bancárias. Similaridade igual ou inferior a 75% gera NOME DIVERGENTE no relatório Excel, sem salvar minuta, gerar certidão ou protocolar. Após registrar o resultado, reutiliza menu de três listras > Minuta > confirmação de + Nova para continuar a sequência. Se a tela de retorno não for reconhecida (inclusive eventual aviso de abandono), interrompe sem confirmar ações desconhecidas. Leitura de nome inconclusiva continua sendo falha, não divergência. Sem novas calibrações ou dependências. Teste presencial do retorno Nome divergente pendente.

## 0.8.47 — 2026-12-14
- Versão 0.8.46 validada pelo operador: ambas as rotinas finalizam e avançam. v0.8.47 gera automaticamente um Excel local por execução na pasta Relatórios, com exatamente duas colunas: Número do Processo e Resultado. Registra NOME DIVERGENTE, SEM RELACIONAMENTO ou MINUTADO dd/mm (data local do computador ao concluir o fluxo de protocolo e recibo). Salva a cada resultado por substituição atômica do arquivo, preservando resultados anteriores em caso de interrupção. Não classifica falhas como sucesso. Mantida pausa após Nome divergente até validar abandono seguro; registra a divergência antes da pausa. Nenhuma alteração no fluxo validado nem novas bibliotecas. Teste Windows pendente.

## 0.8.46 — 2026-12-14
- Após salvar a certidão Sem relacionamento, conferir conteúdo (tipo e CPF/CNPJ), identificar a nova aba do PDF, fechar com Ctrl+W, confirmar a aba original e reutilizar a navegação menu de três listras > Minuta > + Nova já validada na rotina Com relacionamento. A execução sequencial prossegue para a próxima linha em ambas as rotinas. Mantida pausa por Nome divergente, linha inválida, duplicidade ou falha. Nenhuma nova calibração: reutiliza menu_sisbajud e menu_minuta. Teste presencial da transição Sem relacionamento pendente.

### Validação da versão 0.8.45 — Com relacionamento
- Validação informada pelo operador: rotina Com relacionamento da versão 0.8.45 aprovada, incluindo o fluxo de recibo e retorno à lista. Preservar o código aprovado. A transição após Sem relacionamento e Nome divergente permanece pendente de definição e validação. Registro baseado na aprovação do operador, sem teste independente.

## 0.8.45 — 2026-12-14
- v0.8.45: após confirmação de protocolo na rotina Com relacionamento, aguarda detalhamento da ordem judicial, confere CNJ e indicadores de protocolamento, gera recibo, salva PDF local em Com relacionamento/<CNJ>.pdf e confere título, CNJ e CPF/CNPJ no conteúdo. Fecha somente nova aba identificada do Edge com Ctrl+W; retorna pelo menu de três listras > Minuta e confirma + Nova. Novo modo sequencial começa na linha selecionada e avança na ordem da planilha, somente após recibo conferido e retorno confirmado. Pausa em Sem relacionamento ou Nome divergente até definir retorno/abandono seguro dessas rotinas, linha inválida, duplicidade de CNJ na execução, PDF local existente ou qualquer falha; não repete protocolo automaticamente. Se houver falha após Confirmar, conferir a ordem judicial antes de reiniciar. Novas referências obrigatórias: titulo_recibo, menu_sisbajud, menu_minuta; gerar_recibo opcional; reutiliza salvar_pdf. Aba de calibração rolável. Pasta Com relacionamento e nome CNJ adotados por analogia à rotina anterior. Não publica dados processuais. Teste Windows/Edge pendente; não houve teste de integração independente. Rotina de preenchimento, senha e certidão validada v0.8.44 preservada.

### Validação da versão 0.8.44 — 2026-12-14
- Validação funcional informada pelo operador em 14/12/2026: versão 0.8.44 aprovada para as rotinas Sem relacionamento e Com relacionamento, incluindo digitação da senha de sessão e clique automático em Confirmar. Preservar o código validado. A verificação automática do resultado efetivo da protocolização, a transição entre processos e a execução sequencial permanecem pendentes. Não houve teste independente adicional.

## 0.8.44 — 2026-12-14
- Corrigida localização do campo protegido e botão Confirmar no diálogo Protocolar: busca por controles acessíveis únicos e disposição geométrica, sem exigir ancestral comum. Adicionadas tentativas de identificação e diagnóstico de contagens, sem conteúdo de senha. Clique no campo antes da digitação Unicode; mantidas verificações de foco, identidade dos controles e clique único em Confirmar. Rotinas anteriores preservadas. Teste presencial pendente.

## 0.8.43 — 2026-12-14
- Senha real obrigatória antes de iniciar o teste; permanece mascarada durante a sessão da aplicação, pode ser limpa pelo operador e é descartada ao fechar. Não é gravada em disco, planilha, log ou GitHub, nem enviada ao clipboard. A rotina Com relacionamento digita a senha informada no campo protegido do diálogo Protocolar e clica em Confirmar uma única vez se o controle estiver habilitado. Eliminado o caminho de confirmação manual quando a senha está vazia; a execução não inicia sem senha. Mantidas as verificações de identidade, foco e interrupção em caso de falha. Sem relacionamento não utiliza a senha. A memória volátil é necessária para a digitação; não há garantia de apagamento físico imediato das strings Python. Teste presencial pendente; confirmação enviada não comprova protocolo efetivado.

## 0.8.42 — 2026-12-14
- Campo de senha com contraste explícito, caracteres mascarados e indicador de preenchimento. Log informa somente presença ou ausência da senha. Substituído ValuePattern por eventos Unicode de teclado no campo protegido, com verificação de foco e identidade dos controles, sem clipboard e sem novas dependências. Mantido clique único em Confirmar somente quando habilitado. Senha de uso único, campo limpo ao iniciar. Teste presencial pendente; confirmação enviada não equivale a protocolo efetivado. Rotinas anteriores preservadas.

## 0.8.41 — 2026-12-14
- Operador validou a abertura da janela de senha na v0.8.40. A v0.8.41 adiciona campo mascarado Senha para protocolar no cabeçalho da aplicação, com botão Limpar. A senha é opcional, de uso único por teste, mantida apenas em memória e retirada do campo ao iniciar; não é registrada em log, arquivo, planilha ou clipboard pelo robô. Se vazia, mantém a confirmação manual da v0.8.40. Se preenchida, somente após a identificação da rotina Com relacionamento, conferência do processo, abertura da janela correta e identificação única do Edit protegido (IsPassword) e Confirmar no mesmo contêiner, usa ValuePattern.SetValue e, quando habilitado, clica em Confirmar uma única vez. O log registra envio da confirmação, não sucesso efetivo; conferir resultado no SISBAJUD. Sem relacionamento não utiliza a senha. Não há tentativa automática repetida nem novas dependências. Validação presencial da nova etapa pendente; suporte a ValuePattern depende do Edge. Execução individual preservada.

## 0.8.40 — 2026-12-14
- Rotina Com relacionamento da v0.8.39 validada pelo operador. Na v0.8.40, após salvar, aguarda a tela Dados da Minuta de Bloqueio de Valores, confere o número do processo e identifica unicamente o botão Protocolar. A calibração protocolar.png é opcional e, se disponível, é conferida com o controle acessível. Clica uma vez para abrir a janela de confirmação por senha e encerra a automação sem inserir senha ou clicar em Confirmar. A rotina Sem relacionamento permanece inalterada. Teste presencial da nova etapa pendente; nenhuma protocolização efetiva automatizada.

## 0.8.39 — 2026-12-14
- Rotina Com relacionamento habilitada: após conferência do CPF/CNPJ e similaridade nominal mínima de 75%, qualquer combinação numérica diferente de 0/0 retorna ao topo e aciona uma única vez o botão Salvar da minuta, identificado pela imagem salvar.png e pelo controle acessível Salvar. Reutiliza calibração existente; não requer novos campos. A rotina Sem relacionamento da v0.8.38 permanece inalterada em seu comportamento. O log registra solicitação de salvamento, não confirmação de persistência. Nenhum protocolo enviado. Teste presencial da rotina Com relacionamento pendente; execução ainda individual.

### Validação da versão 0.8.38 — 2026-12-14
- Validação funcional pelo operador em 14/12/2026: versão 0.8.38 aprovada como referência da rotina Sem relacionamento. Após conferir CPF/CNPJ e similaridade nominal mínima de 75%, somente Relacionamentos=0 e Atingidas=0 acionam geração e salvamento da certidão PDF na pasta local Sem relacionamento, pelo número CNJ. Preservar esta rotina nas próximas versões. Rotina Com relacionamento e transição automática entre processos ainda pendentes. Registro de validação informado pelo operador, sem novo teste independente.

## 0.8.38 — 2026-12-14
- Verificação de pypdf no INICIAR.bat e antes do teste da linha; INSTALAR.bat passa a verificar todas as dependências após a instalação. Execute INSTALAR.bat na pasta da versão e abra pelo INICIAR.bat para utilizar o mesmo ambiente virtual. Corrigida expressão de CPF/CNPJ na validação de downloads. Nome e indicadores 0/0 validados pelo operador na v0.8.37; clique nos três pontos e salvamento ainda pendentes de teste. Nenhuma alteração nas etapas validadas.

## 0.8.37 — 2026-12-14
- Extração direta do nome na célula DataItem que contém CPF/CNPJ exato, com separadores de documento corrigidos e suporte a texto concatenado ou em linhas distintas. Mantidos limite de 75%, rolagem e rotinas posteriores; diagnóstico sem dados pessoais se leitura inconclusiva. Teste presencial pendente.

## 0.8.36 — 2026-12-14
- Ampliada a leitura do nome do executado pela hierarquia de acessibilidade da célula vinculada ao CPF/CNPJ, incluindo nome acessível, TextPattern, HelpText e textos da coluna de identificação. Adicionado diagnóstico estrutural local sem registrar o conteúdo dos nomes/documentos. Mantidos similaridade mínima de 75%, CPF/CNPJ exato, rolagem validada e interrupção segura se leitura inconclusiva. Teste presencial pendente.

## 0.8.35 — 2026-12-14
- Corrigido reconhecimento do nome na grade: aceita texto mais largo que o CPF/CNPJ e texto combinado de nome/documento, priorizando alinhamento à esquerda e proximidade acima do documento. Mantidos CPF/CNPJ exato e similaridade mínima de 75%; nome ausente/ambíguo interrompe sem clicar em Ações. A captura de titulo_certidao e salvar_pdf admite a aba PDF do Edge mesmo sem SISBAJUD no título; as outras capturas mantêm a verificação anterior. Atualizado também o número da versão no cabeçalho visual. Teste presencial pendente; sem novas dependências.

## 0.8.34 — 2026-12-14
- Conferência do nome na linha do CPF/CNPJ exato, usando SequenceMatcher após normalização de caixa, acentos e pontuação; aceita similaridade >=75%. Divergência registra Nome divergente e encerra o teste da linha sem salvar. A execução atual é de uma linha por vez: o próximo processo precisa ser selecionado após retorno à lista; navegação automática entre processos ainda não validada. Indicadores 0/0 seguem a geração e salvamento da certidão em Sem relacionamento com nome CNJ; outras combinações ficam pendentes da futura rotina Com relacionamento, sem salvar. Calibrações opcionais gerar_certidao, titulo_certidao e salvar_pdf substituem as referências internas quando presentes. Capturar apenas elementos genéricos, sem dados pessoais. Teste presencial pendente.

## 0.8.33 — 2026-12-09
- Corrigida detecção da janela nativa Salvar como, sem exigir o campo Nome na primeira identificação.
- Ampliada identificação do campo Nome, com alternativa Alt+N e conferência de foco.
- Substituído nome temporário pelo caminho absoluto da pasta Sem relacionamento do próprio robô e número CNJ.pdf, por colagem e conferência.
- Preservados clique no disquete, prevenção de sobrescrita e verificação do PDF; teste presencial pendente.

## 0.8.32 — 2026-12-09
- Substituído Ctrl+S pelo clique direto no ícone de disquete do visualizador PDF.
- Incorporada referência genérica fornecida pelo operador, com busca visual em múltiplas escalas e confirmação de posição.
- Alternativa por botão Salvar acessível e único na barra superior.
- Mantidas rotinas de diálogo, download direto, nome CNJ e prevenção de sobrescrita; teste presencial pendente.

## 0.8.31 — 2026-12-09
- Incluída alternativa para download direto, com observação de arquivos novos e validação do conteúdo da certidão e CPF/CNPJ.
- Copia o PDF correspondente para Sem relacionamento com nome CNJ, sem sobrescrever ou excluir o original.
- Ampliado reconhecimento de controles Baixar/Download.
- Adicionada dependência pypdf; executar INSTALAR.bat novamente.
- Preservadas etapas anteriores e rotina Salvar como; teste presencial pendente.

## 0.8.30 — 2026-12-09
- Reconhecimento do cabeçalho e envio de Ctrl+S confirmados no registro do operador.
- Busca ampliada para diálogos associados ao PDF, inclusive fora do primeiro plano, com validação dos controles de salvamento.
- Alternativa pelo botão Salvar do visualizador quando identificado unicamente.
- Preservados destino local, nome CNJ, proteção contra sobrescrita e etapas anteriores. Teste presencial pendente; downloads diretos não são movidos automaticamente.

## 0.8.29 — 2026-12-09
- Preservadas etapas validadas até a abertura da certidão.
- Refinado reconhecimento do título e ativação do documento antes de Ctrl+S.
- Admitida nova janela Edge e ajustada identificação do diálogo pelo processo do PDF.
- Uma repetição de Ctrl+S se a janela original do PDF permanecer ativa.
- Mantido destino local e verificação do arquivo. Teste presencial pendente.

## 0.8.28 — 2026-12-09
- Abertura da certidão validada pelo operador.
- Acrescentado reconhecimento visual do cabeçalho genérico do PDF.
- Ampliada espera do diálogo de salvamento e identificação do campo Nome por controle nativo.
- Mantidos caminho absoluto local, nome CNJ e verificação do arquivo; teste presencial pendente.

## 0.8.27 — 2026-12-09
- Acrescentada localização visual da opção de geração de certidão a partir de recorte genérico fornecido pelo operador.
- Busca regional em múltiplas escalas, com verificação de unicidade, posição e foco antes do clique.
- Mantida alternativa por acessibilidade e preservadas etapas já validadas e salvamento PDF.
- Sem novas dependências ou calibração obrigatória. Teste presencial pendente.

## 0.8.26 — 2026-12-09
- Reconhecida opção de certidão com texto completo ou truncado e controles de texto acessível.
- Tratadas representações sobrepostas da mesma opção.
- Substituída consulta de janela ativa por identificação via Windows, com validação do processo e foco nas etapas PDF e Salvar como.
- Preservadas etapas já validadas, nome CNJ, pasta local e prevenção de sobrescrita. Teste presencial pendente.

## 0.8.25 — 2026-12-09
- Registrada validação da leitura 0/0 e envio do clique nos três pontos.
- Ajustada verificação de foco durante abertura do menu da certidão, com escopo restrito à janela original ou popup pertencente a ela.
- Intensificada rolagem inicial e preservados os fluxos de certidão e minuta.
- Teste presencial pendente; sem alterações em imagens e dependências.

## 0.8.24 — 2026-12-09
- Reduzida espera após aplicação da CDA e busca do aviso solidário.
- Direcionado cursor para a área de conteúdo antes da rolagem rápida.
- Ampliados tipos acessíveis dos indicadores e separado diagnóstico 0/0 do reconhecimento do menu.
- Mantidos fluxos de salvamento, tema, referências e dependências. Teste presencial pendente.

## 0.8.23 — 2026-12-09
- Removida exigência de nome idêntico na grade, mantendo identificação única por documento.
- Ampliados tipos acessíveis de cabeçalhos e menu de ações; acrescentados logs de leitura 0/0 e clique nos três pontos.
- Refinado tema escuro com dourado discreto; referência externa indisponível.
- Mantidos fluxos anteriores, imagens e dependências; teste presencial pendente.

## 0.8.22 — 2026-12-09
- Interface Windows redesenhada com tema escuro, grafite e amarelo.
- Cabeçalho próprio, navegação destacada, botões principais amarelos e indicadores da planilha.
- Tabela, painel de execução e calibração harmonizados.
- Mantidas as rotinas de automação, imagens e dependências; teste visual no Windows pendente.

## 0.8.21 — 2026-12-09
- Ampliado reconhecimento da opção de geração de certidão pelo nome acessível completo e HelpText, com espera pelo menu.
- Aceitos rótulos Nome e Name no diálogo Salvar como.
- Acrescentada conferência do caminho completo antes do salvamento.
- Preservados os dois fluxos, imagens, dependências e prevenção de sobrescrita. Teste presencial pendente.

## 0.8.20 — 2026-12-09
- Corrigida descida incompleta da grade observada na gravação do teste.
- Adicionadas rolagens complementares entre tentativas de leitura e ampliado limite para seis tentativas.
- Registro de execução passa a exibir as últimas mensagens automaticamente.
- Preservados os dois fluxos e a interrupção quando a leitura não é conclusiva; teste presencial pendente.

## 0.8.19 — 2026-12-09
- Corrigida leitura da grade após rolagem usando posição dos cabeçalhos e identificação da linha, sem depender exclusivamente de DataItem.
- Indicadores 0/0 encaminham para certidão; qualquer valor não zero encaminha para salvamento da minuta.
- Menu Ações exigido apenas no caso 0/0.
- Adicionados diagnósticos de leitura e novas tentativas sem rolagem repetitiva.
- Mantidas imagens, dependências, ausência de protocolo e interrupção se leitura inconclusiva. Teste presencial pendente.

## 0.8.18 — 2026-12-09
- Aumentada intensidade inicial da rolagem de 60 para 150 unidades e complementar de 40 para 100.
- Removida pausa automática apenas nos comandos de descida; espera explícita de 0,10 s.
- Preservadas verificações e demais funcionalidades; desempenho presencial pendente.

## 0.8.17 — 2026-12-09
- Acelerada a rolagem descendente após aplicação da CDA, antes da leitura da grade.
- Reduzidas consultas repetidas à acessibilidade e pausas entre movimentos.
- Mantidos os fluxos de certidão e minuta, imagens e dependências.
- Teste presencial de desempenho pendente.

## 0.8.16 — 2026-12-09
- Adicionada leitura dos indicadores Relacionamentos e Atingidas da linha do executado após aplicação da CDA.
- Para 0/0, implementada geração de certidão de impossibilidade de protocolo e tentativa de salvamento PDF por Ctrl+S em Sem relacionamento/, usando número do processo como nome.
- Mantido fluxo de salvamento de minuta nos demais casos; sem protocolo.
- Adicionada prevenção de sobrescrita e exclusão de certidões do Git.
- Teste presencial da acessibilidade da grade, menu e visualizador PDF pendente.

## 0.8.15 — 2026-12-09
- Registrado sucesso do clique OK do aviso cadastral pelo operador.
- Generalizado tratamento dos dois avisos específicos e removida checagem adicional da grade após aviso cadastral.
- Adicionado fechamento de 'Ordem transformada em solidária.' após aplicação do valor e antes do salvamento.
- Mantidos fluxo normal, validações existentes e ausência de protocolo.
- Imagens e dependências inalteradas; teste presencial pendente.

## 0.8.14 — 2026-12-09
- Registrada validação do fluxo individual até salvamento na versão 0.8.13.
- Adicionado tratamento específico do aviso de situação cadastral irregular/inativa, com fechamento automático por OK identificado na notificação.
- Após o aviso, prossegue somente se nome e documento corresponderem a uma linha única da grade; caso contrário interrompe sem salvar.
- Imagens e dependências preservadas; teste presencial do aviso e da grade pendente.

## 0.8.13 — 2026-12-09
- Unificado o teste de preenchimento e salvamento; removida opção de executar o fluxo completo sem salvar.
- Retorno ao topo e clique em Salvar executados automaticamente após aplicação da CDA.
- Acelerada a rolagem ascendente e mantida identificação visual e por acessibilidade.
- Referência salvar.png obrigatória; sem confirmações intermediárias de dados ou protocolo.
- Teste presencial e confirmação da persistência pendentes.

## 0.8.12 — 2026-12-09
- Registrada validação do preenchimento integral e aplicação da CDA.
- Adicionado modo opcional Preencher e salvar minuta, com retorno ao topo, identificação visual e por acessibilidade do botão Salvar, e clique único.
- Adicionado alvo salvar.png à calibração, importação ZIP e verificação de referências.
- Preservado modo de teste sem salvar; nenhum protocolo automatizado.
- Resultado do salvamento exige conferência humana; teste presencial pendente.

## 0.8.11 — 2026-12-04
- Identificada causa da interrupção pelo log: múltiplos alvos compatíveis com aplicar.png.
- Busca restrita dinamicamente à região lateral direita do campo da CDA já conferido.
- Mantidos limiar visual, unicidade, conferência de valor e clique único.
- Imagens e dependências preservadas; hipótese de layout e clique ainda pendentes de teste presencial.

## 0.8.10 — 2026-12-04
- Registrada validação do preenchimento da CDA.
- Corrigida rotina de clique em aplicar.png com identificação do botão por acessibilidade, sem segunda comparação visual sob hover.
- Mantida conferência do valor antes do clique único.
- Imagens e dependências preservadas; teste presencial pendente, sem salvamento ou protocolo.

## 0.8.9 — 2026-12-04
- Registrada validação presencial da inclusão do executado.
- Adicionado preenchimento da CDA (coluna F), com identificação visual e acessibilidade, foco e conferência monetária por Decimal.
- Adicionado clique único em aplicar.png após nova conferência do valor.
- Referências valor.png e aplicar.png obrigatórias.
- Conferência da identidade e aplicação efetiva permanece manual; sem salvamento ou protocolo.
- Teste presencial pendente; imagens e dependências preservadas.

## 0.8.8 — 2026-12-04
- Registrada validação do preenchimento do CPF/CNPJ pelo responsável.
- Adicionado clique visual único no botão de inclusão após conferência do documento.
- Referência incluir.png obrigatória no teste de preenchimento.
- Teste encerra para conferência humana do executado; aplicação do valor e protocolo não automatizados.
- Teste presencial da inclusão pendente; imagens e dependências preservadas.

## 0.8.7 — 2026-12-04
- Substituída a rolagem lenta por tentativa de fim de página e busca visual em passos maiores, com parada ao localizar CPF/CNPJ.
- Adicionada identificação do campo editável por acessibilidade, clique, conferência de foco e valor do documento.
- Preservadas as etapas anteriores, imagens e dependências.
- Teste presencial pendente; sem inclusão, aplicação do valor, salvamento ou protocolo automáticos.

## 0.8.6 — 2026-12-04
- Registrada validação do preenchimento do exequente pelo responsável.
- Adicionada rolagem descendente até estabilização visual ou limite de 30 movimentos antes da busca do CPF/CNPJ.
- Mantidas verificações de janela ativa e interrupção, busca por similaridade, imagens e dependências.
- Teste presencial da rolagem pendente; inclusão e aplicação do valor continuam manuais.

## 0.8.5 — 2026-12-04
- Registrada validação da versão anterior até a chegada ao campo exequente.
- Adicionada rotina específica de preenchimento do exequente por reconhecimento visual e acessibilidade, com verificação de foco e texto.
- Preservadas as rotinas anteriores, imagens e dependências.
- Teste presencial da correção pendente.

## 0.8.4 — 2026-12-04
- Registrado clique no campo processo conforme log do responsável.
- Corrigido AttributeError de EditWrapper usando API documentada do Pywinauto.
- Preservadas verificações de foco e valor, imagens e dependências.
- Teste presencial do preenchimento pendente.

## 0.8.3 — 2026-12-04
- Registrada validação presencial da seleção de magistrado e vara.
- Corrigida rotina do número do processo com identificação visual e por acessibilidade, conferência de foco e valor.
- Adicionados registros diagnósticos para distinguir localização, clique e preenchimento.
- Imagens e dependências preservadas; teste presencial da correção pendente.

## 0.8.2 — 2026-12-04
- Registrada validação presencial da abertura do cadastro e clique no juiz solicitante.
- Ampliada a identificação de sugestões por acessibilidade e comparação de nomes normalizados.
- Aumentada a espera por opções e registrado avanço para Vara/Juízo após seleção.
- Imagens e dependências preservadas; teste presencial da seleção pendente.

## 0.8.1 — 2026-12-04
- Aceitos CPF/CNPJ em células numéricas inteiras e textos com pontuação ou espaços.
- Normalização para dígitos e preservação de zeros quando a máscara explícita é reconhecida.
- Mensagens de validação específicas; documentos incompletos sem máscara não são presumidos.
- Motor RPA e imagens inalterados.

## 0.8.0 — 2026-12-04
- Integrado teste de preenchimento de uma linha válida com reconhecimento visual e rolagem.
- Seleção exata de opções por acessibilidade; digitação de campos por área de transferência.
- Aceito cabeçalho Processo na coluna B.
- Adicionadas dependências pyperclip e pywinauto.
- Sem inclusão automática do executado, aplicação do valor, salvamento ou protocolo; teste presencial pendente.

## 0.7.3 — 2026-12-04
- Incluída pasta imagens/ no GitHub com instruções de preenchimento manual.
- Ajustado .gitignore para preservar a pasta e excluir os recortes locais.
- Motor RPA inalterado; teste presencial pendente.

## 0.7.2 — 2026-12-04
- Alterado o diretório de referências para imagens/ junto de app.py.
- Preparada distribuição ZIP com 11 PNGs originais; os binários não foram enviados ao GitHub.
- Motor RPA inalterado; teste Windows pendente.

## 0.7.1 — 2026-12-04
- Adicionada importação de referências PNG por ZIP, sem sobrescrever imagens existentes.
- Conferidos os 11 nomes do pacote de calibração fornecido; imagens mantidas fora do repositório público.
- Identificada referência de cadastro mais larga que a resolução inicialmente informada.
- Teste presencial da importação pendente; motor de navegação inalterado.

## 0.7.0 — 2026-12-04
- Unificada a interface de planilha, calibração e testes.
- Calibração por arraste validada pelo responsável na versão anterior; referências agora persistem em pasta local fora do Git.
- Adicionadas visualização, exclusão e substituição de referências.
- Busca por similaridade com rolagem limitada, sem coordenadas fixas; clique + Nova supervisionado.
- Removidos oito arquivos de protótipos substituídos; histórico Git preservado.
- Sem envio de dados da planilha, preenchimento, salvamento ou protocolo. Teste presencial pendente.

## 0.6.0 — 2026-12-03
- Criado seletor de imagem por arraste e painel central com 11 alvos.
- Adicionados comandos de captura, validação, clique individual supervisionado e interrupção.
- Verificação visual do título de cadastro para testes de foco em campos.
- Inclusão do executado e aplicação do valor disponíveis apenas para reconhecimento, sem cliques nesta versão.
- Adicionado inicializador compatível com UNC. Teste presencial pendente.

## 0.5.1 — 2026-12-03
- Registrada calibração da v0.5.0 informada pelo responsável.
- Documentado padrão de janela de calibração com seleção de região por arraste, inspirado no projeto de referência.
- Registradas arquitetura e dependências de referência; alteração documental, sem novo código ou teste independente.

## 0.5.0 — 2026-12-03
- Adicionado módulo de reconhecimento visual OpenCV com rejeição de alvos ausentes ou ambíguos.
- Adicionado teste supervisionado de clique único com referência visual em memória, reutilizável na sessão.
- Adicionado inicializador Windows e dependências.
- Teste presencial pendente; abertura do cadastro conferida manualmente, sem preenchimento ou protocolo.

## 0.4.2 — 2026-12-03
- Registrada a validação presencial do primeiro clique no SISBAJUD, conforme relato do responsável: o mouse clicou no local indicado.
- Próxima etapa proposta: reconhecer automaticamente o botão de navegação e validar a abertura do cadastro, sem preencher ou salvar.
- Alteração exclusivamente documental; não houve novo teste independente nem alteração do motor RPA.

## 0.4.1 — 2026-12-03
- Corrigidos INSTALAR.bat e INICIAR_TESTE.bat para usar pushd/popd em caminhos UNC.
- Adicionada mensagem de erro caso a pasta não possa ser acessada.
- Documentada a compatibilidade pretendida com pastas de rede; teste presencial pendente.

## 0.4.0 — 2026-12-03
- Validação do teste local anterior informada pelo responsável.
- Adicionado primeiro_clique.py para teste supervisionado de um único clique de navegação no Edge.
- Adicionado INICIAR_TESTE.bat.
- Verificações de janela ativa, resolução e recorte visual em memória; confirmação manual e contagem regressiva.
- Sem preenchimento, salvamento ou protocolo. Teste no Windows e no SISBAJUD pendente.

## 0.3.1 — 2026-12-03
- Adicionado INSTALAR.bat para preparar Python e dependências no Windows.
- Criado ambiente virtual local e verificação de importações.
- Teste presencial do instalador pendente.

## Documentação
- Documentado como instalar o Python no Windows quando os comandos `py` e `python` estão indisponíveis, criar o ambiente virtual e verificar as dependências.

## 0.3.0 — 2026-12-02
- Adicionado teste isolado de movimento e clique físico com PyAutoGUI.
- Interface de calibração, contagem regressiva, interrupção e página HTML local.
- Configuração de referência Windows 11, Edge, 1366 × 768, 100%.
- Teste presencial pendente; sem integração SISBAJUD, reconhecimento visual ou preenchimento automático.

## 0.2.0 — 2026-12-02
- Adicionado simulador local de minuta com botão + Nova e preenchimento da prévia.
- Integrada seleção de uma linha válida ao importador.
- Sem interação com o SISBAJUD, salvamento ou protocolo; testes no Windows pendentes.

## 0.1.2 — 2026-12-02
- Complementado o mapeamento visual da inclusão do executado e da aplicação do valor.
- Registrada a conferência de identificação e valor e as opções adicionais observadas.
- Mantidas pendentes as telas de salvamento e autorização e a regra para múltiplos executados.
- Alteração documental; sem dados pessoais, integração ou testes no SISBAJUD.

## 0.1.1 — 2026-12-02
- Documentado o fluxo observado nas quatro telas do SISBAJUD.
- Registrados parâmetros fixos: vara 76834, execução fiscal, bloqueio simples, sem repetição.
- Documentada correspondência das seis colunas com campos do sistema e conferência.
- Registradas lacunas para a próxima etapa: inclusão do executado, valor, salvamento e autorização.
- Alteração exclusivamente documental; sem testes de integração ou comunicação com SISBAJUD.

## 0.1.0 — 2026-12-02
- Protótipo local de importação de Excel e validação de registros.
- Interface Tkinter, dependência OpenPyXL, README e exclusões Git.
- Testes no Windows pendentes.
