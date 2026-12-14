# ROB-STJSP — v0.8.48

Aplicação única Windows para importar planilha, calibrar imagens e testar reconhecimento/navegação no SISBAJUD. Processa uma linha selecionada: gera certidão sem relacionamento ou salva minuta e, mediante senha local obrigatória, envia confirmação de protocolo.

## Instalação
Extraia o ZIP completo. Execute INSTALAR.bat ou instale manualmente:
```cmd
python -m pip install -r requirements.txt
python app.py
```
Para abrir com dois cliques use INICIAR.bat. Arquivos BAT usam pushd/popd para caminhos UNC.

## Planilha
Primeira aba, primeira linha:
| Magistrado | Número do processo | Nome do exequente | Nome do executado | Documento do executado | Valor da CDA |
|---|---|---|---|---|---|
Processo como texto, CPF/CNPJ numérico válido armazenado como texto ou número, valor positivo, sem fórmulas. Validação de processo apenas de formato. Parâmetros: vara 76834, execução fiscal, bloqueio simples sem repetição.

## Calibração
Abra SISBAJUD manualmente no Edge. Na aba Calibrar imagens, capture cada alvo por arraste após 5 segundos. Esc cancela. Confirme que o recorte não contém dados pessoais. Referências PNG salvas em imagens/ (ao lado de app.py), fora do repositório; visualizar, substituir ou excluir pela interface. Não compartilhe capturas com dados reais. Calibre novamente se zoom ou aparência mudar.

## Testes
Na aba Iniciar testes, escolha abertura por + Nova (um clique supervisionado) ou localização de um alvo sem clicar. Para localização com rolagem, mantenha o mouse sobre a área rolável do formulário durante a contagem. Busca OpenCV com similaridade 0,96, rejeição de ambiguidade e rolagem limitada para baixo e para cima; sem coordenadas fixas. Não há verificação semântica do botão. Confira abertura manualmente. Interrupção emergencial: canto superior esquerdo. Teste Windows pendente. O botão Parar funciona quando o painel está acessível.

## Estrutura
app.py interface única; planilha.py leitura/validação; calibracao.py seletor; reconhecimento.py comparação; motor.py navegação/busca. Protótipos anteriores removidos da árvore atual e preservados no histórico Git.

## Importar calibrações (v0.7.1)
Na aba Calibrar imagens, clique em Importar calibrações ZIP e selecione o cadastro.zip fornecido pelo responsável. O ZIP deve conter PNGs com os nomes dos alvos, na raiz. Imagens existentes são preservadas; somente referências ausentes são copiadas para a pasta local. As referências fornecidas não foram publicadas no GitHub. A calibração cadastro.png recebida tem 1886 pixels de largura e não caberá em uma captura de 1366 pixels; recalibre esse alvo se necessário. Teste presencial pendente.

## Distribuição 0.7.2
O aplicativo lê e salva referências em imagens/ dentro da pasta do robô. O pacote ZIP completo distribuído separadamente inclui os 11 PNGs originais fornecidos. O ZIP automático do GitHub não inclui os PNGs; para ele, copie a pasta imagens/ do pacote completo ou importe cadastro.zip. Preserve a pasta ao atualizar. Não publique recortes com dados reais.

## Pasta imagens (v0.7.3)
O ZIP do GitHub já contém imagens/ com README.md. Extraia os PNGs de cadastro.zip diretamente nessa pasta ou use Importar calibrações ZIP. Preserve os arquivos ao atualizar.

## Teste de preenchimento v0.8.0
Instale as dependências atualizadas. Carregue a planilha, selecione uma linha válida, abra Minutas Pendentes no Edge, clique em Iniciar teste de preenchimento e volte ao Edge em 5 segundos. O módulo abre + Nova e tenta preencher juiz, vara, processo, natureza, exequente e documento. Seletores exigem opção exata exposta pela acessibilidade do Edge; se não encontrada, interrompe. Inclusão do executado e aplicação de valor permanecem manuais; valor exibido no registro. Sem salvar ou protocolar. Referências existentes preservadas em imagens/. Teste Windows pendente.

