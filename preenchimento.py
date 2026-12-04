"""Preenchimento de uma minuta, sem salvar ou protocolar.
Seletores de lista exigem opção exata identificável por acessibilidade.
"""
import time
import unicodedata
import pyautogui as pg
import pyperclip
from pywinauto import Desktop
from motor import contexto, procurar
from planilha import digits, parse_money, validate

def preencher(refs, values, ctx, stop, log):
    if validate(values):
        raise ValueError("Registro inválido.")
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("Execução interrompida ou janela alterada.")
    def wait(seconds):
        if stop.wait(seconds):
            raise RuntimeError("Interrompido.")
        check()
    def click(key):
        check()
        point,score=procurar(refs[key],ctx,stop,scroll=True)
        pg.moveTo(*point,duration=.3)
        check()
        again,_=procurar(refs[key],ctx,stop)
        if again!=point or tuple(pg.position())!=point:
            raise RuntimeError("Alvo mudou: "+key)
        check()
        pg.click()
        wait(.4)
        log(key+": clique enviado")
    def paste(text):
        check()
        previous=pyperclip.paste()
        try:
            pyperclip.copy(str(text))
            check()
            pg.hotkey("ctrl","v")
            wait(.5)
        finally:
            pyperclip.copy(previous)
    def exact_option(text, allow_code=False):
        # Do not guess by pressing Enter or selecting the first result.
        check()
        window=Desktop(backend="uia").window(handle=ctx[0])
        def matches(name):
            def norm(value):
                return " ".join("".join(c for c in unicodedata.normalize("NFKD", str(value).casefold()) if not unicodedata.combining(c)).split())
            a=norm(name)
            b=norm(text)
            return a==b or (allow_code and (a.startswith(b+" -") or a.startswith(b+" –")))
        for _ in range(20):
            check()
            found=[]
            fallback=[]
            for item in window.descendants():
                try:
                    if not item.is_visible() or not item.is_enabled() or not matches(item.window_text()):
                        continue
                    kind=item.element_info.control_type
                    if kind in ("ListItem","MenuItem","DataItem","Button"):
                        found.append(item)
                    elif kind in ("Text","Custom"):
                        # Some autocomplete widgets expose a text child inside an option.
                        parent=item.parent()
                        if parent and parent.element_info.control_type in ("ListItem","MenuItem","DataItem","Button") and parent.is_visible() and parent.is_enabled():
                            fallback.append(parent)
                except Exception:
                    continue
            candidates=found+fallback
            unique={}
            for item in candidates:
                info=item.element_info
                unique[tuple(info.runtime_id or ()) or (str(item.rectangle()),item.window_text())]=item
            found=list(unique.values())
            if len(found)>1:
                raise RuntimeError("Opção ambígua: "+str(text))
            if len(found)==1:
                check()
                found[0].click_input()
                wait(.5)
                return
            wait(.4)
        raise RuntimeError("Opção exata não identificada: "+str(text))
    def field(key,text):
        click(key)
        paste(text)
        log(key+": preenchido; conferir na tela")
    def combo(key,text,search=True,allow_code=False):
        click(key)
        if search:
            paste(text)
        log(key+": aguardando opção correspondente")
        exact_option(text,allow_code)
        log(key+": opção selecionada")
    click("nova")
    wait(1.2)
    procurar(refs["cadastro"],ctx,stop,scroll=False)
    combo("juiz",values[0])
    log("Magistrado selecionado; iniciando próximo campo: Vara/Juízo")
    combo("vara","76834",allow_code=True)
    field("processo",digits(values[1]))
    combo("natureza","Execução fiscal",search=False)
    field("exequente",values[2])
    field("documento",digits(values[4]))
    # Inclusion can trigger a real institutional lookup. Leave that action
    # and amount application to the authorized operator, after checking identity.
    log("Documento digitado. Confira e inclua o executado manualmente.")
    log("Valor da CDA para conferência: R$ "+format(parse_money(values[5]),".2f").replace(".",","))
