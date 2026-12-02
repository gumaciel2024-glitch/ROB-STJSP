"""Teste RPA isolado: somente página local de teste, sem SISBAJUD."""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import tempfile
from pathlib import Path
import webbrowser
import pyautogui as pg

HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>ROB-STJSP — Teste RPA isolado</title>
<body style="font:24px Segoe UI;text-align:center;padding:40px;background:#f5f7fa">
<h1>Teste RPA local</h1><p>Sem conexão com sistemas externos.</p>
<button style="background:#0665ed;color:white;border:0;border-radius:25px;padding:14px 32px;font-size:22px"
onclick="this.disabled=true;this.textContent='Clique recebido';document.getElementById('status').textContent='SUCESSO: clique recebido pelo navegador.'">+ Nova</button>
<p id="status">Aguardando clique</p></body></html>"""

def main():
    pg.FAILSAFE = True
    root = tk.Tk()
    root.title("ROB-STJSP | Teste RPA 0.3.0")
    root.geometry("560x320")
    status = tk.StringVar(value="Abra a página de teste.")
    target = None
    stop = threading.Event()
    busy = False
    folder = tempfile.TemporaryDirectory()
    page = Path(folder.name) / "teste.html"
    page.write_text(HTML, encoding="utf-8")
    def open_page():
        webbrowser.open(page.as_uri())
        status.set("No Edge, deixe a página de teste visível.")
    def task(calibrate):
        nonlocal target, busy
        if busy:
            return
        if not calibrate and target is None:
            messagebox.showinfo("Calibração", "Calibre o botão de teste primeiro.")
            return
        if not calibrate and not messagebox.askokcancel("Confirmar", "Deixe APENAS a página local de teste aberta. Não use no SISBAJUD. O clique ocorrerá no ponto calibrado."):
            return
        stop.clear()
        busy = True
        def worker():
            nonlocal target, busy
            def report(s):
                root.after(0, status.set, s)
            try:
                for i in range(5, 0, -1):
                    report(f"{'Posicione o mouse no botão local' if calibrate else 'Volte à página local'}: {i}s")
                    if stop.wait(1):
                        report("Interrompido.")
                        return
                if calibrate:
                    x,y = pg.position()
                    target = (x,y)
                    report(f"Ponto de teste calibrado: {x}, {y}")
                else:
                    if stop.is_set():
                        return
                    pg.moveTo(*target, duration=0.8)
                    if stop.is_set():
                        return
                    pg.click()
                    report("Clique enviado. Confira a mensagem de sucesso no navegador.")
            except Exception as exc:
                report(f"Interrompido: {exc}")
            finally:
                busy = False
        threading.Thread(target=worker, daemon=True).start()
    ttk.Label(root,text="Teste de mouse — página local",font=("Segoe UI",16,"bold")).pack(pady=12)
    ttk.Button(root,text="1. Abrir página de teste",command=open_page).pack(pady=4)
    ttk.Button(root,text="2. Calibrar ponto (5 s)",command=lambda:task(True)).pack(pady=4)
    ttk.Button(root,text="3. Iniciar teste (5 s)",command=lambda:task(False)).pack(pady=4)
    ttk.Button(root,text="Parar",command=stop.set).pack(pady=4)
    ttk.Label(root,textvariable=status,wraplength=510).pack(pady=8)
    ttk.Label(root,text="Emergência: mova o mouse ao canto superior esquerdo.").pack()
    root.mainloop()
    stop.set()
    folder.cleanup()

if __name__ == "__main__":
    main()