## Validação de documentos (v0.8.1)
Aceita CPF/CNPJ numéricos em células Excel, texto com ou sem pontuação e espaços. Normaliza para texto somente com dígitos e verifica os dígitos verificadores. Zeros à esquerda são recuperados apenas quando uma máscara explícita de 11 ou 14 posições reconhecida no Excel permite determinar o tamanho; sem máscara, documentos incompletos exigem conferência. Não suporta CNPJ alfanumérico. Mensagens de erro distinguem ausência, formato, comprimento e dígitos verificadores. Nenhuma alteração no motor RPA ou nas imagens.

## Seleção de magistrado (v0.8.2)
A seleção por acessibilidade passa a reconhecer também opções expostas como botão ou texto filho de uma opção, normaliza acentos, caixa e espaços, aguarda mais tentativas e registra a transição para Vara/Juízo. Não seleciona resultados ambíguos. O responsável validou a abertura do cadastro e o clique no campo juiz na versão anterior; a nova seleção ainda exige teste presencial. Imagens e dependências inalteradas.

## Número do processo (v0.8.3)
O responsável validou seleção de magistrado e vara. A etapa do processo combina reconhecimento visual e identificação de um campo Edit por acessibilidade, exige foco antes da digitação e confere o valor por dígitos após preenchimento. Interrompe se o campo ou seu valor não estiver disponível para conferência. Teste presencial pendente; imagens e dependências inalteradas.

## Correção EditWrapper (v0.8.4)
Corrigida a chamada inexistente iface_element: usa has_keyboard_focus(), get_value() e element_info.element para HelpText. Mantidas as verificações de foco e valor. Clique no campo processo enviado conforme relato; teste de digitação pendente.

## Exequente (v0.8.5)
Registrada a validação da versão anterior pelo responsável. O campo de nome do autor/exequente passa a combinar localização visual, identificação de controle Edit por acessibilidade, verificação de foco e conferência do texto inserido com a coluna C. A execução é interrompida se houver ambiguidade ou divergência. Teste presencial pendente; imagens e dependências inalteradas.

## Rolagem até o CPF/CNPJ (v0.8.6)
Após conferir o exequente, o motor rola para baixo até três capturas consecutivas iguais ou até 30 movimentos. A posição do cursor permanece sobre o formulário; a busca de CPF/CNPJ continua por similaridade, sem coordenadas fixas. A estabilização visual não garante que o fim da página foi atingido. Caso a rolagem não tenha efeito ou o alvo não seja encontrado, confira o registro. Teste presencial pendente. Imagens e dependências inalteradas.

## Rolagem rápida e CPF/CNPJ (v0.8.7)
Após o exequente, o motor tenta Tab e Ctrl+End, seguido de rolagem limitada em passos maiores, encerrando a busca assim que a imagem do documento é localizada. O campo CPF/CNPJ deve corresponder a um controle Edit identificado por acessibilidade; o motor verifica foco e valor digitado. Se não houver correspondência única, interrompe. Teste presencial pendente; inclusão e aplicação do valor continuam manuais.

## Inclusão do executado (v0.8.8)
Após preencher e conferir o CPF/CNPJ, o motor localiza a referência incluir.png, verifica novamente o alvo e envia um único clique físico. Aguarda um segundo e encerra o teste para conferência humana da identidade retornada. A imagem incluir.png passa a ser obrigatória. O envio do clique não comprova a inclusão. Aplicação do valor, salvamento e protocolo permanecem manuais. Teste presencial pendente; dependências inalteradas.

## Valor da CDA (v0.8.9)
Registrada a validação da inclusão do executado pelo responsável. O robô localiza valor.png, identifica o campo Edit 'Valor aplicado a todos os réus/executados', verifica foco, cola o valor da coluna F em formato decimal brasileiro e compara o valor lido por Decimal. Localiza aplicar.png e confere novamente o valor antes do clique único. Interrompe em caso de divergência ou ambiguidade. As duas referências passam a ser obrigatórias. A execução termina para conferência humana do executado e do valor efetivamente aplicado na minuta. O clique não comprova a aplicação. Não salva nem protocola. Teste presencial pendente; dependências inalteradas.

## Clique de aplicação (v0.8.10)
Preenchimento da CDA validado pelo responsável. O clique de aplicação agora combina localização da imagem aplicar.png e identificação de um único controle Button visível e habilitado sob o ponto localizado, evitando nova comparação da imagem após o efeito hover. Confere a CDA novamente antes do clique único; interrompe se o botão não puder ser identificado ou mudar. Não confirma aplicação efetiva, não salva nem protocola. Teste presencial pendente.

