"""Simulação local de cadastro; não acessa sistemas externos."""
import tkinter as tk
from tkinter import ttk

def draft_fields(values, parse_money):
    return (
        ("Tipo de ordem", "Bloqueio de valores"),
        ("Ordem sigilosa", "Manter configuração existente"),
        ("Juiz solicitante", values[0]),
        ("Vara/Juízo", "76834"),
        ("Número do processo", values[1]),
        ("Tipo/natureza da ação", "Execução fiscal"),
        ("Nome do autor/exequente da ação", values[2]),
        ("Agendar protocolo", "Não"),
        ("Repetição programada", "Não repetir"),
        ("Nome do executado (conferência)", values[3]),
        ("CPF/CNPJ do réu/executado", values[4]),
        ("Valor aplicado a todos os réus/executados", "R$ " + format(parse_money(values[5]), ",.2f").translate(str.maketrans(",.", ".,"))),
    )

def show_simulation(parent, values, parse_money):
    window = tk.Toplevel(parent)
    window.title("ROB-STJSP | Simulação local")
    window.geometry("850x620")
    frame = ttk.Frame(window, padding=18)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="SIMULAÇÃO — sem conexão com SISBAJUD",
              font=("Segoe UI", 16, "bold")).pack(anchor="w")
    body = ttk.Frame(frame)
    body.pack(fill="both", expand=True)
    ttk.Label(body, text="Minutas Pendentes").pack(anchor="w", pady=12)
    def open_draft():
        for child in body.winfo_children():
            child.destroy()
        ttk.Label(body, text="Cadastrar — prévia preenchida").grid(row=0, column=0, columnspan=2, sticky="w", pady=8)
        body.columnconfigure(1, weight=1)
        for i, (label, value) in enumerate(draft_fields(values, parse_money), 1):
            ttk.Label(body, text=label).grid(row=i, column=0, sticky="w", padx=(0,12), pady=3)
            field = ttk.Entry(body)
            field.insert(0, str(value))
            field.configure(state="readonly")
            field.grid(row=i, column=1, sticky="ew", pady=3)
        ttk.Label(body, text="Prévia local: nenhuma consulta, gravação ou ordem realizada.").grid(row=14,column=0,columnspan=2,sticky="w",pady=12)
        ttk.Button(body, text="Fechar prévia", command=window.destroy).grid(row=15,column=0,sticky="w")
    ttk.Button(body, text="+ Nova (simulação)", command=open_draft).pack(anchor="w")
