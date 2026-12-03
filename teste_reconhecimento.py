"""Teste supervisionado de navegação; não preenche, salva ou protocola."""
import ctypes
from ctypes import wintypes
import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui as pg
from reconhecimento import locate_unique

def main():
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextW.argtypes = [wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
    pg.FAILSAFE = True
    root = tk.Tk()
    root.title("ROB-STJSP | Reconhecimento 0.5.0")
    root.geometry("650x390")
    status = tk.StringVar(value="Aprenda o botão + Nova uma vez nesta sessão.")
    reference = None
    context = None
    pending = None
    corner = None
    def active():
        hwnd = user32.GetForegroundWindow()
        buf = ctypes.create_unicode_buffer(1024)
        user32.GetWindowTextW(hwnd,buf,len(buf))
        return hwnd,buf.value
    def check():
        hwnd,title = active()
        if "sisbajud" not in title.casefold() or "edge" not in title.casefold():
            raise ValueError("Abra a tela correta do SISBAJUD no Edge.")
        return hwnd,title,tuple(pg.size())
    def stop():
        nonlocal pending
        if pending is not None:
            root.after_cancel(pending)
            pending = None
        status.set("Interrompido.")
    def countdown(action,label):
        nonlocal pending
        stop()
        def tick(n):
            nonlocal pending
            pending = None
            if n:
                status.set(f"{label}: {n}s")
                pending = root.after(1000,lambda:tick(n-1))
            else:
                try:
                    action()
                except Exception as exc:
                    status.set(f"Cancelado: {exc}")
        tick(5)
    def first():
        nonlocal corner,reference,context
        reference = None
        corner = None
        context = check()
        corner = tuple(pg.position())
        status.set("Primeiro canto registrado. Capture o canto inferior direito.")
    def second():
        nonlocal reference
        reference = None
        if corner is None or check() != context:
            raise ValueError("Capture novamente os dois cantos na mesma janela.")
        x,y = corner
        u,v = pg.position()
        if not (0<=x<u<=context[2][0] and 0<=y<v<=context[2][1] and 20<=u-x<=250 and 12<=v-y<=100):
            raise ValueError("Selecione apenas o retângulo do botão + Nova.")
        reference = pg.screenshot(region=(x,y,u-x,v-y))
        status.set("Referência em memória. Pronto para procurar automaticamente.")
    def run():
        if reference is None:
            messagebox.showinfo("Referência","Capture os dois cantos do botão primeiro.")
            return
        if not messagebox.askokcancel("Confirmar","Confirma que a referência contém somente + Nova e que possui autorização para testar a navegação?"):
            return
        def click():
            if check()!=context:
                raise ValueError("Janela ou resolução mudou.")
            point,score = locate_unique(pg.screenshot(),reference)
            pg.moveTo(*point,duration=0.5)
            if check()!=context:
                raise ValueError("Janela mudou.")
            # Revalidar localização depois do movimento; se houver alteração visual, cancelar.
            again,_ = locate_unique(pg.screenshot(),reference)
            if again!=point or tuple(pg.position())!=point or check()!=context:
                raise ValueError("Alvo mudou.")
            pg.click(clicks=1)
            status.set(f"Clique único enviado (similaridade {score:.3f}). Confira o cadastro manualmente.")
        countdown(click,"Volte à tela Minutas Pendentes")
    ttk.Label(root,text="Reconhecimento visual — + Nova",font=("Segoe UI",16,"bold")).pack(pady=12)
    ttk.Label(root,text="Capture somente o botão, sem dados de processos.").pack()
    ttk.Button(root,text="1. Capturar canto superior esquerdo (5 s)",command=lambda:countdown(first,"Posicione o mouse no canto superior esquerdo")).pack(pady=5)
    ttk.Button(root,text="2. Capturar canto inferior direito (5 s)",command=lambda:countdown(second,"Posicione o mouse no canto inferior direito")).pack(pady=5)
    ttk.Button(root,text="3. Iniciar reconhecimento e clique (5 s)",command=run).pack(pady=8)
    ttk.Button(root,text="Parar",command=stop).pack()
    ttk.Label(root,textvariable=status,wraplength=610).pack(pady=12)
    ttk.Label(root,text="Emergência: mouse no canto superior esquerdo da tela.").pack()
    root.mainloop()

if __name__=="__main__":
    main()