## Desambiguação do botão aplicar (v0.8.11)
O log da versão anterior confirmou múltiplos alvos visualmente compatíveis após conferência da CDA. A busca de aplicar.png agora é restrita à região lateral direita do campo monetário previamente identificado, calculada a partir do retângulo de acessibilidade e das dimensões da referência. Mantidos limiar de 0,96, unicidade visual e por acessibilidade, conferência monetária e clique único. Interrompe se a região não estiver visível, não houver alvo único ou a posição mudar. Hipótese de layout lateral direito precisa de teste presencial. Sem salvamento ou protocolo.

## Salvamento de minuta (v0.8.12)
Registrada a validação do preenchimento e aplicação do valor da CDA pelo responsável. A aba Calibrar imagens tem novo alvo Botão Salvar (salvar.png); capture apenas o botão genérico. O botão Preencher e salvar minuta (linha selecionada) executa o fluxo validado, tenta Ctrl+Home e rolagem ascendente limitada, identifica a imagem e exige um botão acessível de nome Salvar na posição correspondente antes de enviar um clique único. O modo de teste sem salvar permanece disponível. O log confirma somente o envio do clique, não a persistência da minuta. Confira o resultado e a identidade/valor no sistema. Nenhum protocolo é enviado. Teste presencial da nova etapa pendente.

## Fluxo único (v0.8.13)
O botão Iniciar teste: preencher e salvar minuta executa todo o fluxo de uma linha selecionada, incluindo aplicação da CDA, retorno ao topo com Ctrl+Home e rolagem ascendente rápida e clique único em Salvar. Não há confirmação intermediária de dados. A referência salvar.png é obrigatória. Mantidas validações automáticas, interrupção em ambiguidades e ausência de protocolo. O clique não comprova persistência; teste presencial pendente. A calibração e importação de imagens continuam com as verificações de privacidade existentes.

## Aviso cadastral (v0.8.14)
Após o clique de inclusão, o motor monitora por dez tentativas a mensagem específica de situação cadastral irregular/inativa na Receita Federal, usando acessibilidade. Se identificada, fecha apenas seu botão OK unívoco e procura uma linha acessível da grade que contenha exatamente o nome e o documento da planilha. Prossegue somente se houver uma correspondência única; caso contrário interrompe sem salvar. Se a mensagem não for identificada, mantém o fluxo anterior. A estrutura de acessibilidade do aviso e da grade precisa de teste presencial. Não exige nova imagem nem bibliotecas. Nenhum protocolo automatizado.

## Tratamento de avisos (v0.8.15)
Após incluir o executado, fecha o aviso específico de situação cadastral irregular/inativa quando apresentado e retoma o fluxo normal sem a checagem adicional da grade da versão 0.8.14. Após aplicar a CDA, fecha o aviso específico 'Ordem transformada em solidária.' quando apresentado e segue para o retorno ao topo e salvamento. Os avisos são identificados por texto exato e o OK pelo mesmo contêiner, com espera pelo fechamento; ausência de aviso não impede a execução. Mantidas validações anteriores de campos, reconhecimento visual, interrupção em ambiguidades e ausência de protocolo. Não contorna rejeições do sistema. Teste presencial pendente; imagens e dependências inalteradas.

## Certidão de impossibilidade de protocolo (v0.8.16)
Após aplicar a CDA e tratar o aviso de ordem solidária, o motor rola para baixo e identifica, por acessibilidade, a linha do executado pelo nome e documento e os indicadores Relacionamentos e Atingidas pelas respectivas colunas. Se ambos forem 0, abre o menu Ações, seleciona Gerar certidão de impossibilidade de protocolo, identifica o visualizador PDF no Edge e envia Ctrl+S. Salva em Sem relacionamento/ junto de app.py, com número CNJ formatado e extensão .pdf; a pasta é criada automaticamente. Não sobrescreve arquivos existentes. Confere presença e assinatura inicial PDF. Nesse caso não salva a minuta nem protocola; nos demais, mantém o salvamento normal. Se a grade, menu, visualizador ou diálogo não puderem ser identificados com segurança, interrompe. A estrutura de acessibilidade e a abertura do PDF ainda exigem teste presencial. Não são necessárias novas imagens ou dependências. Certidões excluídas do Git.

