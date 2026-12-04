"""Preenchimento de uma minuta, sem salvar ou protocolar.
Seletores de lista exigem opção exata identificável por acessibilidade.
"""
import time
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
            a=name.strip().casefold()
            b=str(text).strip().casefold()
            return a==b or (allow_code and (a.startswith(b+" -") or a.startswith(b+" –")))
        for _ in range(10):
            check()
            found=[]
            for item in window.descendants():
                try:
                    if item.element_info.control_type in ("ListItem","MenuItem","DataItem") and item.is_visible() and item.is_enabled() and matches(item.window_text()):
                        found.append(item)
                except Exception:
                    continue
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
        exact_option(text,allow_code)
        log(key+": opção selecionada")
    click("nova")
    wait(1.2)
    procurar(refs["cadastro"],ctx,stop,scroll=False)
    combo("juiz",values[0])
    combo("vara","76834",allow_code=True)
    field("processo",digits(values[1]))
    combo("natureza","Execução fiscal",search=False)
    field("exequente",values[2])
    field("documento",digits(values[4]))
    # Inclusion can trigger a real institutional lookup. Leave that action
    # and amount application to the authorized operator, after checking identity.
    log("Documento digitado. Confira e inclua o executado manualmente.")
    log("Valor da CDA para conferência: R$ "+format(parse_money(values[5]),".2f").replace(".",","))
