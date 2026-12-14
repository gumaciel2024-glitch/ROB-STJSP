"""Certidão de impossibilidade: somente quando a grade confirma 0/0.
Arquivos e dados processuais ficam locais.
"""
from pathlib import Path
import re
import base64
import cv2
import numpy as np
import ctypes
from ctypes import wintypes
import unicodedata
from difflib import SequenceMatcher
import pyautogui as pg
import pyperclip
from pywinauto import Desktop
from planilha import digits
from motor import contexto

def norm(value):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(value).casefold()) if not unicodedata.combining(c)).split()).strip(" :.")

def nome_normalizado(value):
    return " ".join(re.findall(r"[a-z0-9]+",norm(value)))

def similaridade_nome(esperado,observado):
    a,b=nome_normalizado(esperado),nome_normalizado(observado)
    return SequenceMatcher(None,a,b,autojunk=False).ratio() if a and b else 0.0

def nome_da_celula(label,documento):
    """Extrai o nome de uma célula que contém o documento exato."""
    if len(documento) not in (11,14):
        return None
    pattern=r"(?<![0-9])"+r"[.\-/\s]*".join(re.escape(d) for d in documento)+r"(?![0-9])"
    matches=list(re.finditer(pattern,str(label)))
    if len(matches)!=1:
        return None
    m=matches[0]
    before=str(label)[:m.start()]
    after=str(label)[m.end():]
    before=re.sub(r"\b(?:CPF|CNPJ)\s*[:\-]?\s*$","",before,flags=re.I)
    before=re.sub(r"^\s*(?:Identificação|Nome(?: do executado)?)\s*:\s*","",before,flags=re.I)
    name=before.strip(" \t\r\n:;-|")
    # Do not accept a complete grid row carrying extra numeric fields.
    if digits(after) or re.search(r"[A-Za-zÀ-ÿ]",after):
        return None
    if not re.search(r"[A-Za-zÀ-ÿ]",name):
        return None
    return name