## Rolagem rápida da grade (v0.8.17)
Após aplicar o valor, a descida até os indicadores usa Ctrl+End e rolagem inicial de 60 unidades, com até duas rolagens complementares de 40 unidades. Reduzidas as consultas à árvore de acessibilidade de nove para três e os intervalos de rolagem para 0,15 s. Mantidas as verificações dos indicadores e demais rotinas. Desempenho real ainda depende do Edge e precisa de teste presencial.

## Rolagem intensiva (v0.8.18)
Após a aplicação da CDA e tratamento do aviso, envia Ctrl+End e rolagem de 150 unidades sem pausa automática do PyAutoGUI entre comandos; aguarda 0,10 s antes de consultar a grade. Se necessário, até duas rolagens complementares de 100 unidades. Mantidos FAILSAFE, verificações de contexto e indicadores. Tempo real depende do navegador e da acessibilidade; teste presencial pendente.

## Leitura da grade (v0.8.19)
A leitura de Relacionamentos e Atingidas passa a usar as posições dos cabeçalhos e a linha identificada pelo documento e nome, sem exigir que o Edge exponha a linha como DataItem. Aceita indicadores numéricos em Button ou texto acessível. Se ambos forem zero, exige identificação única do menu Ações e segue para certidão; se qualquer indicador for diferente de zero, retorna ao fluxo de salvamento da minuta sem exigir o menu Ações. Mantida rolagem rápida; quatro tentativas com diagnóstico específico. Leitura inconclusiva interrompe sem salvar, sem presumir zeros ou ausência de relacionamento. Teste presencial pendente.

## Visibilidade da grade (v0.8.20)
A gravação do teste mostrou os cabeçalhos visíveis, mas a linha abaixo do limite da janela. A busca agora realiza até seis leituras, com rolagem descendente complementar entre as tentativas em vez de apenas aguardar. A janela de registro passa a mostrar automaticamente as últimas mensagens. Mantidos os critérios 0/0 para certidão, outros valores para minuta e interrupção se leitura inconclusiva. Teste presencial pendente.

## Geração e salvamento da certidão (v0.8.21)
O menu de geração é consultado em até 12 tentativas, utilizando o nome completo acessível ou HelpText, inclusive quando o texto visual está truncado. O diálogo Salvar como aceita os rótulos Nome, Nome do arquivo, Name e File name. O caminho completo do PDF em Sem relacionamento/ é preenchido e conferido antes do clique em Salvar. Preservados os critérios 0/0, a prevenção de sobrescrita e a verificação da assinatura inicial PDF. Não há protocolo automatizado. Teste presencial pendente; imagens e dependências inalteradas.

## Interface visual (v0.8.22)
Tema escuro inspirado na linguagem visual de aplicativos financeiros, com identidade própria do ROB-STJSP: fundo carvão, painéis grafite, destaques amarelos, cabeçalho, indicadores de registros válidos e com pendências, tabela e registro de execução escuros. Mantidas as três abas, as funções e dependências existentes. Nenhuma alteração nas rotinas SISBAJUD ou de certidão. Validação visual no Windows pendente.

## Leitura da grade e tema visual (v0.8.23)
A identificação da linha usa o CPF/CNPJ único, sem exigir igualdade do nome exibido com a planilha. Ampliados os tipos acessíveis de cabeçalho, documento e menu de ações, e acrescentados logs dos indicadores antes da busca do menu e do clique nos três pontos. Mantidos os critérios 0/0 para certidão, outros valores para minuta e interrupção em leitura inconclusiva. Tema escuro refinado com grafite azulado e dourado discreto. A referência visual externa não estava acessível; adaptação aproximada. Teste presencial pendente.

## Transição rápida e diagnóstico da grade (v0.8.24)
Após aplicar a CDA, reduzida a pausa de 1 s para 0,3 s e a busca do aviso solidário de dez para três tentativas. Após fechar o aviso, o cursor é movido para a área de conteúdo antes de Ctrl+End e rolagem intensa. Ampliados os tipos acessíveis dos indicadores. A leitura 0/0 é registrada mesmo quando o menu não é encontrado; nesse caso interrompe sem clicar em alvo ambíguo. Mantidos os fluxos de certidão e minuta e a ausência de protocolo. A leitura e o clique ainda dependem da acessibilidade do Edge; teste presencial pendente.

