# ROB-STJSP — v0.7.0

Aplicação única Windows para importar planilha, calibrar imagens e testar reconhecimento/navegação no SISBAJUD. Não envia dados da planilha ao sistema, não salva minutas nem protocola.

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
Processo e documento como texto, CPF/CNPJ numérico válido, valor positivo, sem fórmulas. Validação de processo apenas de formato. Parâmetros: vara 76834, execução fiscal, bloqueio simples sem repetição.

## Calibração
Abra SISBAJUD manualmente no Edge. Na aba Calibrar imagens, capture cada alvo por arraste após 5 segundos. Esc cancela. Confirme que o recorte não contém dados pessoais. Referências PNG salvas em %LOCALAPPDATA%/ROB-STJSP/calibracoes, fora do repositório; visualizar, substituir ou excluir pela interface. Não compartilhe capturas com dados reais. Calibre novamente se zoom ou aparência mudar.

## Testes
Na aba Iniciar testes, escolha abertura por + Nova (um clique supervisionado) ou localização de um alvo sem clicar. Para localização com rolagem, mantenha o mouse sobre a área rolável do formulário durante a contagem. Busca OpenCV com similaridade 0,96, rejeição de ambiguidade e rolagem limitada para baixo e para cima; sem coordenadas fixas. Não há verificação semântica do botão. Confira abertura manualmente. Interrupção emergencial: canto superior esquerdo. Teste Windows pendente. O botão Parar funciona quando o painel está acessível.

## Estrutura
app.py interface única; planilha.py leitura/validação; calibracao.py seletor; reconhecimento.py comparação; motor.py navegação/busca. Protótipos anteriores removidos da árvore atual e preservados no histórico Git.
