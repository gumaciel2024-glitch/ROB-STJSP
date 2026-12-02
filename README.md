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