## Foco do menu de certidão (v0.8.25)
O registro da versão anterior confirmou leitura 0/0 e envio do clique no menu. Após esse clique, a rotina usa uma espera cancelável e admite o foco na janela original ou em janela pertencente ao mesmo proprietário raiz, em vez de exigir o título SISBAJUD durante a abertura do menu. Procura a opção exata de geração e verifica o foco antes de selecionar. Intensificada a rolagem inicial para 200 unidades. Mantidos critérios 0/0, destino local Sem relacionamento, prevenção de sobrescrita e fluxo normal de minuta. A hipótese de mudança de foco e o salvamento PDF ainda exigem teste presencial.

## Seleção da certidão e salvamento (v0.8.26)
Reconhece a opção completa ou truncada em `Gerar Certidão de Impossibilidade de Protoc...`, inclusive em controles de texto acessível; representações sobrepostas da mesma opção são deduplicadas. Após selecionar, identifica a janela ativa pelo identificador Windows e processo do navegador, aguarda confirmação do visualizador PDF antes de Ctrl+S e verifica o foco do diálogo Salvar como. Mantém destino local `Sem relacionamento/`, nome CNJ e prevenção de sobrescrita. Rolagem, leitura 0/0 e clique nos três pontos preservados conforme validação do operador. Teste presencial das etapas posteriores pendente.

## Reconhecimento visual do menu (v0.8.27)
Após leitura 0/0 e clique nos três pontos, procura a opção de certidão por correspondência visual em múltiplas escalas na região próxima ao botão. A referência embutida contém somente um recorte genérico do texto da opção, sem dados processuais. Exige alvo único e reconfirma a posição e o foco antes do clique. Mantém reconhecimento por acessibilidade como alternativa. Não requer nova calibração nem dependências adicionais. O salvamento PDF e a pasta local Sem relacionamento permanecem inalterados. Validação no Edge pendente.

## Salvamento da certidão (v0.8.28)
O visualizador pode ser reconhecido também pelo cabeçalho genérico da certidão, sem dados processuais na referência visual. Após confirmar o PDF, envia Ctrl+S, aguarda o diálogo Salvar como e identifica o campo Nome também por identificadores nativos do Windows. Preenche o caminho absoluto da pasta Sem relacionamento ao lado de app.py, com nome CNJ, confere o valor e verifica a existência e assinatura PDF do arquivo. Preservadas as etapas anteriores e a prevenção de sobrescrita. Teste presencial pendente.

## Foco do PDF (v0.8.29)
A abertura da certidão está validada pelo operador. A rotina posterior admite nova janela Edge, refina escalas de reconhecimento do título, ativa o documento pelo título visual quando encontrado e envia Ctrl+S. Se a mesma janela permanecer ativa, repete o atalho uma vez. A validação do diálogo usa o processo do visualizador PDF, não apenas o processo da janela inicial. Mantidos destino local Sem relacionamento, nome CNJ e conferência do arquivo. Teste presencial pendente.

## Diálogo de salvamento (v0.8.30)
O registro da versão anterior confirmou reconhecimento do cabeçalho e envio de Ctrl+S, mas não localização do diálogo. A busca agora examina janelas visíveis associadas ao visualizador, inclusive fora do primeiro plano, e exige campo Nome e botão Salvar únicos. Aceita títulos Salvar, Salvar como e equivalentes em inglês. Se nenhum diálogo aparecer, tenta uma vez o botão Salvar do visualizador quando identificado unicamente. Ativa o diálogo e mantém o preenchimento do caminho absoluto `Sem relacionamento/<número CNJ>.pdf` dentro da aplicação, sem sobrescrever arquivos. Preservadas as etapas anteriores. Teste presencial pendente; se o navegador salvar diretamente em Downloads sem diálogo, esta versão não transfere arquivos automaticamente.

## Download direto da certidão (v0.8.31)
Execute INSTALAR.bat novamente para instalar pypdf. A rotina observa Downloads do Windows e diretórios de download configurados nos perfis Edge locais, a partir de antes da geração. Caso não haja diálogo, busca somente PDFs novos e estáveis, valida o título da certidão e CPF/CNPJ do executado no conteúdo e copia o único arquivo correspondente para Sem relacionamento com nome CNJ, sem sobrescrever nem excluir o original. Também reconhece controles Baixar/Download do visualizador. Mantida a rotina Salvar como. Não há transferência de dados para serviços externos. Limitações: PDF sem texto extraível, pasta não identificada, múltiplos candidatos ou ausência de download interrompem o fluxo; teste presencial pendente.

