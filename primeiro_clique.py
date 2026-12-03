"""Teste supervisionado: um clique de navegação, sem preenchimento ou envio."""
import ctypes
from ctypes import wintypes
import tkinter as tk
from tkinter import ttk, messagebox
import pyautogui as pg
from PIL import ImageChops

def main():
    if not hasattr(ctypes, "windll"):
        raise SystemExit("Este teste requer Windows.")
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    pg.FAILSAFE = True
    root = tk.Tk()
    root.title("ROB-STJSP | Primeiro clique 0.4.0")
    root.geometry("620x330")
    status = tk.StringVar(value="Abra Minutas Pendentes no Edge e calibre + Nova.")
    target = None
    pending = None
    generation = 0
    def foreground():
        hwnd = user32.GetForegroundWindow()
        title = ctypes.create_unicode_buffer(1024)
        user32.GetWindowTextW(hwnd, title, len(title))
        return hwnd, title.value
    def is_target(title):
        t = title.casefold()
        return "sisbajud" in t and "edge" in t
    def stop():
        nonlocal pending, generation
        generation += 1
        if pending is not None:
            root.after_cancel(pending)
            pending = None
        status.set("Interrompido.")
    def countdown(action, label):
        nonlocal pending, generation
        stop()
        current = generation
        def tick(n):
            nonlocal pending
            if current != generation:
                return
            pending = None
            if n:
                status.set(f"{label}: {n}s")
                pending = root.after(1000, lambda: tick(n-1))
                return
            try:
                action()
            except Exception as exc:
                status.set("Teste interrompido: " + str(exc))
        tick(5)
    def calibrate():
        nonlocal target
        target = None
        def capture():
            nonlocal target
            hwnd, title = foreground()
            if not is_target(title):
                status.set("Janela ativa não reconhecida como SISBAJUD no Edge.")
                return
            x,y = pg.position()
            w,h = pg.size()
            if not (30 <= x < w-30 and 20 <= y < h-20):
                status.set("Ponto fora da área permitida.")
                return
            region = (x-30,y-20,60,40)
            patch = pg.screenshot(region=region).convert("RGB")
            target = (hwnd,title,x,y,region,patch,(w,h))
            status.set(f"Ponto calibrado ({x}, {y}). Retorne ao painel para iniciar.")
        countdown(capture, "Volte ao Edge e posicione o cursor sobre + Nova")
    def start():
        if pending is not None:
            return
        if target is None:
            messagebox.showinfo("Teste", "Calibre o botão + Nova primeiro.")
            return
        if not messagebox.askokcancel("Confirmação", "Confirma que possui autorização e que o ponto calibrado corresponde somente ao botão + Nova da tela Minutas Pendentes? Será realizado um único clique, sem preencher ou salvar."):
            return
        def click():
            nonlocal target
            hwnd,title,x,y,region,patch,size = target
            target = None
            if foreground() != (hwnd,title) or tuple(pg.size()) != size:
                status.set("Cancelado: janela ou resolução diferente da calibração.")
                return
            # Coloque o cursor sobre o ponto para reproduzir o estado visual da calibração.
            pg.moveTo(x,y,duration=0.5)
            if foreground() != (hwnd,title):
                status.set("Cancelado: janela ativa mudou.")
                return
            actual = pg.screenshot(region=region).convert("RGB")
            if ImageChops.difference(actual,patch).getbbox() is not None:
                status.set("Cancelado: aparência do ponto mudou. Recalibre.")
                return
            if foreground() != (hwnd,title) or tuple(pg.position()) != (x,y):
                status.set("Cancelado: foco ou posição do cursor mudou.")
                return
            pg.click(x,y,clicks=1)
            status.set("Um clique enviado. Confira a tela no Edge. Recalibre para repetir.")
        countdown(click, "Volte à mesma tela Minutas Pendentes")
    ttk.Label(root,text="Primeiro clique — SISBAJUD",font=("Segoe UI",16,"bold")).pack(pady=12)
    ttk.Label(root,text="Somente navegação: + Nova. Sem preenchimento ou protocolo.").pack()
    ttk.Button(root,text="1. Calibrar + Nova (5 s)",command=calibrate).pack(pady=8)
    ttk.Button(root,text="2. Iniciar teste (5 s)",command=start).pack(pady=8)
    ttk.Button(root,text="Parar",command=stop).pack(pady=4)
    ttk.Label(root,textvariable=status,wraplength=570).pack(pady=12)
    ttk.Label(root,text="Emergência: mova o mouse ao canto superior esquerdo.").pack()
    root.mainloop()

if __name__ == "__main__":
    main()
