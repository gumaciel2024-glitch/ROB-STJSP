"""Certidão de impossibilidade: somente quando a grade confirma 0/0.
Arquivos e dados processuais ficam locais.
"""
from pathlib import Path
import re
import ctypes
from ctypes import wintypes
import unicodedata
import pyautogui as pg
from pywinauto import Desktop
from planilha import digits
from motor import contexto

def norm(value):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(value).casefold()) if not unicodedata.combining(c)).split()).strip(" :.")

def tratar_sem_relacionamento(values,ctx,stop,log,wait):
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("certidão: execução interrompida ou janela alterada.")
    desktop=Desktop(backend="uia")
    window=desktop.window(handle=ctx[0])
    expected=digits(values[4])
    # The unique CPF/CNPJ identifies the row; display names may differ from Excel.
    def locate():
        # Chromium can expose HTML rows as Custom/Group or flatten them;
        # use visible header positions and the document's own row instead.
        width,height=ctx[1]
        entries=[]
        for item in window.descendants():
            try:
                if not item.is_visible():
                    continue
                rect=item.rectangle()
                if not (0<=rect.left<rect.right<=width and 0<=rect.top<rect.bottom<=height):
                    continue
                entries.append((item,item.element_info.control_type,item.window_text().strip(),rect))
            except Exception:
                continue
        def center(rect):
            return ((rect.left+rect.right)/2,(rect.top+rect.bottom)/2)
        def unique(items):
            result={}
            for item,kind,label,rect in items:
                key=(rect.left,rect.top,rect.right,rect.bottom,norm(label))
                if key not in result or kind=="Button":
                    result[key]=(item,kind,label,rect)
            return list(result.values())
        headers={}
        for label in ("relacionamentos","atingidas","acoes"):
            candidates=unique([e for e in entries if e[1] in ("HeaderItem","Text","Custom","DataItem","Group") and norm(e[2])==label])
            if not candidates:
                return None,"cabeçalho ausente: "+label
            # HeaderItem may wrap the corresponding Text; prefer its text.
            texts=[e for e in candidates if e[1]=="Text"]
            candidates=texts or candidates
            if len(candidates)!=1:
                return None,"cabeçalho ambíguo: "+label
            headers[label]=candidates[0][3]
        hx=[center(headers[k])[0] for k in ("relacionamentos","atingidas","acoes")]
        if not hx[0]<hx[1]<hx[2]:
            return None,"ordem das colunas não reconhecida"
        header_bottom=max(rect.bottom for rect in headers.values())
        documents=unique([e for e in entries if e[1] in ("Text","DataItem","Custom","Group") and (digits(e[2])==expected or any(digits(t)==expected for t in e[2].splitlines())) and center(e[3])[1]>header_bottom and center(e[3])[0]<hx[0]])
        # Prefer the document text over an enclosing accessible cell.
        texts=[e for e in documents if e[1]=="Text"]
        documents=texts or documents
        if len(documents)!=1:
            return None,"documento da linha não identificado unicamente"
        doc=documents[0][3]
        dy=center(doc)[1]
        # Document is commonly the second text line in the identification
        # cell; allow the name and indicators slightly above its baseline.
        tolerance=max(18,min(40,2*(doc.bottom-doc.top)))
        def column_entries(column,kinds,pattern=None):
            x=center(headers[column])[0]
            gap=min(abs(hx[1]-hx[0]),abs(hx[2]-hx[1]))
            distance=max(20,min(95,gap*.43))
            return unique([e for e in entries if e[1] in kinds and abs(center(e[3])[0]-x)<=distance and abs(center(e[3])[1]-dy)<=tolerance and center(e[3])[1]>header_bottom and (pattern is None or re.fullmatch(pattern,e[2]))])
        counts=[]
        for column in ("relacionamentos","atingidas"):
            candidates=column_entries(column,("Button","Text","Custom","DataItem","Group","Hyperlink"),r"[0-9]+")
            buttons=[e for e in candidates if e[1]=="Button"]
            candidates=buttons or candidates
            if len(candidates)!=1:
                return None,"indicador não identificado unicamente: "+column
            counts.append(int(candidates[0][2]))
        if tuple(counts)!=(0,0):
            return (tuple(counts),None),""
        log(f"grade: Relacionamentos={counts[0]}; Atingidas={counts[1]}; procurando menu.")
        candidates=column_entries("acoes",("Button","Hyperlink"))
        if len(candidates)!=1:
            return (tuple(counts),None),"menu de ações da linha não identificado unicamente"
        return (tuple(counts),candidates[0][0]),""
    log("certidão: procurando indicadores na grade do executado")
    check()
    # Move the pointer into the page rather than leaving it over the alert.
    width,height=ctx[1]
    pg.moveTo(width//2, int(height*.75), _pause=False)
    check()
    pg.hotkey("ctrl","end", _pause=False)
    pg.scroll(-200, _pause=False)
    wait(.20)
    # Complete the initial descent before querying the accessibility tree.
    # Avoid repeated full-tree scans interleaved with small scroll steps.
    for step in range(6):
        check()
        result,reason=locate()
        if result is not None:
            break
        log(f"grade: tentativa {step+1}: {reason}")
        if step<5:
            # The header can be visible while the identification row is below
            # the viewport. Continue descending before repeating the query.
            check()
            pg.scroll(-12, _pause=False)
            wait(.35)
    else:
        raise RuntimeError("certidão: leitura inconclusiva; "+reason+". Nenhuma rotina de salvamento acionada.")
    counts,actions=result
    log(f"grade: Relacionamentos={counts[0]}; Atingidas={counts[1]}")
    if counts!=(0,0):
        log("grade: indicadores diferentes de 0/0; seguindo para salvar minuta.")
        return False
    log("grade: indicadores 0/0; iniciando rotina de certidão.")
    if actions is None:
        raise RuntimeError("certidão: 0/0 confirmado, mas menu de ações não identificado unicamente.")
    folder=Path(__file__).resolve().parent/"Sem relacionamento"
    folder.mkdir(exist_ok=True)
    process=digits(values[1])
    if len(process)!=20:
        raise RuntimeError("certidão: número de processo inválido.")
    filename=f"{process[:7]}-{process[7:9]}.{process[9:13]}.{process[13]}.{process[14:16]}.{process[16:]}.pdf"
    destination=folder/filename
    if destination.exists():
        raise RuntimeError("certidão: arquivo já existe; não será sobrescrito.")
    check()
    if not actions.is_enabled():
        raise RuntimeError("certidão: menu de ações indisponível.")
    # The popup may temporarily own foreground focus. Keep the original
    # browser handle and allow only a window owned by that same browser.
    u=ctypes.windll.user32
    u.GetForegroundWindow.restype=wintypes.HWND
    u.GetAncestor.argtypes=[wintypes.HWND,wintypes.UINT]
    u.GetAncestor.restype=wintypes.HWND
    root_owner=u.GetAncestor(ctx[0],3)
    def menu_context():
        if stop.is_set() or tuple(pg.size())!=ctx[1]:
            raise RuntimeError("certidão: interrompida ou resolução alterada.")
        hwnd=u.GetForegroundWindow()
        if hwnd!=ctx[0] and (not root_owner or u.GetAncestor(hwnd,3)!=root_owner):
            return None
        return hwnd
    def menu_pause(seconds):
        if stop.wait(seconds):
            raise RuntimeError("certidão: interrompida.")
    actions.click_input()
    log("certidão: clique nos três pontos enviado.")
    menu_pause(.20)
    label="gerar certidao de impossibilidade de protocolo"
    def matches_option(value):
        value=norm(value).rstrip("…").rstrip(".").strip()
        return value==label or (value.startswith("gerar certidao de impossibilidade de protoc") and label.startswith(value))
    options=[]
    for _ in range(20):
        hwnd=menu_context()
        if hwnd is None:
            menu_pause(.15)
            continue
        options=[]
        scopes=[window] if hwnd==ctx[0] else [desktop.window(handle=hwnd),window]
        seen=set()
        for item in (element for scope in scopes for element in scope.descendants()):
            try:
                if item.element_info.control_type not in ("MenuItem","Button","ListItem","Hyperlink","Text","Custom","Group") or not item.is_visible() or not item.is_enabled():
                    continue
                names=[item.window_text(),item.element_info.name]
                try:
                    names.append(item.element_info.element.CurrentHelpText)
                except Exception:
                    pass
                if any(matches_option(n) for n in names):
                    rect=item.rectangle()
                    key=(rect.left,rect.top,rect.right,rect.bottom)
                    if key not in seen:
                        seen.add(key)
                        options.append(item)
            except Exception:
                continue
        # Chromium can expose the same menu entry as a parent and its text.
        # Accept only overlapping representations of a single visible target.
        if len(options)>1:
            rects=[item.rectangle() for item in options]
            if max(r.left for r in rects)<min(r.right for r in rects) and max(r.top for r in rects)<min(r.bottom for r in rects):
                options.sort(key=lambda item: (item.element_info.control_type not in ("MenuItem","Button","ListItem","Hyperlink"), (item.rectangle().right-item.rectangle().left)*(item.rectangle().bottom-item.rectangle().top)))
                options=options[:1]
            else:
                raise RuntimeError("certidão: opção de geração ambígua.")
        if options:
            break
        menu_pause(.15)
    if len(options)!=1:
        raise RuntimeError("certidão: opção de geração não identificada unicamente; verifique o texto acessível do menu.")
    log("certidão: opção de geração localizada.")
    if menu_context()!=hwnd:
        raise RuntimeError("certidão: foco mudou antes da seleção da opção.")
    options[0].click_input()
    log("certidão: geração solicitada; aguardando visualizador PDF.")
    # A new Edge tab can change the window title. Only save an explicitly
    # identified PDF viewer; never Ctrl+S on the SISBAJUD HTML page.
    u.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
    u.GetWindowThreadProcessId.restype=wintypes.DWORD
    def pid(hwnd):
        value=wintypes.DWORD()
        u.GetWindowThreadProcessId(hwnd,ctypes.byref(value))
        return value.value
    browser_pid=pid(ctx[0])
    def active_window():
        hwnd=u.GetForegroundWindow()
        if not hwnd or not browser_pid or pid(hwnd)!=browser_pid:
            return None,None
        return hwnd,desktop.window(handle=hwnd).wrapper_object()
    for _ in range(50):
        if stop.wait(.3):
            raise RuntimeError("certidão: interrompida.")
        pdf_hwnd,active=active_window()
        if active is None:
            continue
        title=active.window_text().casefold()
        if "edge" in title and ".pdf" in title:
            break
        # Edge PDF toolbar is exposed as a distinct accessible control.
        if "edge" in title:
            try:
                if any(norm(i.window_text()) in ("visualizador de pdf","pdf viewer") and i.is_visible() for i in active.descendants()):
                    break
            except Exception:
                pass
    else:
        raise RuntimeError("certidão: visualizador PDF não confirmado; salvamento não acionado.")
    if stop.is_set() or u.GetForegroundWindow()!=pdf_hwnd:
        raise RuntimeError("certidão: foco do PDF alterado.")
    log("certidão: visualizador PDF confirmado.")
    pg.hotkey("ctrl","s")
    log("certidão: Ctrl+S enviado.")
    for _ in range(30):
        if stop.wait(.2):
            raise RuntimeError("certidão: interrompida.")
        dialog_hwnd,dialog=active_window()
        if dialog is not None and norm(dialog.window_text()) in ("salvar como","save as"):
            break
    else:
        raise RuntimeError("certidão: diálogo Salvar como não localizado.")
    edits=[e for e in dialog.descendants(control_type="Edit") if e.is_visible() and e.is_enabled() and norm(e.window_text()).replace("&","") in ("nome","nome do arquivo","file name","name")]
    if len(edits)!=1:
        raise RuntimeError("certidão: campo Nome do arquivo não identificado.")
    if u.GetForegroundWindow()!=dialog_hwnd or stop.is_set():
        raise RuntimeError("certidão: foco do diálogo alterado.")
    edits[0].set_edit_text(str(destination))
    if edits[0].get_value()!=str(destination):
        raise RuntimeError("certidão: caminho do arquivo não conferido no diálogo.")
    log("certidão: caminho completo preenchido e conferido.")
    saves=[b for b in dialog.descendants(control_type="Button") if b.is_visible() and b.is_enabled() and norm(b.window_text()).replace("&","") in ("salvar","save")]
    if len(saves)!=1 or stop.is_set() or destination.exists() or u.GetForegroundWindow()!=dialog_hwnd:
        raise RuntimeError("certidão: salvamento não autorizado por estado ambíguo.")
    saves[0].click_input()
    for _ in range(40):
        if stop.wait(.25):
            raise RuntimeError("certidão: interrompida.")
        if destination.is_file():
            try:
                with destination.open("rb") as file:
                    if file.read(5)==b"%PDF-":
                        log("certidão: PDF localizado na pasta Sem relacionamento.")
                        return True
            except OSError:
                pass
    raise RuntimeError("certidão: PDF não confirmado no destino.")