## Clique direto no disquete (v0.8.32)
Depois de confirmar o visualizador PDF, procura o ícone de disquete fornecido pelo operador na parte superior da janela, com reconhecimento em múltiplas escalas e conferência de posição antes do clique. Como alternativa, usa um botão Salvar acessível e único na barra superior. Não envia Ctrl+S. Mantém a observação de download direto e o fluxo Salvar como, com destino Sem relacionamento e número CNJ. Sem novas dependências ou calibrações. Teste presencial pendente.

## Destino local da certidão (v0.8.33)
A janela nativa Salvar como é identificada independentemente da descoberta inicial dos controles. O robô localiza o campo Nome pelo rótulo ou identificador do controle; se necessário, tenta Alt+N e confirma o foco no campo Edit. Substitui o nome temporário pelo caminho absoluto da pasta Sem relacionamento ao lado do código do robô, seguido do número CNJ e extensão .pdf. Confere o conteúdo do campo antes de clicar em Salvar. Mantém a prevenção de sobrescrita e a verificação do PDF. Teste presencial pendente.

## Conferência e separação de rotinas (v0.8.34)
Conferência do nome na linha do CPF/CNPJ exato, usando SequenceMatcher após normalização de caixa, acentos e pontuação; aceita similaridade >=75%. Divergência registra Nome divergente e encerra o teste da linha sem salvar. A execução atual é de uma linha por vez: o próximo processo precisa ser selecionado após retorno à lista; navegação automática entre processos ainda não validada. Indicadores 0/0 seguem a geração e salvamento da certidão em Sem relacionamento com nome CNJ; outras combinações ficam pendentes da futura rotina Com relacionamento, sem salvar. Calibrações opcionais gerar_certidao, titulo_certidao e salvar_pdf substituem as referências internas quando presentes. Capturar apenas elementos genéricos, sem dados pessoais. Teste presencial pendente.

## Correção da leitura do nome e calibração do PDF (v0.8.35)
Corrigido reconhecimento do nome na grade: aceita texto mais largo que o CPF/CNPJ e texto combinado de nome/documento, priorizando alinhamento à esquerda e proximidade acima do documento. Mantidos CPF/CNPJ exato e similaridade mínima de 75%; nome ausente/ambíguo interrompe sem clicar em Ações. A captura de titulo_certidao e salvar_pdf admite a aba PDF do Edge mesmo sem SISBAJUD no título; as outras capturas mantêm a verificação anterior. Atualizado também o número da versão no cabeçalho visual. Teste presencial pendente; sem novas dependências.

## Leitura da célula de identificação (v0.8.36)
Ampliada a leitura do nome do executado pela hierarquia de acessibilidade da célula vinculada ao CPF/CNPJ, incluindo nome acessível, TextPattern, HelpText e textos da coluna de identificação. Adicionado diagnóstico estrutural local sem registrar o conteúdo dos nomes/documentos. Mantidos similaridade mínima de 75%, CPF/CNPJ exato, rolagem validada e interrupção segura se leitura inconclusiva. Teste presencial pendente.

## Extração direta da identificação (v0.8.37)
Extração direta do nome na célula DataItem que contém CPF/CNPJ exato, com separadores de documento corrigidos e suporte a texto concatenado ou em linhas distintas. Mantidos limite de 75%, rolagem e rotinas posteriores; diagnóstico sem dados pessoais se leitura inconclusiva. Teste presencial pendente.

## Verificação de dependências (v0.8.38)
Verificação de pypdf no INICIAR.bat e antes do teste da linha; INSTALAR.bat passa a verificar todas as dependências após a instalação. Execute INSTALAR.bat na pasta da versão e abra pelo INICIAR.bat para utilizar o mesmo ambiente virtual. Corrigida expressão de CPF/CNPJ na validação de downloads. Nome e indicadores 0/0 validados pelo operador na v0.8.37; clique nos três pontos e salvamento ainda pendentes de teste. Nenhuma alteração nas etapas validadas.

## Validação funcional — Sem relacionamento
Validação funcional pelo operador em 14/12/2026: versão 0.8.38 aprovada como referência da rotina Sem relacionamento. Após conferir CPF/CNPJ e similaridade nominal mínima de 75%, somente Relacionamentos=0 e Atingidas=0 acionam geração e salvamento da certidão PDF na pasta local Sem relacionamento, pelo número CNJ. Preservar esta rotina nas próximas versões. Rotina Com relacionamento e transição automática entre processos ainda pendentes. Registro de validação informado pelo operador, sem novo teste independente.

