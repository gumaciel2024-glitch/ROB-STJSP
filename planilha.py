from decimal import Decimal, InvalidOperation
import re
import unicodedata
from openpyxl import load_workbook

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
        if len(headers)>1 and headers[1] in ("processo", "nº do processo", "numero processo"):
            headers[1] = normalize(HEADERS[1])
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

