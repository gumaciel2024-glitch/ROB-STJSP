"""Seleção visual por arraste; referências mantidas somente em memória."""
import tkinter as tk
from PIL import ImageTk

def select_region(parent, screenshot, callback):
    window = tk.Toplevel(parent)
    window.overrideredirect(True)
    window.attributes("-topmost", True)
    w, h = screenshot.size
    window.geometry(f"{w}x{h}+0+0")
    canvas = tk.Canvas(window, width=w, height=h, highlightthickness=0, cursor="crosshair")
    canvas.pack(fill="both", expand=True)
    photo = ImageTk.PhotoImage(screenshot, master=window)
    canvas.image = photo
    canvas.create_image(0, 0, anchor="nw", image=photo)
    start = None
    rect = None
    finished = False
    def finish(result):
        nonlocal finished
        if finished:
            return
        finished = True
        window.destroy()
        callback(result)
    def down(e):
        nonlocal start, rect
        start = (e.x,e.y)
        if rect:
            canvas.delete(rect)
        rect = canvas.create_rectangle(e.x,e.y,e.x,e.y,outline="red",width=3)
    def drag(e):
        if start is not None:
            canvas.coords(rect,*start,e.x,e.y)
    def up(e):
        if start is None:
            return
        x,y = start
        a,b,c,d = max(0,min(x,e.x)),max(0,min(y,e.y)),min(w,max(x,e.x)),min(h,max(y,e.y))
        if c-a < 8 or d-b < 8:
            canvas.delete(rect)
            return
        finish(screenshot.crop((a,b,c,d)))
    canvas.bind("<ButtonPress-1>",down)
    canvas.bind("<B1-Motion>",drag)
    canvas.bind("<ButtonRelease-1>",up)
    window.bind("<Escape>",lambda e:finish(None))
    window.protocol("WM_DELETE_WINDOW",lambda:finish(None))
    window.focus_force()