## Rotina Com relacionamento (v0.8.39)
Rotina Com relacionamento habilitada: após conferência do CPF/CNPJ e similaridade nominal mínima de 75%, qualquer combinação numérica diferente de 0/0 retorna ao topo e aciona uma única vez o botão Salvar da minuta, identificado pela imagem salvar.png e pelo controle acessível Salvar. Reutiliza calibração existente; não requer novos campos. A rotina Sem relacionamento da v0.8.38 permanece inalterada em seu comportamento. O log registra solicitação de salvamento, não confirmação de persistência. Nenhum protocolo enviado. Teste presencial da rotina Com relacionamento pendente; execução ainda individual.

## Abertura da confirmação de protocolo (v0.8.40)
Rotina Com relacionamento da v0.8.39 validada pelo operador. Na v0.8.40, após salvar, aguarda a tela Dados da Minuta de Bloqueio de Valores, confere o número do processo e identifica unicamente o botão Protocolar. A calibração protocolar.png é opcional e, se disponível, é conferida com o controle acessível. Clica uma vez para abrir a janela de confirmação por senha e encerra a automação sem inserir senha ou clicar em Confirmar. A rotina Sem relacionamento permanece inalterada. Teste presencial da nova etapa pendente; nenhuma protocolização efetiva automatizada.

## Senha e confirmação de protocolo (v0.8.41)
Operador validou a abertura da janela de senha na v0.8.40. A v0.8.41 adiciona campo mascarado Senha para protocolar no cabeçalho da aplicação, com botão Limpar. A senha é opcional, de uso único por teste, mantida apenas em memória e retirada do campo ao iniciar; não é registrada em log, arquivo, planilha ou clipboard pelo robô. Se vazia, mantém a confirmação manual da v0.8.40. Se preenchida, somente após a identificação da rotina Com relacionamento, conferência do processo, abertura da janela correta e identificação única do Edit protegido (IsPassword) e Confirmar no mesmo contêiner, usa ValuePattern.SetValue e, quando habilitado, clica em Confirmar uma única vez. O log registra envio da confirmação, não sucesso efetivo; conferir resultado no SISBAJUD. Sem relacionamento não utiliza a senha. Não há tentativa automática repetida nem novas dependências. Validação presencial da nova etapa pendente; suporte a ValuePattern depende do Edge. Execução individual preservada.

## Correção de preenchimento da senha (v0.8.42)
Campo de senha com contraste explícito, caracteres mascarados e indicador de preenchimento. Log informa somente presença ou ausência da senha. Substituído ValuePattern por eventos Unicode de teclado no campo protegido, com verificação de foco e identidade dos controles, sem clipboard e sem novas dependências. Mantido clique único em Confirmar somente quando habilitado. Senha de uso único, campo limpo ao iniciar. Teste presencial pendente; confirmação enviada não equivale a protocolo efetivado. Rotinas anteriores preservadas.

## Senha de sessão e confirmação automática (v0.8.43)
Senha real obrigatória antes de iniciar o teste; permanece mascarada durante a sessão da aplicação, pode ser limpa pelo operador e é descartada ao fechar. Não é gravada em disco, planilha, log ou GitHub, nem enviada ao clipboard. A rotina Com relacionamento digita a senha informada no campo protegido do diálogo Protocolar e clica em Confirmar uma única vez se o controle estiver habilitado. Eliminado o caminho de confirmação manual quando a senha está vazia; a execução não inicia sem senha. Mantidas as verificações de identidade, foco e interrupção em caso de falha. Sem relacionamento não utiliza a senha. A memória volátil é necessária para a digitação; não há garantia de apagamento físico imediato das strings Python. Teste presencial pendente; confirmação enviada não comprova protocolo efetivado.

## Identificação do diálogo de senha (v0.8.44)
Corrigida localização do campo protegido e botão Confirmar no diálogo Protocolar: busca por controles acessíveis únicos e disposição geométrica, sem exigir ancestral comum. Adicionadas tentativas de identificação e diagnóstico de contagens, sem conteúdo de senha. Clique no campo antes da digitação Unicode; mantidas verificações de foco, identidade dos controles e clique único em Confirmar. Rotinas anteriores preservadas. Teste presencial pendente.

