import os
import zipfile
import io
from pathlib import Path
import ctypes
from ctypes import wintypes
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import pyautogui as pg
from planilha import HEADERS, read_sheet
from calibracao import select_region
from motor import contexto, procurar, clique_navegacao
from preenchimento import preencher
from recibo import gerar_recibo, destino_recibo, voltar_minutas
from relatorio import Relatorio

TARGETS = (
 ("nova", "+ Nova"), ("cadastro", "Título do cadastro"),
 ("juiz", "Juiz solicitante"), ("vara", "Vara/Juízo"),
 ("processo", "Número do processo"), ("natureza", "Natureza da ação"),
 ("exequente", "Nome do exequente"), ("documento", "CPF/CNPJ"),
 ("incluir", "Botão de inclusão"), ("valor", "Valor da CDA"),
 ("aplicar", "Botão de aplicação do valor"), ("salvar", "Botão Salvar"),
 ("gerar_certidao", "Menu: gerar certidão"), ("titulo_certidao", "Título genérico da certidão PDF"),
 ("salvar_pdf", "Disquete do visualizador PDF"),
 ("protocolar", "Botão Protocolar (opcional)"),
 ("gerar_recibo", "Botão Gerar Recibo (opcional)"),
 ("titulo_recibo", "Título genérico do recibo PDF"),
 ("menu_sisbajud", "Menu de três listras"),
 ("menu_minuta", "Opção Minuta"),
)
FOLDER = Path(__file__).resolve().parent / "imagens"

# Identidade visual própria: carvão, grafite e amarelo.
BG="#101216"
PANEL="#1B1E24"
FG="#F4F4F4"
MUTED="#B3B3B3"
ACCENT="#D8B56A"
LINE="#353942"

