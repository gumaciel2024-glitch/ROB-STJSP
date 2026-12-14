"""Recibo pós-protocolo e retorno à lista. Dados e PDFs exclusivamente locais."""
from pathlib import Path
import re
import base64
import ctypes
from ctypes import wintypes
import cv2
import numpy as np
import pyautogui as pg
import pyperclip
from pywinauto import Desktop
from certidao import norm
from planilha import digits
from motor import contexto, procurar, clique_navegacao

def destino_recibo(values):
    process=digits(values[1])
    if len(process)!=20:
        raise ValueError("recibo: número de processo inválido.")
    filename=f"{process[:7]}-{process[7:9]}.{process[9:13]}.{process[13]}.{process[14:16]}.{process[16:]}.pdf"
    return Path(__file__).resolve().parent/"Com relacionamento"/filename

def conferir_recibo(path,values):
    try:
        from pypdf import PdfReader
        with path.open("rb") as stream:
            reader=PdfReader(stream)
            text=" ".join(p.extract_text() or "" for p in reader.pages)
        if "recibo de protocolamento de bloqueio de valores" not in norm(text):
            return False
        for expected in (digits(values[1]),digits(values[4])):
            pattern=r"(?<![0-9])"+r"[.\-/\s]*".join(re.escape(d) for d in expected)+r"(?![0-9])"
            if not re.search(pattern,text):
                return False
        return True
    except Exception:
        return False

def gerar_recibo(values,ctx,stop,log,refs):
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("recibo: janela alterada ou execução interrompida.")
    destination=destino_recibo(values)
    destination.parent.mkdir(exist_ok=True)
    if destination.exists():
        raise RuntimeError("recibo: arquivo existente; não sobrescrever.")
    desktop=Desktop(backend="uia")
    window=desktop.window(handle=ctx[0])
    expected=digits(values[4])
    from salvamento_pdf import observar_downloads
    downloads=observar_downloads(expected,destination, titulo="recibo de protocolamento de bloqueio de valores", processo=digits(values[1]))
    log("recibo: aguardando ordem judicial efetivamente protocolada.")
    for _ in range(60):
        check()
        labels=[]
        buttons=[]
        for item in window.descendants():
            try:
                if not item.is_visible():
                    continue
                label=norm(item.window_text())
                labels.append(label)
                if item.element_info.control_type=="Button" and label=="gerar recibo" and item.is_enabled():
                    buttons.append(item)
            except Exception:
                continue
        if ("dados da ordem judicial de bloqueio de valores" in labels
                and any(digits(t)==digits(values[1]) for t in labels)
                and any("numero do protocolo" in t for t in labels)
                and any("data/hora do protocolamento" in t for t in labels)
                and len(buttons)==1):
            break
        if stop.wait(.4):
            raise RuntimeError("recibo: interrompido.")
    else:
        raise RuntimeError("recibo: ordem judicial não confirmada; não repetir protocolo automaticamente.")
    log("recibo: ordem judicial e processo conferidos.")
    # Require a new selected tab before allowing Ctrl+W later.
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
        raise RuntimeError("recibo: abas do Edge não identificadas.")
    if "gerar_recibo" in refs:
        point,_=procurar(refs["gerar_recibo"],ctx,stop)
        rect=buttons[0].rectangle()
        if not (rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom):
            raise RuntimeError("recibo: imagem não corresponde ao botão Gerar Recibo.")
    check()
    buttons[0].click_input()
    log("recibo: clique em Gerar Recibo enviado.")
    u=ctypes.windll.user32
    u.GetForegroundWindow.restype=wintypes.HWND
    u.GetAncestor.argtypes=[wintypes.HWND,wintypes.UINT]
    u.GetAncestor.restype=wintypes.HWND
    saved=_salvar_recibo(values,ctx,stop,log,refs,desktop,u,destination,downloads)
    if not saved or not conferir_recibo(destination,values):
        raise RuntimeError("recibo: arquivo não conferido; não repetir protocolo.")
    log("recibo: PDF conferido no destino Com relacionamento.")
    if stop.is_set() or u.GetForegroundWindow()!=ctx[0]:
        raise RuntimeError("recibo: foco alterado antes de fechar aba.")
    current=tabs()
    selected=[t for t in current if t.is_selected()]
    current_ids={tuple(t.element_info.runtime_id or ()) for t in current}
    if len(selected)!=1 or len(current_ids-before_ids)!=1 or not before_ids.issubset(current_ids) or tuple(selected[0].element_info.runtime_id or ()) not in current_ids-before_ids:
        raise RuntimeError("recibo: nova aba PDF não confirmada; Ctrl+W não enviado.")
    pg.hotkey("ctrl","w")
    log("recibo: aba do PDF fechada.")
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
    voltar_minutas(ctx,stop,log,refs)