def tratar_sem_relacionamento(values,ctx,stop,log,wait,refs=None):
    refs=refs or {}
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
        # The diagnostic shows that the identification cell is a DataItem
        # containing the name and formatted document in one accessible string.
        # Read this exact cell first, without inferring a name from coordinates.
        cell_label=documents[0][2]
        observed=nome_da_celula(cell_label,expected)
        if observed:
            log("grade: nome extraído diretamente da célula de identificação.")
        else:
            # If the document is a separate text control, inspect only the
            # identification column on the same row, not the complete grid.
            candidates=set()
            for _,kind,label,rect in entries:
                if kind not in ("Text","DataItem","Custom","Group","Hyperlink"):
                    continue
                if rect.left>=hx[0] or rect.right>hx[0] or rect.top<header_bottom-4:
                    continue
                if abs(center(rect)[1]-dy)>max(50,tolerance):
                    continue
                name=nome_da_celula(label,expected)
                if name:
                    candidates.add(nome_normalizado(name))
            if len(candidates)==1:
                observed=next(iter(candidates))
                log("grade: nome extraído de célula vinculada ao CPF/CNPJ.")
            elif len(candidates)>1:
                return None,"nome da linha ambíguo"
            else:
                # Separate name above the exact document, if exposed as Text.
                texts=set()
                for _,kind,label,rect in entries:
                    if kind!="Text" or rect.left>=hx[0] or rect.right>hx[0]:
                        continue
                    if abs(rect.left-doc.left)>32 or rect.top<header_bottom-4 or rect.bottom>doc.top+3 or rect.top<doc.top-55:
                        continue
                    if re.search(r"[A-Za-zÀ-ÿ]",label) and not digits(label):
                        texts.add(nome_normalizado(label))
                if len(texts)==1:
                    observed=next(iter(texts))
                else:
                    log("grade: célula do documento localizada; extração inconclusiva. Tipo="+documents[0][1]+"; caracteres="+str(len(cell_label))+"; dígitos="+str(len(digits(cell_label))))
                    return None,"nome da linha não identificado unicamente"
        score=similaridade_nome(values[3],observed)
        log(f"grade: similaridade do nome = {score:.2%} (exigido: superior a 75%).")
        if score<=.75:
            return ("nome_divergente",None),""
        log("grade: nome do executado conferido.")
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
    if counts=="nome_divergente":
        log("Nome divergente — processo ignorado, sem salvar ou protocolar.")
        return "nome_divergente"
    log(f"grade: Relacionamentos={counts[0]}; Atingidas={counts[1]}")
    if counts!=(0,0):
        log("grade: pelo menos um indicador diferente de zero; rotina Com relacionamento identificada.")
        return "com_relacionamento"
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
    # Snapshot before requesting the PDF, not after the browser may download it.
    from salvamento_pdf import observar_downloads
    downloads=observar_downloads(expected,destination)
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
    # Snapshot browser tabs before generating the certificate, as in receipts.
    def tabs():
        result=[]
        for item in window.descendants(control_type="TabItem"):
            try:
                if item.is_visible():
                    result.append(item)
            except Exception:
                continue
        return result
    before=tabs()
    before_ids={tuple(t.element_info.runtime_id or ()) for t in before}
    if not before_ids or () in before_ids:
        raise RuntimeError("certidão: abas do Edge não identificadas antes da geração.")
    def finish():
        # Do not close the SISBAJUD tab or advance if the PDF cannot be verified.
        from pypdf import PdfReader
        with destination.open("rb") as stream:
            pdf=PdfReader(stream)
            text=" ".join(p.extract_text() or "" for p in pdf.pages)
        if "certidao de impossibilidade de protocolo" not in norm(text):
            raise RuntimeError("certidão: tipo do PDF salvo não conferido.")
        pattern=r"(?<![0-9])"+r"[.\-/\s]*".join(re.escape(d) for d in expected)+r"(?![0-9])"
        if not re.search(pattern,text):
            raise RuntimeError("certidão: CPF/CNPJ do PDF salvo não conferido.")
        log("certidão: conteúdo do PDF salvo conferido.")
        if stop.is_set() or u.GetForegroundWindow()!=ctx[0]:
            raise RuntimeError("certidão: foco alterado antes de fechar a aba.")
        current=tabs()
        selected=[t for t in current if t.is_selected()]
        current_ids={tuple(t.element_info.runtime_id or ()) for t in current}
        if len(selected)!=1 or len(current_ids-before_ids)!=1 or not before_ids.issubset(current_ids) or tuple(selected[0].element_info.runtime_id or ()) not in current_ids-before_ids:
            raise RuntimeError("certidão: nova aba PDF não confirmada; Ctrl+W não enviado.")
        pg.hotkey("ctrl","w")
        log("certidão: aba do PDF fechada.")
        for _ in range(30):
            if stop.wait(.2):
                raise RuntimeError("retorno: interrompido.")
            try:
                if contexto()==ctx and {tuple(t.element_info.runtime_id or ()) for t in tabs()}==before_ids:
                    break
            except ValueError:
                continue
        else:
            raise RuntimeError("retorno: aba original do SISBAJUD não confirmada.")
        from recibo import voltar_minutas
        voltar_minutas(ctx,stop,log,refs)
        return True
    actions_rect=actions.rectangle()
    actions.click_input()
    log("certidão: clique nos três pontos enviado.")
    menu_pause(.20)
    label="gerar certidao de impossibilidade de protocolo"
    def matches_option(value):
        value=norm(value).rstrip("…").rstrip(".").strip()
        return value==label or (value.startswith("gerar certidao de impossibilidade de protoc") and label.startswith(value))
    # Generic menu label crop supplied by the operator (no case data).
    template=cv2.imdecode(np.frombuffer(base64.b64decode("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"),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
    if "gerar_certidao" in refs:
        template=np.asarray(refs["gerar_certidao"].convert("L"))
    def visual_option():
        if template is None:
            raise RuntimeError("certidão: referência visual inválida.")
        w,h=ctx[1]
        left=max(0,actions_rect.left-650)
        top=max(0,actions_rect.top-280)
        right=min(w,actions_rect.right+400)
        bottom=min(h,actions_rect.bottom+280)
        shot=np.asarray(pg.screenshot(region=(left,top,right-left,bottom-top)).convert("L"))
        hits=[]
        for scale in (.8,.9,1,1.1,1.25,1.5):
            ref=cv2.resize(template,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
            rh,rw=ref.shape
            if rh>shot.shape[0] or rw>shot.shape[1]:
                continue
            scores=cv2.matchTemplate(shot,ref,cv2.TM_CCOEFF_NORMED)
            while True:
                _,score,_,(x,y)=cv2.minMaxLoc(scores)
                if score<.88:
                    break
                hits.append((score,left+x+rw//2,top+y+rh//2))
                scores[max(0,y-rh):y+rh+1,max(0,x-rw):x+rw+1]=-1
                if len(hits)>25:
                    raise RuntimeError("certidão: referência visual ambígua.")
        if not hits:
            return None
        hits.sort(reverse=True)
        best=hits[0]
        if any(abs(x-best[1])>35 or abs(y-best[2])>12 for _,x,y in hits):
            raise RuntimeError("certidão: mais de uma opção visual encontrada.")
        return best[1:]
    options=[]
    visual_clicked=False
    for _ in range(20):
        hwnd=menu_context()
        if hwnd is None:
            menu_pause(.15)
            continue
        point=visual_option()
        if point is not None:
            if menu_context()!=hwnd or visual_option()!=point:
                raise RuntimeError("certidão: alvo visual mudou.")
            pg.click(*point)
            log("certidão: opção de geração localizada e clicada por imagem.")
            visual_clicked=True
            break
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
    if not visual_clicked:
        if len(options)!=1:
            raise RuntimeError("certidão: opção de geração não localizada por imagem nem acessibilidade.")
        log("certidão: opção de geração localizada por acessibilidade.")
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
    u.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
    def window_title(hwnd):
        buf=ctypes.create_unicode_buffer(1024)
        u.GetWindowTextW(hwnd,buf,len(buf))
        return buf.value.casefold()
    def active_window():
        hwnd=u.GetForegroundWindow()
        if not hwnd or (pid(hwnd)!=browser_pid and "edge" not in window_title(hwnd)):
            return None,None
        return hwnd,desktop.window(handle=hwnd).wrapper_object()
    # Reference contains only the generic document heading, no case data.
    heading=cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAdIAAAAWAQAAAABcFSCNAAACAklEQVR42sWUz2pTQRjFfzM3NBcMvcGFuKjNLLqWriSFix2koI+RR6i4uYvQTEkX2RnfwEdw4UYQGTFoKBR9A6exC5e3oeANTO64yE1Ni6ss9NvMv+/MzHfOmRGBdeOjZP34gw3x+th1zr2qeqII5nr6J2r6t/QZBD3nAmZAMJkwKZ8JSZ544erFp3Ozj6/bzCX3w5bwLZMSyESJq7stsrprmSy4lpUMrOQb0Cvygor1r3TTkaUAAuAACxg/mVJ0z/OBZZIjwz180n9JavnxnqxfULrkKH335g6RBTJzmOQ9tl1JGrmz4y8vOhu9R44zg0QtC+/UFLWqriehgQWg5sGAAKQtacPmWAugjUQscih9hYtjIDbFkh+9wuwQLuChhiHIEmIMCIctYa4IFo8b7jF/BkABJ0BMqW9rpOGyuRhUDZdDsXGl9LUslIBnNN+5hbUUKAi+1DlEjhrsBHG05aK3y6zHQBfMTetJCTQ0oF4vTdasW1QnYkFjSBclG/YjcvCVYCAJGmlv7GfilfuTr64YUHAKHILELcQvZ7+8w1e2/DClufCE7zuGEBRAuxhTTtvj74pijBQTLUUOI82DAwbzGKmQo6d3n6v5AZIBm5ccM0ECfs+QqNmrCXLPIDEGMhCGZkxUvQtOaloTA5GDzrLEbbVL3NhVxqJ2Ef/93/i32N/6NcTmBFbFjgAAAABJRU5ErkJggg=="),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
    if "titulo_certidao" in refs:
        heading=np.asarray(refs["titulo_certidao"].convert("L"))
    def heading_visible():
        if heading is None:
            return None
        shot=np.asarray(pg.screenshot().convert("L"))
        shot=cv2.threshold(shot,150,255,cv2.THRESH_BINARY)[1]
        for scale in np.arange(.65,1.56,.025):
            ref=cv2.resize(heading,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
            ref=cv2.threshold(ref,150,255,cv2.THRESH_BINARY)[1]
            if ref.shape[0]>shot.shape[0] or ref.shape[1]>shot.shape[1]:
                continue
            _,score,_,point=cv2.minMaxLoc(cv2.matchTemplate(shot,ref,cv2.TM_CCOEFF_NORMED))
            if score>=.80:
                return (point[0]+ref.shape[1]//2,point[1]+ref.shape[0]//2)
        return None
    heading_point=None
    for _ in range(50):
        if stop.wait(.3):
            raise RuntimeError("certidão: interrompida.")
        pdf_hwnd,active=active_window()
        if active is None:
            continue
        title=active.window_text().casefold()
        heading_point=heading_visible()
        if heading_point is not None and u.GetForegroundWindow()==pdf_hwnd:
            log("certidão: título do documento reconhecido visualmente.")
            break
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
    if heading_point is not None:
        pg.click(*heading_point)
        if stop.wait(.15) or u.GetForegroundWindow()!=pdf_hwnd:
            raise RuntimeError("certidão: foco alterado ao ativar o documento.")
    pdf_pid=pid(pdf_hwnd)
    pdf_owner=u.GetAncestor(pdf_hwnd,3)
    def related(hwnd):
        return bool(hwnd and (pid(hwnd)==pdf_pid or (pdf_owner and u.GetAncestor(hwnd,3)==pdf_owner)))
    def filename_edits(dialog):
        found=[]
        for e in dialog.descendants(control_type="Edit"):
            try:
                if not e.is_visible() or not e.is_enabled():
                    continue
                parent=e
                for _ in range(5):
                    if parent is None:
                        break
                    if (norm(parent.window_text()).replace("&","") in ("nome","nome do arquivo","file name","name")
                            or str(parent.element_info.automation_id) in ("1148","FileNameControlHost","1001")):
                        found.append(e)
                        break
                    parent=parent.parent()
            except Exception:
                continue
        return found
    def save_buttons(dialog):
        return [b for b in dialog.descendants(control_type="Button")
                if b.is_visible() and b.is_enabled() and norm(b.window_text()).replace("&","") in ("salvar","save")]
    def find_dialog():
        # The foreground native Save As dialog can be exposed under a
        # different accessibility root. Do not require its Edit beforehand.
        titles=("salvar como","save as","salvar","save","salvar arquivo","save file")
        hwnd=u.GetForegroundWindow()
        if hwnd and hwnd!=pdf_hwnd and related(hwnd) and norm(window_title(hwnd)) in titles:
            return desktop.window(handle=hwnd).wrapper_object()
        candidates=[]
        for w in desktop.windows():
            try:
                if w.handle!=pdf_hwnd and related(w.handle) and w.is_visible() and norm(w.window_text()) in titles:
                    candidates.append(w)
            except Exception:
                continue
        if len(candidates)>1:
            raise RuntimeError("certidão: mais de um diálogo de salvamento associado ao Edge.")
        return candidates[0] if candidates else None
    if downloads.concluir():
        log("certidão: PDF baixado automaticamente, conferido e salvo na pasta Sem relacionamento.")
        return finish()
    if find_dialog() is not None:
        raise RuntimeError("certidão: já existe um diálogo antes do clique no disquete.")
    # Generic toolbar icon supplied by the operator, without case data.
    save_icon=cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAB8AAAAbCAYAAACEP1QvAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAFpSURBVEhL7ZMxisJAGIWfCxHEWOUGEgQbpwjYWFoFL2FlITmAR7ASEvAQ3iFgkyaFhScQJFVCOuHXQmYrZfMnZiLoZmH94DXvzc9jfmYaRCRRE1/c+E0+5bXwf8sbqq+23W7hui4OhwOPMrTbbdi2jcViAU3TeFwMEckyjUYjGQSBJCLZ6/Vy+c2P41jO53M5m83k6XTKnSmScu1JksCyLG7n6HQ6WC6XICJ4nsfjQpTlP2m1WkjTNONdLhc0m00AgKZpWK1W2Gw2mTOPeKrccRxMJhMIIe4aDoeYTqf3M7qug4gyc49QPjghBPb7PbdLqTrz1M1fTeVyz/My6y7Ser3mY+Xw5891+179fl9GUZTLb4qiSA4Gg8yMSpVvfr1eYRgGt+8YhoHz+cztUiqXv4O/XW6aJna7HbcfEoYhTNPkdiHKf+77PlzXxfF45FEh3W4XjuNgPB7zKIey/J0o1/5OPuW1UGv5N2r9NzWNdoAXAAAAAElFTkSuQmCC"),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
    if "salvar_pdf" in refs:
        save_icon=np.asarray(refs["salvar_pdf"].convert("L"))
    if save_icon is None:
        raise RuntimeError("certidão: referência do disquete inválida.")
    def visual_save():
        shot=np.asarray(pg.screenshot().convert("L"))
        rect=active.rectangle()
        h,w=shot.shape
        x0=max(0,rect.left)
        x1=min(w,rect.right)
        y0=max(0,rect.top)
        y1=min(h,rect.bottom,y0+max(220,int((rect.bottom-rect.top)*.20)))
        area=shot[y0:y1,x0:x1]
        if area.size==0:
            return None
        # Search only the upper toolbar; combine nearby matches across scales.
        hits=[]
        for scale in (.75,.85,1.,1.1,1.25,1.5):
            ref=cv2.resize(save_icon,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
            rh,rw=ref.shape
            if rh>area.shape[0] or rw>area.shape[1]:
                continue
            scores=cv2.matchTemplate(area,ref,cv2.TM_CCOEFF_NORMED)
            for _ in range(8):
                _,score,_,point=cv2.minMaxLoc(scores)
                if score<.90:
                    break
                px,py=point
                hits.append((score,x0+px+rw//2,y0+py+rh//2))
                scores[max(0,py-rh//2):py+rh//2+1,max(0,px-rw//2):px+rw//2+1]=-1
        groups=[]
        for score,x,y in sorted(hits,reverse=True):
            if not any(abs(x-g[1])<=12 and abs(y-g[2])<=12 for g in groups):
                groups.append((score,x,y))
        if len(groups)!=1:
            return None
        return groups[0][1:]
    def accessible_save():
        buttons=[]
        for item in active.descendants(control_type="Button"):
            try:
                if item.is_visible() and item.is_enabled() and norm(item.window_text()) in ("salvar","save","salvar como","save as","salvar pdf","save pdf","salvar uma copia","save a copy","salvar uma copia do pdf","save a copy of the pdf"):
                    rect=item.rectangle()
                    bounds=active.rectangle()
                    if bounds.top<=rect.top<bounds.top+max(220,int((bounds.bottom-bounds.top)*.20)):
                        buttons.append(item)
            except Exception:
                continue
        return buttons[0] if len(buttons)==1 else None
    log("certidão: procurando ícone de disquete na barra do PDF.")
    clicked=False
    for _ in range(12):
        if stop.is_set() or u.GetForegroundWindow()!=pdf_hwnd:
            raise RuntimeError("certidão: foco do PDF alterado antes do clique.")
        point=visual_save()
        if point is not None:
            if stop.wait(.12) or u.GetForegroundWindow()!=pdf_hwnd:
                raise RuntimeError("certidão: foco alterado durante conferência do disquete.")
            second=visual_save()
            if second is not None and abs(point[0]-second[0])<=3 and abs(point[1]-second[1])<=3 and u.GetForegroundWindow()==pdf_hwnd and not stop.is_set():
                pg.click(*second)
                clicked=True
                log("certidão: clique no ícone de disquete enviado por imagem.")
                break
        button=accessible_save()
        if button is not None and not stop.is_set() and u.GetForegroundWindow()==pdf_hwnd:
            button.click_input()
            clicked=True
            log("certidão: clique no botão Salvar enviado por acessibilidade.")
            break
        if stop.wait(.25):
            raise RuntimeError("certidão: interrompida.")
    if not clicked:
        raise RuntimeError("certidão: disquete/Salvar não identificado unicamente; nenhum clique enviado.")
    dialog=None
    for attempt in range(100):
        if stop.wait(.25):
            raise RuntimeError("certidão: interrompida.")
        if downloads.concluir():
            log("certidão: PDF baixado automaticamente, conferido e salvo na pasta Sem relacionamento.")
            return finish()
        dialog=find_dialog()
        if dialog is not None:
            break
    if dialog is None:
        raise RuntimeError("certidão: nenhum diálogo de salvamento nem novo PDF correspondente encontrado em Downloads.")
    dialog_hwnd=dialog.handle
    if u.GetForegroundWindow()!=dialog_hwnd:
        dialog.set_focus()
    if u.GetForegroundWindow()!=dialog_hwnd or stop.is_set():
        raise RuntimeError("certidão: não foi possível ativar o diálogo de salvamento.")
    log("certidão: diálogo de salvamento localizado e ativado.")
    def guard_dialog():
        if stop.is_set() or u.GetForegroundWindow()!=dialog_hwnd or destination.exists():
            raise RuntimeError("certidão: diálogo alterado ou destino já existente.")
    guard_dialog()
    edits=filename_edits(dialog)
    if len(edits)!=1:
        # Windows common file dialog: Alt+N focuses the localized Name field.
        # Only accept a focused Edit inside this verified dialog.
        pg.hotkey("alt","n")
        if stop.wait(.15):
            raise RuntimeError("certidão: interrompida.")
        guard_dialog()
        edits=[]
        for e in dialog.descendants(control_type="Edit"):
            try:
                if e.is_visible() and e.is_enabled() and e.has_keyboard_focus():
                    edits.append(e)
            except Exception:
                continue
    if len(edits)!=1:
        raise RuntimeError("certidão: campo Nome não identificado unicamente no diálogo.")
    edit=edits[0]
    edit.set_focus()
    guard_dialog()
    if not edit.has_keyboard_focus():
        raise RuntimeError("certidão: campo Nome não recebeu foco.")
    # Paste an absolute path rather than browsing folders or retaining UUID.
    previous=pyperclip.paste()
    try:
        pyperclip.copy(str(destination))
        guard_dialog()
        pg.hotkey("ctrl","a")
        pg.hotkey("ctrl","v")
        if stop.wait(.20):
            raise RuntimeError("certidão: interrompida.")
        guard_dialog()
        if edit.get_value()!=str(destination):
            raise RuntimeError("certidão: caminho completo não conferido no campo Nome.")
    finally:
        pyperclip.copy(previous)
    log("certidão: caminho completo da pasta do robô preenchido e conferido.")
    saves=save_buttons(dialog)
    guard_dialog()
    if len(saves)!=1:
        raise RuntimeError("certidão: botão Salvar não identificado unicamente.")
    saves[0].click_input()
    log("certidão: clique em Salvar enviado; verificando arquivo no destino.")
    for _ in range(80):
        if stop.wait(.25):
            raise RuntimeError("certidão: interrompida.")
        if destination.is_file():
            try:
                with destination.open("rb") as file:
                    if file.read(5)==b"%PDF-":
                        log("certidão: PDF localizado na pasta Sem relacionamento.")
                        return finish()
            except OSError:
                pass
    raise RuntimeError("certidão: PDF não confirmado no destino.")