def aplicar_tema(root):
    root.configure(bg=BG)
    root.option_add("*Font", ("Segoe UI",10))
    style=ttk.Style(root)
    style.theme_use("clam")
    style.configure(".",background=BG,foreground=FG,font=("Segoe UI",10))
    style.configure("TFrame",background=BG)
    style.configure("Panel.TFrame",background=PANEL)
    style.configure("TLabel",background=BG,foreground=FG)
    style.configure("Muted.TLabel",foreground=MUTED)
    style.configure("Title.TLabel",font=("Segoe UI",24,"bold"),foreground=FG)
    style.configure("Accent.TLabel",foreground=ACCENT,font=("Segoe UI",10,"bold"))
    style.configure("Panel.TLabel",background=PANEL,foreground=FG)
    style.configure("Metric.TLabel",background=PANEL,foreground=ACCENT,font=("Segoe UI",20,"bold"))
    style.configure("TNotebook",background=BG,borderwidth=0,tabmargins=(0,0,0,8))
    style.configure("TNotebook.Tab",background=PANEL,foreground=MUTED,padding=(22,12),borderwidth=0)
    style.map("TNotebook.Tab",background=[("selected",LINE),("active",PANEL)],foreground=[("selected",ACCENT)])
    style.configure("TButton",background=PANEL,foreground=FG,bordercolor=LINE,lightcolor=PANEL,darkcolor=PANEL,padding=(12,7),relief="flat")
    style.map("TButton",background=[("active",LINE),("pressed",LINE)])
    style.configure("Primary.TButton",background=ACCENT,foreground=BG,font=("Segoe UI",10,"bold"),padding=(18,10))
    style.map("Primary.TButton",background=[("active","#E8CB89"),("pressed","#BFA05D")],foreground=[("active",BG)])
    style.configure("Compact.TButton",padding=(10,3))
    style.configure("Stop.TButton",foreground="#FF9292",background=PANEL)
    style.configure("Treeview",background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=30,borderwidth=0)
    style.configure("Treeview.Heading",background="#262A32",foreground=ACCENT,font=("Segoe UI",10,"bold"),padding=(5,8))
    style.map("Treeview",background=[("selected",ACCENT)],foreground=[("selected",BG)])
    style.configure("TCombobox",fieldbackground=PANEL,background=LINE,foreground=FG,arrowcolor=ACCENT,padding=5)
    style.map("TCombobox",fieldbackground=[("readonly",PANEL)],foreground=[("readonly",FG)],selectbackground=[("readonly",PANEL)],selectforeground=[("readonly",FG)])
    style.configure("TScrollbar",background=LINE,troughcolor=BG,arrowcolor=MUTED,bordercolor=BG)
    root.option_add("*TCombobox*Listbox.background",PANEL)
    root.option_add("*TCombobox*Listbox.foreground",FG)
    root.option_add("*TCombobox*Listbox.selectBackground",ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground",BG)

def main():
    FOLDER.mkdir(parents=True,exist_ok=True)
    pg.FAILSAFE=True
    root=tk.Tk()
    root.title("ROB-STJSP | 0.8.48")
    root.geometry("1200x690")
    root.minsize(950,580)
    aplicar_tema(root)
    header=ttk.Frame(root,padding=(24,16))
    header.pack(fill="x")
    ttk.Label(header,text="ROB-STJSP",style="Title.TLabel").pack(side="left")
    ttk.Label(header,text="  |  AUTOMAÇÃO JUDICIAL",style="Accent.TLabel").pack(side="left",padx=8)
    ttk.Label(header,text="v0.8.48  •  SISBAJUD",style="Muted.TLabel").pack(side="right")
    tk.Frame(root,bg=ACCENT,height=1).pack(fill="x",padx=22)
    status=tk.StringVar(value="Carregue a planilha ou calibre as imagens.")
    senha_protocolo=tk.StringVar(value="")
    cred=ttk.Frame(root,padding=(24,4))
    cred.pack(fill="x")
    ttk.Label(cred,text="Senha para protocolar",style="Accent.TLabel").pack(side="left",padx=(0,12))
    senha_entry=tk.Entry(cred,textvariable=senha_protocolo,show="\u2022",width=28,
                        bg=PANEL,fg=FG,insertbackground=FG,selectbackground=ACCENT,
                        selectforeground=BG,relief="solid",bd=1,exportselection=False)
    senha_entry.pack(side="left",ipady=6)
    senha_status=tk.StringVar(value="Senha não informada")
    def atualizar_senha(*_):
        senha_status.set("Senha informada" if senha_protocolo.get() else "Senha não informada")
    senha_protocolo.trace_add("write",atualizar_senha)
    ttk.Label(cred,textvariable=senha_status,style="Muted.TLabel").pack(side="left",padx=8)
    ttk.Button(cred,text="Limpar",style="Compact.TButton",command=lambda:senha_protocolo.set("")).pack(side="left",padx=8)
    ttk.Label(cred,text="Somente nesta execução da aplicação • não gravada em disco",style="Muted.TLabel").pack(side="left",padx=6)
    selected=tk.StringVar(value="nova")
    states={k:tk.StringVar() for k,_ in TARGETS}
    stop=threading.Event()
    busy=False
    pending=None
    records={}
    tabs=ttk.Notebook(root)
    tabs.pack(fill="both",expand=True,padx=22,pady=12)
    sheet=ttk.Frame(tabs,padding=12)
    cal_tab=ttk.Frame(tabs,padding=12)
    cal_canvas=tk.Canvas(cal_tab,bg=BG,highlightthickness=0)
    cal_scroll=ttk.Scrollbar(cal_tab,orient="vertical",command=cal_canvas.yview)
    cal_canvas.configure(yscrollcommand=cal_scroll.set)
    cal_scroll.pack(side="right",fill="y")
    cal_canvas.pack(side="left",fill="both",expand=True)
    cal=ttk.Frame(cal_canvas)
    cal_id=cal_canvas.create_window((0,0),window=cal,anchor="nw")
    cal.bind("<Configure>",lambda e:cal_canvas.configure(scrollregion=cal_canvas.bbox("all")))
    cal_canvas.bind("<Configure>",lambda e:cal_canvas.itemconfigure(cal_id,width=e.width))
    test=ttk.Frame(tabs,padding=12)
    tabs.add(sheet,text="Planilha")
    tabs.add(cal_tab,text="Calibrar imagens")
    tabs.add(test,text="Iniciar testes")
    def path(key):
        return FOLDER/(key+".png")
    def refresh():
        for key,_ in TARGETS:
            states[key].set("Salvo" if path(key).is_file() else "A calibrar")
    def restore(msg):
        nonlocal busy,pending
        busy=False
        pending=None
        root.deiconify()
        status.set(msg)
    def delay(action):
        nonlocal busy,pending
        if busy:
            return
        busy=True
        stop.clear()
        root.iconify()
        def call():
            nonlocal pending
            pending=None
            try:
                action()
            except Exception as exc:
                restore("Cancelado: "+str(exc))
        pending=root.after(5000,call)
    def cancel():
        nonlocal pending
        stop.set()
        if pending is not None:
            root.after_cancel(pending)
            restore("Interrompido.")
    def capture(key):
        if busy:
            return
        def action():
            if key in ("titulo_certidao","salvar_pdf","titulo_recibo"):
                # PDF may be displayed in an Edge tab without SISBAJUD in its title.
                u=ctypes.windll.user32
                u.GetForegroundWindow.restype=wintypes.HWND
                u.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
                hwnd=u.GetForegroundWindow()
                title=ctypes.create_unicode_buffer(1024)
                u.GetWindowTextW(hwnd,title,len(title))
                if "edge" not in title.value.casefold():
                    raise ValueError("Abra a aba do PDF no Microsoft Edge antes da captura.")
            else:
                contexto()
            shot=pg.screenshot()
            def done(region):
                try:
                    if region is None:
                        restore("Captura cancelada.")
                        return
                    root.deiconify()
                    if not messagebox.askyesno("Salvar referência","Confirma que o recorte contém apenas o elemento genérico, sem nomes, documentos ou dados processuais?"):
                        restore("Referência descartada.")
                        return
                    tmp=path(key).with_suffix(".tmp")
                    region.save(tmp,format="PNG")
                    tmp.replace(path(key))
                    refresh()
                    restore("Referência salva localmente.")
                except Exception as exc:
                    restore("Falha: "+str(exc))
            select_region(root,shot,done)
        delay(action)
    def preview(key):
        try:
            with Image.open(path(key)) as im:
                image=im.copy()
            win=tk.Toplevel(root)
            win.title("Referência: "+key)
            image.thumbnail((1000,500))
            photo=ImageTk.PhotoImage(image,master=win)
            label=ttk.Label(win,image=photo)
            label.image=photo
            label.pack(padx=12,pady=12)
        except Exception as exc:
            messagebox.showerror("Referência",str(exc))
    def delete(key):
        if not busy and messagebox.askyesno("Excluir","Excluir esta referência local?"):
            path(key).unlink(missing_ok=True)
            refresh()
    columns=("Linha",)+HEADERS+("Validação",)
    table=ttk.Treeview(sheet,columns=columns,show="headings",selectmode="browse")
    for col in columns:
        table.heading(col,text=col)
        table.column(col,width=65 if col=="Linha" else 210 if col=="Validação" else 160,stretch=False)
    table.tag_configure("erro",foreground="#FF9292")
    bar=ttk.Frame(sheet)
    bar.pack(fill="x",pady=6)
    # The table must be packed after the toolbar and metrics.
    metrics=ttk.Frame(sheet)
    metrics.pack(fill="x",pady=(6,12))
    totals=[tk.StringVar(value="0") for _ in range(3)]
    for i,label in enumerate(("REGISTROS","VÁLIDOS","COM PENDÊNCIAS")):
        tile=ttk.Frame(metrics,style="Panel.TFrame",padding=(16,8))
        tile.pack(side="left",fill="x",expand=True,padx=(0,8))
        ttk.Label(tile,text=label,style="Panel.TLabel").pack(anchor="w")
        ttk.Label(tile,textvariable=totals[i],style="Metric.TLabel").pack(anchor="w")
    def load():
        if busy:
            return
        filename=filedialog.askopenfilename(filetypes=[("Excel","*.xlsx")])
        if not filename:
            return
        try:
            rows=read_sheet(filename)
        except Exception as exc:
            messagebox.showerror("Importação",str(exc))
            return
        table.delete(*table.get_children())
        records.clear()
        for n,values,errors in rows:
            item=table.insert("","end",values=[n,*["" if v is None else str(v) for v in values],"; ".join(errors) or "Válido"],tags=("erro",) if errors else ())
            records[item]=(n,values,errors)
        valid=sum(not e for _,_,e in rows)
        for var,value in zip(totals,(len(rows),valid,len(rows)-valid)):
            var.set(str(value))
        status.set(f"Total: {len(rows)} | Válidos: {valid}")
    ttk.Button(bar,text="Carregar planilha",style="Primary.TButton",command=load).pack(side="left")
    ttk.Label(bar,text="Vara 76834 • Execução fiscal • Bloqueio simples").pack(side="left",padx=16)
    sy=ttk.Scrollbar(sheet,orient="vertical",command=table.yview)
    sx=ttk.Scrollbar(sheet,orient="horizontal",command=table.xview)
    table.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
    sx.pack(side="bottom",fill="x")
    sy.pack(side="right",fill="y")
    table.pack(fill="both",expand=True)
    ttk.Label(cal,text="Capture somente elementos genéricos. Volte ao Edge em 5 s (aba PDF para título/disquete); arraste e solte. Esc cancela.",style="Muted.TLabel").grid(row=0,column=0,columnspan=5,sticky="w",pady=8)
    for i,(key,label) in enumerate(TARGETS,1):
        ttk.Label(cal,text=label).grid(row=i,column=0,sticky="w",pady=1)
        ttk.Label(cal,textvariable=states[key],width=15).grid(row=i,column=1)
        ttk.Button(cal,text="Capturar",style="Compact.TButton",command=lambda k=key:capture(k)).grid(row=i,column=2,padx=4)
        ttk.Button(cal,text="Visualizar",style="Compact.TButton",command=lambda k=key:preview(k)).grid(row=i,column=3,padx=4)
        ttk.Button(cal,text="Excluir",style="Compact.TButton",command=lambda k=key:delete(k)).grid(row=i,column=4,padx=4)
    ttk.Label(cal,text=str(FOLDER),wraplength=900).grid(row=len(TARGETS)+1,column=0,columnspan=5,sticky="w",pady=10)
    def import_refs():
        if busy:
            return
        filename=filedialog.askopenfilename(filetypes=[("Calibrações ZIP","*.zip")])
        if not filename:
            return
        try:
            allowed={key+".png" for key,_ in TARGETS}
            images={}
            with zipfile.ZipFile(filename) as archive:
                for entry in archive.infolist():
                    if entry.filename not in allowed or entry.filename in images or entry.file_size>5_000_000:
                        raise ValueError("ZIP contém arquivo inesperado, duplicado ou muito grande.")
                    data=archive.read(entry)
                    with Image.open(io.BytesIO(data)) as image:
                        if image.format!="PNG" or max(image.size)>4096 or min(image.size)<8:
                            raise ValueError("Imagem inválida: "+entry.filename)
                        image.verify()
                    images[entry.filename]=data
            if not images:
                raise ValueError("Nenhuma referência encontrada.")
            if not messagebox.askyesno("Importar referências","Confirme que os recortes não contêm dados pessoais. Importar apenas imagens ainda não existentes?"):
                return
            count=0
            for name,data in images.items():
                dest=FOLDER/name
                try:
                    with dest.open("xb") as stream:
                        stream.write(data)
                    count+=1
                except FileExistsError:
                    continue
            refresh()
            status.set(f"Importadas: {count}; preservadas: {len(images)-count}.")
        except Exception as exc:
            refresh()
            messagebox.showerror("Importação",str(exc))
    ttk.Button(cal,text="Importar calibrações ZIP",style="Primary.TButton",command=import_refs).grid(row=len(TARGETS)+2,column=0,columnspan=3,sticky="w",pady=4)
    refresh()
    def run_fill(sequencial=False):
        if busy:
            return
        try:
            import pypdf
        except ImportError:
            messagebox.showerror("Dependência ausente","Execute INSTALAR.bat nesta pasta e reabra o robô com INICIAR.bat. Biblioteca necessária: pypdf.")
            return
        choice=table.selection()
        if not choice or choice[0] not in records:
            messagebox.showinfo("Planilha","Selecione uma linha válida na aba Planilha.")
            return
        n,values,errors=records[choice[0]]
        if errors:
            messagebox.showerror("Planilha","Corrija os erros da linha selecionada.")
            return
        needed=("nova","cadastro","juiz","vara","processo","natureza","exequente","documento","incluir","valor","aplicar","salvar","titulo_recibo","menu_sisbajud","menu_minuta")
        missing=[key for key in needed if not path(key).is_file()]
        if missing:
            messagebox.showerror("Calibração","Imagens ausentes: "+", ".join(missing))
            return
        senha=senha_protocolo.get()
        if not senha:
            status.set("Informe a senha para protocolar antes de iniciar.")
            senha_entry.focus_set()
            return
        queue=[(n,values,errors)] if not sequencial else [records[k] for k in list(table.get_children())[list(table.get_children()).index(choice[0]):]]
        def action():
            ctx=contexto()
            refs={}
            for key in needed+tuple(k for k in ("gerar_certidao","titulo_certidao","salvar_pdf","protocolar","gerar_recibo") if path(k).is_file()):
                with Image.open(path(key)) as im:
                    refs[key]=im.copy()
            logs=["protocolar: senha real fornecida na aplicação; confirmação automática habilitada."]
            def worker():
                try:
                    relatorio=Relatorio()
                    logs.append("Relatório Excel: "+str(relatorio.path))
                    seen=set()
                    for row,vals,errs in queue:
                        if stop.is_set():
                            break
                        if errs:
                            logs.append(f"Linha {row}: inválida; execução interrompida.")
                            break
                        dest=destino_recibo(vals)
                        if dest in seen or dest.exists() or (Path(__file__).resolve().parent/"Sem relacionamento"/dest.name).exists():
                            logs.append(f"Linha {row}: processo repetido ou PDF já existente; não executar novamente.")
                            break
                        seen.add(dest)
                        logs.append(f"Iniciando linha {row}.")
                        outcome=preencher(refs,vals,ctx,stop,logs.append,senha_protocolo=senha)
                        if outcome=="confirmacao_enviada":
                            gerar_recibo(vals,ctx,stop,logs.append,refs)
                            logs.append(f"Linha {row}: recibo conferido e retorno concluído.")
                            resultado=relatorio.registrar(vals[1],outcome)
                            logs.append(f"Linha {row}: relatório atualizado — {resultado}.")
                        elif outcome=="certidao":
                            logs.append(f"Linha {row}: certidão conferida e retorno concluído.")
                            resultado=relatorio.registrar(vals[1],outcome)
                            logs.append(f"Linha {row}: relatório atualizado — {resultado}.")
                        elif outcome=="nome_divergente":
                            resultado=relatorio.registrar(vals[1],outcome)
                            logs.append(f"Linha {row}: relatório atualizado — {resultado}.")
                            logs.append(f"Linha {row}: Nome divergente; nenhuma minuta salva ou protocolada. Retornando à lista.")
                            voltar_minutas(ctx,stop,logs.append,refs)
                            logs.append(f"Linha {row}: retorno após divergência concluído.")
                        else:
                            raise RuntimeError("Resultado não reconhecido.")
                except Exception as exc:
                    logs.append("Interrompido: "+str(exc).replace(senha,"[credencial omitida]"))
            t=threading.Thread(target=worker,daemon=True)
            t.start()
            def poll():
                if t.is_alive():
                    root.after(100,poll)
                else:
                    restore("Execução encerrada. Consulte o registro abaixo.")
                    output.configure(state="normal")
                    output.delete("1.0","end")
                    output.insert("end","\n".join(logs))
                    output.see("end")
                    output.configure(state="disabled")
            poll()
        delay(action)
    def run(navigate=False):
        if busy:
            return
        key="nova" if navigate else selected.get()
        if not path(key).exists():
            messagebox.showinfo("Calibração","Calibre o alvo primeiro.")
            return
        def action():
            ctx=contexto()
            with Image.open(path(key)) as im:
                ref=im.copy()
            # Tk is updated only by the main thread, through periodic polling.
            result=[]
            def worker():
                try:
                    if navigate:
                        score=clique_navegacao(ref,ctx,stop)
                        result.append(f"Clique de navegação enviado ({score:.3f}). Confira o cadastro.")
                    else:
                        _,score=procurar(ref,ctx,stop,scroll=True)
                        result.append(f"Alvo localizado por similaridade ({score:.3f}). Nenhum clique.")
                except Exception as exc:
                    result.append("Cancelado: "+str(exc))
            t=threading.Thread(target=worker,daemon=True)
            t.start()
            def poll():
                if t.is_alive():
                    root.after(100,poll)
                else:
                    restore(result[0] if result else "Teste encerrado.")
            poll()
        delay(action)
    ttk.Label(test,text="Testes no SISBAJUD",font=("Segoe UI",18,"bold")).pack(anchor="w",pady=12)
    ttk.Label(test,text="Login manual no Edge. Sequência a partir da linha selecionada; pausa segura em resultado inconclusivo ou falha.").pack(anchor="w")
    ttk.Button(test,text="Iniciar teste de uma linha",style="Primary.TButton",command=run_fill).pack(anchor="w",pady=4)
    ttk.Button(test,text="Iniciar sequência a partir da linha selecionada",style="Primary.TButton",command=lambda:run_fill(True)).pack(anchor="w",pady=4)
    ttk.Button(test,text="Testar somente + Nova",command=lambda:run(True)).pack(anchor="w",pady=4)
    ttk.Label(test,text="REGISTRO DE EXECUÇÃO",style="Accent.TLabel").pack(anchor="w",pady=(8,4))
    output=tk.Text(test,height=8,wrap="word",state="disabled",bg=PANEL,fg=FG,insertbackground=ACCENT,selectbackground=ACCENT,selectforeground=BG,relief="flat",padx=12,pady=8,font=("Consolas",10))
    output.pack(fill="x",pady=8)
    ttk.Label(test,text="Localizar outro elemento (sem clicar):").pack(anchor="w")
    combo=ttk.Combobox(test,values=[k for k,_ in TARGETS],textvariable=selected,state="readonly")
    combo.pack(anchor="w",pady=5)
    ttk.Button(test,text="Localizar por similaridade e rolagem",command=run).pack(anchor="w",pady=8)
    ttk.Button(test,text="Parar",style="Stop.TButton",command=cancel).pack(anchor="w",pady=8)
    ttk.Label(test,text="Interrupção emergencial: canto superior esquerdo do monitor.").pack(anchor="w")
    ttk.Label(root,textvariable=status,wraplength=1150,style="Muted.TLabel").pack(anchor="w",padx=15,pady=8)
    root.protocol("WM_DELETE_WINDOW",lambda:(stop.set(),senha_protocolo.set(""),root.destroy()))
    root.mainloop()

if __name__=="__main__":
    main()
