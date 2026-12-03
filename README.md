# ROB-STJSP — v0.1

Protótipo local para Windows. Importa e valida planilhas; não acessa nem protocola no SISBAJUD.

## Instalar e executar no Windows

O projeto requer Python 3.11 ou superior com Tkinter. Se `py` não for reconhecido, verifique se `python` funciona:

```powershell
python --version
```

Se o resultado indicar que o Python não foi encontrado ou abrir a Microsoft Store, instale o Python pelo PowerShell:

```powershell
winget install --id Python.Python.3.12 --exact
```

Se o WinGet também estiver indisponível, use o [instalador oficial do Python para Windows](https://www.python.org/downloads/windows/) e marque **Add python.exe to PATH**. Após instalar, feche e reabra o terminal e confirme a instalação com `python --version`.

Abra o PowerShell na pasta que contém `requirements.txt` e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import tkinter, openpyxl, pyautogui"
```

Se apenas `py` estiver disponível, use `py -m venv .venv` para criar o ambiente. Os demais comandos usam diretamente o Python do ambiente virtual.

Para abrir o importador de planilhas:

```powershell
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

## Instalador Windows
Extraia todo o ZIP e execute `INSTALAR.bat` com dois cliques. Se Python estiver ausente, o instalador tenta usar winget; execute novamente após a instalação. O ambiente `.venv` recebe as dependências e bibliotecas de visão. Requer internet e permissões locais. Teste Windows pendente.

## Primeiro clique supervisionado (v0.4.0)
Teste exclusivamente de navegação, por usuário autorizado. Abra manualmente o SISBAJUD no Edge, na tela Minutas Pendentes. Execute INICIAR_TESTE.bat (após INSTALAR.bat). Clique em Calibrar + Nova, retorne ao Edge e mantenha o cursor sobre o botão até terminar a contagem. Retorne ao painel, clique em Iniciar teste, confirme e volte à mesma tela. O programa verifica título e identificador da janela, resolução e recorte visual do ponto antes de um único clique. O recorte fica apenas em memória. Não preenche, salva ou protocola. A calibração deve ser repetida a cada tentativa. Não é identificação semântica do botão: confira o alvo manualmente. Teste presencial pendente; variações visuais ou de título podem cancelar o teste. O teste local anterior foi validado pelo responsável.

## Pastas de rede (UNC)
A partir da revisão 0.4.1, os arquivos BAT usam pushd/popd para acessar a pasta do projeto, inclusive em compartilhamentos de rede. Se a política institucional impedir o mapeamento temporário ou a criação do ambiente virtual na rede, consulte o suporte de TI. Teste presencial pendente.

## Reconhecimento visual (v0.5.0)
Execute INICIAR_RECONHECIMENTO.bat. Abra a tela Minutas Pendentes no Edge e capture os cantos superior esquerdo e inferior direito do botão + Nova, usando a contagem regressiva para retornar ao navegador. Capture somente o botão. Clique em Iniciar reconhecimento e confirme. Retorne à mesma tela. O programa procura uma correspondência única e revalida antes de um clique. A referência permanece em memória durante a sessão; não é salva. Mudanças de aparência, zoom, título ou resolução podem cancelar. A abertura do cadastro é conferida manualmente. Não preenche, salva ou protocola. Teste presencial pendente.

## Painel central de calibração (v0.6.0)
Execute INICIAR_CALIBRACAO.bat ou `python painel_calibracao.py`. Capture cada alvo por seleção de região após a janela minimizar; Esc cancela. Selecione um alvo e valide a correspondência visual. Para testes de foco em campos, calibre primeiro o título do cadastro. Cada clique habilitado exige confirmação e é individual. Inclusão do executado e aplicação do valor são somente referências visuais nesta versão; não há digitação, salvamento ou protocolo. As referências permanecem em memória. Testes presenciais pendentes.