def voltar_minutas(ctx,stop,log,refs):
    for key in ("menu_sisbajud","menu_minuta"):
        clique_navegacao(refs[key],ctx,stop)
        log("retorno: clique em "+key+" enviado.")
        if stop.wait(.6):
            raise RuntimeError("retorno: interrompido.")
    for _ in range(30):
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("retorno: janela alterada.")
        try:
            procurar(refs["nova"],ctx,stop)
            log("retorno: tela inicial confirmada pelo botão + Nova.")
            return
        except ValueError:
            if stop.wait(.3):
                break
    raise RuntimeError("retorno: tela inicial não confirmada.")

def _salvar_recibo(values,ctx,stop,log,refs,desktop,u,destination,downloads):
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
        if not hwnd or hwnd!=ctx[0] or pid(hwnd)!=browser_pid:
            return None,None
        return hwnd,desktop.window(handle=hwnd).wrapper_object()
    # Reference contains only the generic document heading, no case data.
    heading=np.asarray(refs["titulo_recibo"].convert("L"))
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
            raise RuntimeError("recibo: interrompida.")
        pdf_hwnd,active=active_window()
        if active is None:
            continue
        title=active.window_text().casefold()
        heading_point=heading_visible()
        if heading_point is not None and u.GetForegroundWindow()==pdf_hwnd:
            log("recibo: título do documento reconhecido visualmente.")
            break
    else:
        raise RuntimeError("recibo: visualizador PDF não confirmado; salvamento não acionado.")
    if stop.is_set() or u.GetForegroundWindow()!=pdf_hwnd:
        raise RuntimeError("recibo: foco do PDF alterado.")
    log("recibo: visualizador PDF confirmado.")
    if heading_point is not None:
        pg.click(*heading_point)
        if stop.wait(.15) or u.GetForegroundWindow()!=pdf_hwnd:
            raise RuntimeError("recibo: foco alterado ao ativar o documento.")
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
            raise RuntimeError("recibo: mais de um diálogo de salvamento associado ao Edge.")
        return candidates[0] if candidates else None
    if downloads.concluir() and conferir_recibo(destination,values):
        log("recibo: PDF baixado automaticamente, conferido e salvo na pasta Com relacionamento.")
        return True
    if find_dialog() is not None:
        raise RuntimeError("recibo: já existe um diálogo antes do clique no disquete.")
    # Generic toolbar icon supplied by the operator, without case data.
    save_icon=cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAB8AAAAbCAYAAACEP1QvAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAFpSURBVEhL7ZMxisJAGIWfCxHEWOUGEgQbpwjYWFoFL2FlITmAR7ASEvAQ3iFgkyaFhScQJFVCOuHXQmYrZfMnZiLoZmH94DXvzc9jfmYaRCRRE1/c+E0+5bXwf8sbqq+23W7hui4OhwOPMrTbbdi2jcViAU3TeFwMEckyjUYjGQSBJCLZ6/Vy+c2P41jO53M5m83k6XTKnSmScu1JksCyLG7n6HQ6WC6XICJ4nsfjQpTlP2m1WkjTNONdLhc0m00AgKZpWK1W2Gw2mTOPeKrccRxMJhMIIe4aDoeYTqf3M7qug4gyc49QPjghBPb7PbdLqTrz1M1fTeVyz/My6y7Ser3mY+Xw5891+179fl9GUZTLb4qiSA4Gg8yMSpVvfr1eYRgGt+8YhoHz+cztUiqXv4O/XW6aJna7HbcfEoYhTNPkdiHKf+77PlzXxfF45FEh3W4XjuNgPB7zKIey/J0o1/5OPuW1UGv5N2r9NzWNdoAXAAAAAElFTkSuQmCC"),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
    if "salvar_pdf" in refs:
        save_icon=np.asarray(refs["salvar_pdf"].convert("L"))
    if save_icon is None:
        raise RuntimeError("recibo: referência do disquete inválida.")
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
    log("recibo: procurando ícone de disquete na barra do PDF.")
    clicked=False
    for _ in range(12):
        if stop.is_set() or u.GetForegroundWindow()!=pdf_hwnd:
            raise RuntimeError("recibo: foco do PDF alterado antes do clique.")
        point=visual_save()
        if point is not None:
            if stop.wait(.12) or u.GetForegroundWindow()!=pdf_hwnd:
                raise RuntimeError("recibo: foco alterado durante conferência do disquete.")
            second=visual_save()
            if second is not None and abs(point[0]-second[0])<=3 and abs(point[1]-second[1])<=3 and u.GetForegroundWindow()==pdf_hwnd and not stop.is_set():
                pg.click(*second)
                clicked=True
                log("recibo: clique no ícone de disquete enviado por imagem.")
                break
        button=accessible_save()
        if button is not None and not stop.is_set() and u.GetForegroundWindow()==pdf_hwnd:
            button.click_input()
            clicked=True
            log("recibo: clique no botão Salvar enviado por acessibilidade.")
            break
        if stop.wait(.25):
            raise RuntimeError("recibo: interrompida.")
    if not clicked:
        raise RuntimeError("recibo: disquete/Salvar não identificado unicamente; nenhum clique enviado.")
    dialog=None
    for attempt in range(100):
        if stop.wait(.25):
            raise RuntimeError("recibo: interrompida.")
        if downloads.concluir() and conferir_recibo(destination,values):
            log("recibo: PDF baixado automaticamente, conferido e salvo na pasta Com relacionamento.")
            return True
        dialog=find_dialog()
        if dialog is not None:
            break
    if dialog is None:
        raise RuntimeError("recibo: nenhum diálogo de salvamento nem novo PDF correspondente encontrado em Downloads.")
    dialog_hwnd=dialog.handle
    if u.GetForegroundWindow()!=dialog_hwnd:
        dialog.set_focus()
    if u.GetForegroundWindow()!=dialog_hwnd or stop.is_set():
        raise RuntimeError("recibo: não foi possível ativar o diálogo de salvamento.")
    log("recibo: diálogo de salvamento localizado e ativado.")
    def guard_dialog():
        if stop.is_set() or u.GetForegroundWindow()!=dialog_hwnd or destination.exists():
            raise RuntimeError("recibo: diálogo alterado ou destino já existente.")
    guard_dialog()
    edits=filename_edits(dialog)
    if len(edits)!=1:
        # Windows common file dialog: Alt+N focuses the localized Name field.
        # Only accept a focused Edit inside this verified dialog.
        pg.hotkey("alt","n")
        if stop.wait(.15):
            raise RuntimeError("recibo: interrompida.")
        guard_dialog()
        edits=[]
        for e in dialog.descendants(control_type="Edit"):
            try:
                if e.is_visible() and e.is_enabled() and e.has_keyboard_focus():
                    edits.append(e)
            except Exception:
                continue
    if len(edits)!=1:
        raise RuntimeError("recibo: campo Nome não identificado unicamente no diálogo.")
    edit=edits[0]
    edit.set_focus()
    guard_dialog()
    if not edit.has_keyboard_focus():
        raise RuntimeError("recibo: campo Nome não recebeu foco.")
    # Paste an absolute path rather than browsing folders or retaining UUID.
    previous=pyperclip.paste()
    try:
        pyperclip.copy(str(destination))
        guard_dialog()
        pg.hotkey("ctrl","a")
        pg.hotkey("ctrl","v")
        if stop.wait(.20):
            raise RuntimeError("recibo: interrompida.")
        guard_dialog()
        if edit.get_value()!=str(destination):
            raise RuntimeError("recibo: caminho completo não conferido no campo Nome.")
    finally:
        pyperclip.copy(previous)
    log("recibo: caminho completo da pasta do robô preenchido e conferido.")
    saves=save_buttons(dialog)
    guard_dialog()
    if len(saves)!=1:
        raise RuntimeError("recibo: botão Salvar não identificado unicamente.")
    saves[0].click_input()
    log("recibo: clique em Salvar enviado; verificando arquivo no destino.")
    for _ in range(80):
        if stop.wait(.25):
            raise RuntimeError("recibo: interrompida.")
        if destination.is_file():
            try:
                with destination.open("rb") as file:
                    if file.read(5)==b"%PDF-" and conferir_recibo(destination,values):
                        log("recibo: PDF localizado na pasta Com relacionamento.")
                        return True
            except OSError:
                pass
    raise RuntimeError("recibo: PDF não confirmado no destino.")
