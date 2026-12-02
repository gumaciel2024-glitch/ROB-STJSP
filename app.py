import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from decimal import Decimal, InvalidOperation
import re
import unicodedata
from openpyxl import load_workbook
from simulador import show_simulation

HEADERS = ("Magistrado", "Número do processo", "Nome do exequente",
           "Nome do executado", "Documento do executado", "Valor da CDA")

def normalize(value):
    return "".join(c for c in unicodedata.normalize("NFKD", str(value or "").strip().lower())
                   if not unicodedata.combining(c))

def digits(value):
    return re.sub(r"\D", "", str(value))

def valid_document(s):
    if len(s) not in (11, 14) or len(set(s)) == 1:
        return False
    nums = list(map(int, s))
    if len(s) == 11:
        for n in (9, 10):
            d = (sum(nums[i] * (n + 1 - i) for i in range(n)) * 10) % 11
            if nums[n] != (0 if d == 10 else d):
                return False
    else:
        for n, weights in ((12, [5,4,3,2,9,8,7,6,5,4,3,2]),
                           (13, [6,5,4,3,2,9,8,7,6,5,4,3,2])):
            r = sum(a*b for a,b in zip(nums, weights)) % 11
            if nums[n] != (0 if r < 2 else 11-r):
                return False
    return True

def parse_money(value):
    if isinstance(value, bool) or value is None:
        raise ValueError()
    if isinstance(value, str):
        s = value.replace("R$", "").replace(" ", "").strip()
        if "," in s:
            if not re.fullmatch(r"(?:\d+|\d{1,3}(?:\.\d{3})+),\d{1,2}", s):
                raise ValueError()
            s = s.replace(".", "").replace(",", ".")
        elif not re.fullmatch(r"\d+(?:\.\d{1,2})?", s):
            raise ValueError()
    else:
        s = str(value)
    d = Decimal(s)
    if not d.is_finite() or d <= 0 or d != d.quantize(Decimal("0.01")):
        raise ValueError()
    return d

def validate(values):
    errors = []
    for i in (0, 2, 3):
        if not isinstance(values[i], str) or not values[i].strip():
            errors.append(HEADERS[i] + " ausente ou inválido")
    p = values[1]
    if not isinstance(p, str) or not re.fullmatch(r"(?:\d{20}|\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4})", p.strip()):
        errors.append("Processo: informe 20 dígitos como texto")
    doc = values[4]
    if not isinstance(doc, str) or not re.fullmatch(r"[\d./-]+", doc.strip()) or not valid_document(digits(doc)):
        errors.append("CPF/CNPJ numérico inválido; use texto")
    try:
        parse_money(values[5])
    except (ValueError, InvalidOperation):
        errors.append("Valor da CDA inválido")
    return errors

def read_sheet(path):
    wb = load_workbook(path, read_only=True, data_only=False)
    try:
        ws = wb.worksheets[0]
        rows = ws.iter_rows(values_only=False)
        first = next(rows, ())
        headers = [normalize(c.value) for c in first]
        while headers and not headers[-1]:
            headers.pop()
        if headers != [normalize(h) for h in HEADERS]:
            raise ValueError("A primeira aba deve conter os seis cabeçalhos na ordem indicada.")
        result = []
        for n, row in enumerate(rows, 2):
            if all(c.value is None for c in row):
                continue
            cells = list(row[:6])
            values = tuple(c.value for c in cells)
            values += (None,) * (6-len(values))
            errors = validate(values)
            if any(c.data_type in ("f", "e") for c in row):
                errors.append("Fórmula ou erro Excel: use valores fixos")
            if any(c.value is not None for c in row[6:]):
                errors.append("Dados em colunas extras")
            result.append((n, values, errors))
        return result
    finally:
        wb.close()

def main():
    root = tk.Tk()
    root.title("ROB-STJSP | Importador v0.2.0")
    root.geometry("1200x650")
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="ROB-STJSP", font=("Segoe UI", 22, "bold")).pack(anchor="w")
    ttk.Label(frame, text="Importação local • Protótipo sem conexão com SISBAJUD").pack(anchor="w", pady=(0,12))
    status = tk.StringVar(value="Nenhuma planilha carregada.")
    toolbar = ttk.Frame(frame)
    toolbar.pack(fill="x", pady=8)
    table_frame = ttk.Frame(frame)
    table_frame.pack(fill="both", expand=True)
    columns = ("Linha",) + HEADERS + ("Validação",)
    tree = ttk.Treeview(table_frame, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=65 if col=="Linha" else 250 if col=="Validação" else 175, stretch=False)
    tree.tag_configure("error", foreground="#a32121")
    y = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    x = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
    tree.grid(row=0,column=0,sticky="nsew")
    y.grid(row=0,column=1,sticky="ns")
    x.grid(row=1,column=0,sticky="ew")
    table_frame.rowconfigure(0,weight=1)
    table_frame.columnconfigure(0,weight=1)
    imported = {}
    def clear():
        imported.clear()
        tree.delete(*tree.get_children())
        status.set("Nenhuma planilha carregada.")
    def load():
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        clear()
        try:
            records = read_sheet(path)
        except Exception as exc:
            messagebox.showerror("Falha na importação", str(exc))
            return
        for n, values, errors in records:
            display = ["" if v is None else str(v) for v in values]
            item = tree.insert("", "end", values=[n, *display, "; ".join(errors) or "Válido"],
                        tags=("error",) if errors else ())
            imported[item] = (values, errors)
        invalid = sum(bool(e) for _,_,e in records)
        status.set(f"Total: {len(records)} | Válidos: {len(records)-invalid} | Inválidos: {invalid}")
    def simulate():
        selection = tree.selection()
        if len(selection) != 1 or selection[0] not in imported:
            messagebox.showinfo("Simulação", "Selecione uma única linha da planilha.")
            return
        values, errors = imported[selection[0]]
        if errors:
            messagebox.showwarning("Simulação", "Corrija os erros da linha antes de continuar.")
            return
        show_simulation(root, values, parse_money)
    ttk.Button(toolbar,text="Simular minuta",command=simulate).pack(side="left",padx=8)
    ttk.Button(toolbar,text="Carregar planilha",command=load).pack(side="left")
    ttk.Button(toolbar,text="Limpar",command=clear).pack(side="left",padx=8)
    ttk.Label(frame,textvariable=status).pack(anchor="w",pady=10)
    root.mainloop()

if __name__ == "__main__":
    main()
