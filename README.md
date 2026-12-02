# ROB-STJSP — v0.1

Protótipo local para Windows. Importa e valida planilhas; não acessa nem protocola no SISBAJUD.

## Executar
Instale Python 3.11 ou superior com Tkinter. No PowerShell, na pasta do projeto:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## Planilha
Arquivo .xlsx, primeira aba, primeira linha com estes cabeçalhos na ordem:

| Magistrado | Número do processo | Nome do exequente | Nome do executado | Documento do executado | Valor da CDA |
|---|---|---|---|---|---|

Formate processo e documento como texto antes de inserir dados. Use número CNJ com 20 dígitos ou máscara padrão, CPF/CNPJ numérico e valor positivo com até duas casas decimais. Não use fórmulas. A validação do processo é apenas de formato, não de dígitos verificadores. O protótipo ainda não suporta CNPJ alfanumérico. Nenhuma informação importada é gravada pelo aplicativo ou enviada à rede.

## Requisitos futuros confirmados
- Windows; login manual no SISBAJUD.
- Bloqueio simples, sem Teimosinha.
- Protocolo mediante autorização de usuário habilitado.
- Mapear fluxo institucional antes de implementar integração; não contornar controles de acesso.

Não inclua dados reais ou credenciais no GitHub. Repositório público.

## Simulação local (v0.2.0)
Carregue a planilha, selecione uma linha válida, clique em Simular minuta e depois em + Nova (simulação). A prévia é somente leitura e não acessa o SISBAJUD. Testes no Windows pendentes.

## Teste RPA isolado (v0.3.0)
Configuração de referência: Windows 11, Edge, 1366 × 768, escala 100%. Instale as dependências atualizadas e execute `.\.venv\Scripts\python.exe teste_rpa.py`. Abra a página de teste, calibre com o cursor sobre o botão local, inicie e volte à mesma página sem mover a janela. Use somente a página de teste; coordenadas não identificam a janela ativa. O navegador aberto é o padrão do Windows. Confira a mensagem de sucesso na página. Interrompa com o botão Parar ou o fail-safe do PyAutoGUI. Não execute com sistemas reais abertos. Teste presencial pendente.
