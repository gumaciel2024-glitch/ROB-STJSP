# Referência técnica e padrão de calibração

Base consultada: Digitalizador-de-pe-as-main.zip, versão declarada 1.3.12 (em validação; 1.3.8 indicada como última aprovada). Usar como referência de arquitetura, não copiar fluxos de negócio.

## Padrão obrigatório nas próximas versões
- Janela dedicada de calibração, com lista de alvos, estado e botão Capturar por alvo.
- Ocultar painel, aguardar retorno ao navegador, capturar tela e abrir seletor de região por arraste com retângulo e Escape para cancelar.
- Mostrar estado da referência e oferecer validação antes de iniciar.
- Capturar somente elementos genéricos, sem dados de processos; manter referências em memória inicialmente. Não enviar capturas ao GitHub.
- Separar interface, captura, reconhecimento e controle de execução; usar fila de eventos e cancelamento cooperativo se houver processamento em thread.
- Validar foco, alvo único e contexto antes de interações.

## Dependências
O requirements.txt do projeto de referência contém openpyxl, PyAutoGUI, PyScreeze, Pillow, numpy, opencv-python, pyperclip, pywinauto e pywin32. O ROB-STJSP mantém as dependências atuais e acrescentará as demais conforme necessidade efetiva. Tkinter integra a distribuição padrão do Python Windows. Não reproduzir o comando de instalação py -3.15 ou cd em BAT; preservar compatibilidade UNC e Python 3.12.

A calibração da versão 0.5.0 foi informada como realizada pelo responsável; não há confirmação explícita de clique automático nessa versão. Este registro não altera o motor nem a interface. Próxima implementação: seletor visual de recorte reutilizável e calibração por alvo.
