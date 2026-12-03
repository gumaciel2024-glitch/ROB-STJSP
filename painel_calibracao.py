"""Painel de calibração e testes de cliques. Nenhum salvamento ou protocolo."""
import ctypes
from ctypes import wintypes
import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui as pg
from calibracao import select_region
from reconhecimento import locate_unique

TARGETS = (
    ("nova", "+ Nova", "pendentes"),
    ("cadastro", "Título da tela de cadastro", "cadastro"),
    ("juiz", "Juiz solicitante", "cadastro"),
    ("vara", "Vara/Juízo", "cadastro"),
    ("processo", "Número do processo", "cadastro"),
    ("natureza", "Tipo/natureza da ação", "cadastro"),
    ("exequente", "Nome do exequente", "cadastro"),
    ("documento", "CPF/CNPJ do executado", "cadastro"),
    ("incluir", "Botão de inclusão do executado", "cadastro"),
    ("valor", "Valor do bloqueio", "cadastro"),
    ("aplicar", "Botão de aplicação do valor", "cadastro"),
)
# Only navigation and harmless field focus are enabled in the live click test.
LIVE_CLICK = {"nova","juiz","vara","processo","natureza","exequente","documento","valor"}

def main():
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextW.argtypes = [wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
    pg.FAILSAFE = True
    root = tk.Tk()
    root.title("ROB-STJSP | Calibração 0.6.0")
    root.geometry("920x620")
    refs = {}
    busy = False
    pending = None
    status = tk.StringVar(value="Capture somente elementos genéricos, sem dados pessoais.")
    selected = tk.StringVar(value="nova")
    states = {key:tk.StringVar(value="A calibrar") for key,_,_ in TARGETS}

    def context():
        hwnd = user32.GetForegroundWindow()
        title = ctypes.create_unicode_buffer(1024)
        user32.GetWindowTextW(hwnd,title,len(title))
        t = title.value.casefold()
        if "sisbajud" not in t or "edge" not in t:
            raise ValueError("Janela SISBAJUD no Edge não identificada.")
        return hwnd, title.value, tuple(pg.size())

    def restore(message):
        nonlocal busy, pending
        pending = None
        busy = False
        root.deiconify()
        status.set(message)

    def delay(action):
        nonlocal busy,pending
        if busy:
            return
        busy = True
        root.iconify()
        def call():
            nonlocal pending
            pending = None
            try:
                action()
            except Exception as e:
                restore("Cancelado: "+str(e))
        pending = root.after(5000,call)

    def stop():
        if pending is not None:
            root.after_cancel(pending)
            restore("Interrompido.")

    def capture(key):
        if busy:
            return
        def action():
            ctx = context()
            shot = pg.screenshot()
            def done(region):
                if region is None:
                    restore("Captura cancelada.")
                    return
                refs[key] = (region,ctx)
                states[key].set("Calibrado")
                restore("Referência capturada em memória.")
            select_region(root,shot,done)
        delay(action)

    def find(key,ctx,screen):
        if key not in refs:
            raise ValueError("Calibre o alvo: "+key)
        image, saved = refs[key]
        if ctx[0]!=saved[0] or ctx[2]!=saved[2]:
            raise ValueError("Janela ou resolução diferente da calibração.")
        return locate_unique(screen,image)

    def validate_or_click(click):
        key = selected.get()
        if key not in refs:
            messagebox.showinfo("Calibração","Capture primeiro a imagem do alvo.")
            return
        if click and key not in LIVE_CLICK:
            messagebox.showinfo("Teste","Este alvo está disponível apenas para reconhecimento nesta versão.")
            return
        if click and not messagebox.askokcancel("Confirmar","Confirma que o alvo é somente o elemento indicado e que está autorizado a testar um único clique?"):
            return
        def action():
            ctx = context()
            shot = pg.screenshot()
            stage = dict((k,s) for k,_,s in TARGETS)[key]
            if stage=="cadastro" and key!="cadastro":
                find("cadastro",ctx,shot)
            point,score = find(key,ctx,shot)
            if click:
                pg.moveTo(*point,duration=0.5)
                if context()!=ctx:
                    raise ValueError("Janela mudou.")
                fresh=pg.screenshot()
                if stage=="cadastro":
                    find("cadastro",ctx,fresh)
                again,_=find(key,ctx,fresh)
                if again!=point or tuple(pg.position())!=point or context()!=ctx:
                    raise ValueError("Alvo mudou.")
                pg.click(clicks=1)
            states[key].set("Validado visualmente")
            restore(("Clique único enviado" if click else "Alvo localizado")+f" ({score:.3f}). Confira o resultado.")
        delay(action)

    ttk.Label(root,text="Calibração e testes de navegação",font=("Segoe UI",18,"bold")).pack(pady=12)
    ttk.Label(root,text="Após clicar em Capturar, volte ao Edge em 5 s. Arraste sobre o alvo na imagem. Esc cancela.").pack()
    frame = ttk.Frame(root,padding=12)
    frame.pack(fill="both",expand=True)
    for row,(key,label,stage) in enumerate(TARGETS):
        ttk.Radiobutton(frame,text=label,value=key,variable=selected).grid(row=row,column=0,sticky="w",pady=3)
        ttk.Label(frame,textvariable=states[key],width=24).grid(row=row,column=1,padx=12)
        ttk.Button(frame,text="Capturar",command=lambda k=key:capture(k)).grid(row=row,column=2,padx=5)
    controls=ttk.Frame(root)
    controls.pack(pady=6)
    ttk.Button(controls,text="Validar alvo selecionado",command=lambda:validate_or_click(False)).pack(side="left",padx=4)
    ttk.Button(controls,text="Testar clique selecionado",command=lambda:validate_or_click(True)).pack(side="left",padx=4)
    ttk.Button(controls,text="Parar",command=stop).pack(side="left",padx=4)
    ttk.Label(root,textvariable=status,wraplength=870).pack(pady=8)
    ttk.Label(root,text="Emergência: mouse no canto superior esquerdo. Sem preenchimento, inclusão, aplicação de valor ou protocolo.").pack(pady=4)
    root.mainloop()

if __name__=="__main__":
    main()
