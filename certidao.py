"""Certidão de impossibilidade: somente quando a grade confirma 0/0.
Arquivos e dados processuais ficam locais.
"""
from pathlib import Path
import re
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
    name=norm(values[3])
    def locate():
        headers={}
        for item in window.descendants():
            try:
                if item.element_info.control_type not in ("HeaderItem","Text") or not item.is_visible():
                    continue
                label=norm(item.window_text())
                if label in ("relacionamentos","atingidas","acoes"):
                    rect=item.rectangle()
                    headers.setdefault(label,set()).add((rect.left,rect.right))
            except Exception:
                continue
        if any(len(headers.get(k,set()))!=1 for k in ("relacionamentos","atingidas","acoes")):
            return None
        bands={k:sum(next(iter(v)))/2 for k,v in headers.items()}
        rows=[]
        for item in window.descendants(control_type="DataItem"):
            try:
                if not item.is_visible():
                    continue
                texts=[t.window_text() for t in item.descendants(control_type="Text") if t.is_visible()]
                texts.append(item.window_text())
                if not any(digits(t)==expected for t in texts) or not any(norm(t)==name for t in texts):
                    continue
                rows.append(item)
            except Exception:
                continue
        if len(rows)!=1:
            return None
        row=rows[0]
        buttons=[b for b in row.descendants(control_type="Button") if b.is_visible()]
        def nearest(column):
            x=bands[column]
            ordered=sorted(buttons,key=lambda b:abs((b.rectangle().left+b.rectangle().right)/2-x))
            if not ordered:
                return None
            first=ordered[0]
            distance=abs((first.rectangle().left+first.rectangle().right)/2-x)
            if distance>80 or (len(ordered)>1 and abs((ordered[1].rectangle().left+ordered[1].rectangle().right)/2-x)==distance):
                return None
            return first
        rel,ati,actions=[nearest(k) for k in ("relacionamentos","atingidas","acoes")]
        if rel is None or ati is None or actions is None:
            return None
        if len({tuple(b.element_info.runtime_id or ()) for b in (rel,ati,actions)})!=3:
            return None
        counts=[b.window_text().strip() for b in (rel,ati)]
        if not all(re.fullmatch(r"[0-9]+",v) for v in counts):
            return None
        return tuple(map(int,counts)),actions
    log("certidão: procurando indicadores na grade do executado")
    check()
    pg.hotkey("ctrl","end", _pause=False)
    check()
    pg.scroll(-150, _pause=False)
    wait(.10)
    # Complete the initial descent before querying the accessibility tree.
    # Avoid repeated full-tree scans interleaved with small scroll steps.
    for step in range(3):
        check()
        result=locate()
        if result is not None:
            break
        if step<2:
            pg.scroll(-100, _pause=False)
            wait(.10)
    else:
        raise RuntimeError("certidão: grade ou indicadores não identificados com segurança.")
    counts,actions=result
    log(f"grade: Relacionamentos={counts[0]}; Atingidas={counts[1]}")
    if counts!=(0,0):
        return False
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
    actions.click_input()
    wait(.4)
    label="gerar certidao de impossibilidade de protocolo"
    options=[]
    for item in window.descendants():
        try:
            if item.element_info.control_type in ("MenuItem","Button","ListItem") and item.is_visible() and item.is_enabled() and norm(item.window_text())==label:
                options.append(item)
        except Exception:
            continue
    if len(options)!=1:
        raise RuntimeError("certidão: opção de geração não identificada unicamente.")
    check()
    options[0].click_input()
    log("certidão: geração solicitada; aguardando visualizador PDF.")
    # A new Edge tab can change the window title. Only save an explicitly
    # identified PDF viewer; never Ctrl+S on the SISBAJUD HTML page.
    import time
    for _ in range(30):
        if stop.wait(.3):
            raise RuntimeError("certidão: interrompida.")
        active=desktop.get_active()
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
    if stop.is_set():
        raise RuntimeError("certidão: interrompida.")
    pg.hotkey("ctrl","s")
    log("certidão: Ctrl+S enviado.")
    for _ in range(30):
        if stop.wait(.2):
            raise RuntimeError("certidão: interrompida.")
        dialog=desktop.get_active()
        if norm(dialog.window_text()) in ("salvar como","save as"):
            break
    else:
        raise RuntimeError("certidão: diálogo Salvar como não localizado.")
    edits=[e for e in dialog.descendants(control_type="Edit") if e.is_visible() and e.is_enabled() and norm(e.window_text()) in ("nome do arquivo","file name")]
    if len(edits)!=1:
        raise RuntimeError("certidão: campo Nome do arquivo não identificado.")
    edits[0].set_edit_text(str(destination))
    saves=[b for b in dialog.descendants(control_type="Button") if b.is_visible() and b.is_enabled() and norm(b.window_text()).replace("&","") in ("salvar","save")]
    if len(saves)!=1 or stop.is_set() or destination.exists():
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