## Validação funcional — versão 0.8.44
Validação funcional informada pelo operador em 14/12/2026: versão 0.8.44 aprovada para as rotinas Sem relacionamento e Com relacionamento, incluindo digitação da senha de sessão e clique automático em Confirmar. Preservar o código validado. A verificação automática do resultado efetivo da protocolização, a transição entre processos e a execução sequencial permanecem pendentes. Não houve teste independente adicional.

## Recibos e execução sequencial (v0.8.45)
v0.8.45: após confirmação de protocolo na rotina Com relacionamento, aguarda detalhamento da ordem judicial, confere CNJ e indicadores de protocolamento, gera recibo, salva PDF local em Com relacionamento/<CNJ>.pdf e confere título, CNJ e CPF/CNPJ no conteúdo. Fecha somente nova aba identificada do Edge com Ctrl+W; retorna pelo menu de três listras > Minuta e confirma + Nova. Novo modo sequencial começa na linha selecionada e avança na ordem da planilha, somente após recibo conferido e retorno confirmado. Pausa em Sem relacionamento ou Nome divergente até definir retorno/abandono seguro dessas rotinas, linha inválida, duplicidade de CNJ na execução, PDF local existente ou qualquer falha; não repete protocolo automaticamente. Se houver falha após Confirmar, conferir a ordem judicial antes de reiniciar. Novas referências obrigatórias: titulo_recibo, menu_sisbajud, menu_minuta; gerar_recibo opcional; reutiliza salvar_pdf. Aba de calibração rolável. Pasta Com relacionamento e nome CNJ adotados por analogia à rotina anterior. Não publica dados processuais. Teste Windows/Edge pendente; não houve teste de integração independente. Rotina de preenchimento, senha e certidão validada v0.8.44 preservada.

## Validação funcional — Com relacionamento v0.8.45
Validação informada pelo operador: rotina Com relacionamento da versão 0.8.45 aprovada, incluindo o fluxo de recibo e retorno à lista. Preservar o código aprovado. A transição após Sem relacionamento e Nome divergente permanece pendente de definição e validação. Registro baseado na aprovação do operador, sem teste independente.

## Retorno Sem relacionamento (v0.8.46)
Após salvar a certidão Sem relacionamento, conferir conteúdo (tipo e CPF/CNPJ), identificar a nova aba do PDF, fechar com Ctrl+W, confirmar a aba original e reutilizar a navegação menu de três listras > Minuta > + Nova já validada na rotina Com relacionamento. A execução sequencial prossegue para a próxima linha em ambas as rotinas. Mantida pausa por Nome divergente, linha inválida, duplicidade ou falha. Nenhuma nova calibração: reutiliza menu_sisbajud e menu_minuta. Teste presencial da transição Sem relacionamento pendente.

## Relatório de execução (v0.8.47)
Versão 0.8.46 validada pelo operador: ambas as rotinas finalizam e avançam. v0.8.47 gera automaticamente um Excel local por execução na pasta Relatórios, com exatamente duas colunas: Número do Processo e Resultado. Registra NOME DIVERGENTE, SEM RELACIONAMENTO ou MINUTADO dd/mm (data local do computador ao concluir o fluxo de protocolo e recibo). Salva a cada resultado por substituição atômica do arquivo, preservando resultados anteriores em caso de interrupção. Não classifica falhas como sucesso. Mantida pausa após Nome divergente até validar abandono seguro; registra a divergência antes da pausa. Nenhuma alteração no fluxo validado nem novas bibliotecas. Teste Windows pendente.

## Retorno após nome divergente (v0.8.48)
v0.8.48: similaridade nominal estritamente superior a 75% e CPF/CNPJ exato são pré-requisitos para ambas as rotinas bancárias. Similaridade igual ou inferior a 75% gera NOME DIVERGENTE no relatório Excel, sem salvar minuta, gerar certidão ou protocolar. Após registrar o resultado, reutiliza menu de três listras > Minuta > confirmação de + Nova para continuar a sequência. Se a tela de retorno não for reconhecida (inclusive eventual aviso de abandono), interrompe sem confirmar ações desconhecidas. Leitura de nome inconclusiva continua sendo falha, não divergência. Sem novas calibrações ou dependências. Teste presencial do retorno Nome divergente pendente.
