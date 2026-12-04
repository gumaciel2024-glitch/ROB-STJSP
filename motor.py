"""Busca visual por viewport e rolagem limitada; teste de navegação."""
import ctypes
from ctypes import wintypes
import time
import pyautogui as pg
from reconhecimento import locate_unique

def contexto():
    u=ctypes.windll.user32
    u.GetForegroundWindow.restype=wintypes.HWND
    u.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
    hwnd=u.GetForegroundWindow()
    buf=ctypes.create_unicode_buffer(1024)
    u.GetWindowTextW(hwnd,buf,len(buf))
    title=buf.value.casefold()
    if "sisbajud" not in title or "edge" not in title:
        raise ValueError("Mantenha o SISBAJUD ativo no Edge.")
    return hwnd,tuple(pg.size())

def procurar(image, ctx, stop, scroll=False):
    """Nunca usa coordenadas da captura original."""
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("Teste interrompido ou janela alterada.")
    steps=[0]+([-3]*10+[3]*20 if scroll else [])
    for delta in steps:
        check()
        if delta:
            pg.scroll(delta)
            if stop.wait(.35):
                raise RuntimeError("Interrompido.")
        check()
        try:
            return locate_unique(pg.screenshot(),image)
        except ValueError as exc:
            if not str(exc).startswith("Alvo não localizado"):
                raise
    raise ValueError("Alvo não encontrado nas áreas percorridas.")

def clique_navegacao(image,ctx,stop):
    point,score=procurar(image,ctx,stop)
    pg.moveTo(*point,duration=.4)
    again,_=procurar(image,ctx,stop)
    if again!=point or stop.is_set() or contexto()!=ctx:
        raise RuntimeError("Alvo mudou.")
    pg.click(clicks=1)
    return score

def rolar_ate_fim(ctx, stop, log, image):
    """Busca descendente rápida, com tentativa de fim de página pelo teclado."""
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("Rolagem interrompida ou janela alterada.")
    def pause(seconds):
        if stop.wait(seconds):
            raise RuntimeError("Rolagem interrompida.")
        check()
    check()
    # Tab sai do campo de texto sem alterar seu conteúdo.
    pg.press("tab")
    pause(.15)
    pg.hotkey("ctrl","end")
    pause(.35)
    for delta in [0]+[-12]*6+[5]*8:
        check()
        if delta:
            pg.scroll(delta)
            pause(.2)
        try:
            point,score=locate_unique(pg.screenshot(),image)
            log(f"documento: imagem localizada após rolagem ({score:.3f})")
            return point,score
        except ValueError as exc:
            if not str(exc).startswith("Alvo não localizado"):
                raise
    raise RuntimeError("documento: alvo não encontrado após rolagem rápida.")
