"""Preenchimento e salvamento de uma minuta, sem protocolar.
Seletores de lista exigem opção exata identificável por acessibilidade.
"""
import time
import unicodedata
import pyautogui as pg
import pyperclip
from pywinauto import Desktop
from motor import contexto, procurar, rolar_ate_fim
from reconhecimento import locate_unique
from planilha import digits, parse_money, validate

def preencher(refs, values, ctx, stop, log):
    if validate(values):
        raise ValueError("Registro inválido.")
    def check():
        if stop.is_set() or contexto()!=ctx:
            raise RuntimeError("Execução interrompida ou janela alterada.")
    def wait(seconds):
        if stop.wait(seconds):
            raise RuntimeError("Interrompido.")
        check()
    def click(key, before_click=None):
        check()
        point,score=procurar(refs[key],ctx,stop,scroll=True)
        pg.moveTo(*point,duration=.3)
        check()
        again,_=procurar(refs[key],ctx,stop)
        if again!=point or tuple(pg.position())!=point:
            raise RuntimeError("Alvo mudou: "+key)
        check()
        if before_click is not None:
            before_click()
        check()
        pg.click()
        wait(.4)
        log(key+": clique enviado")
    def paste(text):
        check()
        previous=pyperclip.paste()
        try:
            pyperclip.copy(str(text))
            check()
            pg.hotkey("ctrl","v")
            wait(.5)
        finally:
            pyperclip.copy(previous)
    def exact_option(text, allow_code=False):
        # Do not guess by pressing Enter or selecting the first result.
        check()
        window=Desktop(backend="uia").window(handle=ctx[0])
        def matches(name):
            def norm(value):
                return " ".join("".join(c for c in unicodedata.normalize("NFKD", str(value).casefold()) if not unicodedata.combining(c)).split())
            a=norm(name)
            b=norm(text)
            return a==b or (allow_code and (a.startswith(b+" -") or a.startswith(b+" –")))
        for _ in range(20):
            check()
            found=[]
            fallback=[]
            for item in window.descendants():
                try:
                    if not item.is_visible() or not item.is_enabled() or not matches(item.window_text()):
                        continue
                    kind=item.element_info.control_type
                    if kind in ("ListItem","MenuItem","DataItem","Button"):
                        found.append(item)
                    elif kind in ("Text","Custom"):
                        # Some autocomplete widgets expose a text child inside an option.
                        parent=item.parent()
                        if parent and parent.element_info.control_type in ("ListItem","MenuItem","DataItem","Button") and parent.is_visible() and parent.is_enabled():
                            fallback.append(parent)
                except Exception:
                    continue
            candidates=found+fallback
            unique={}
            for item in candidates:
                info=item.element_info
                unique[tuple(info.runtime_id or ()) or (str(item.rectangle()),item.window_text())]=item
            found=list(unique.values())
            if len(found)>1:
                raise RuntimeError("Opção ambígua: "+str(text))
            if len(found)==1:
                check()
                found[0].click_input()
                wait(.5)
                return
            wait(.4)
        raise RuntimeError("Opção exata não identificada: "+str(text))
    def field(key,text):
        click(key)
        paste(text)
        log(key+": preenchido; conferir na tela")
    def process_field(text):
        # Use the calibrated image to locate the field, then independently
        # verify the accessible edit control rather than matching its hover state.
        check()
        log("processo: procurando campo por imagem")
        point,score=procurar(refs["processo"],ctx,stop,scroll=True)
        log(f"processo: imagem localizada ({score:.3f})")
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(s).casefold()) if not unicodedata.combining(c)).split()).strip(" :*")
        def candidates():
            found=[]
            for item in window.descendants(control_type="Edit"):
                try:
                    if not item.is_visible() or not item.is_enabled():
                        continue
                    names=[item.window_text(),item.element_info.name]
                    try:
                        names.append(item.element_info.element.CurrentHelpText)
                    except Exception:
                        pass
                    if not any(norm(name) in ("numero do processo","numero processo") for name in names):
                        continue
                    rect=item.rectangle()
                    if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                        found.append(item)
                except Exception:
                    continue
            return found
        found=candidates()
        if len(found)!=1:
            raise RuntimeError("processo: imagem encontrada, mas campo editável não identificado de forma única pela acessibilidade.")
        check()
        found[0].click_input()
        wait(.4)
        log("processo: clique no campo editável enviado")
        # Verify keyboard focus before typing or replacing content.
        if not found[0].has_keyboard_focus():
            raise RuntimeError("processo: campo não recebeu foco.")
        check()
        pg.hotkey("ctrl","a")
        paste(text)
        wait(.4)
        try:
            actual=found[0].get_value()
        except Exception:
            raise RuntimeError("processo: não foi possível conferir o valor digitado.")
        if digits(actual)!=text:
            raise RuntimeError("processo: valor digitado diverge da planilha.")
        log("processo: número preenchido e conferido")
    def exequente_field(text):
        check()
        log("exequente: procurando campo por imagem")
        point,score=procurar(refs["exequente"],ctx,stop,scroll=True)
        log(f"exequente: imagem localizada ({score:.3f})")
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(s).casefold()) if not unicodedata.combining(c)).split()).strip(" :*")
        labels=("nome do autor/exequente da acao","nome do autor/exequente","nome do exequente","nome do exequente da acao","nome do autor da acao")
        found=[]
        for item in window.descendants(control_type="Edit"):
            try:
                if not item.is_visible() or not item.is_enabled():
                    continue
                names=[item.window_text(),item.element_info.name]
                try:
                    names.append(item.element_info.element.CurrentHelpText)
                except Exception:
                    pass
                if not any(norm(name) in labels for name in names):
                    continue
                rect=item.rectangle()
                if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                    found.append(item)
            except Exception:
                continue
        if len(found)!=1:
            raise RuntimeError("exequente: imagem encontrada, mas campo editável não identificado de forma única pela acessibilidade.")
        check()
        field=found[0]
        field.click_input()
        wait(.4)
        log("exequente: clique no campo editável enviado")
        if not field.has_keyboard_focus():
            raise RuntimeError("exequente: campo não recebeu foco.")
        check()
        pg.hotkey("ctrl","a")
        paste(str(text).strip())
        wait(.4)
        try:
            actual=field.get_value()
        except Exception:
            raise RuntimeError("exequente: não foi possível conferir o valor digitado.")
        if " ".join(str(actual).split())!=" ".join(str(text).split()):
            raise RuntimeError("exequente: nome digitado diverge da planilha.")
        log("exequente: nome preenchido e conferido")
    def documento_field(text,point):
        check()
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            s="".join(c for c in unicodedata.normalize("NFKD",str(s).casefold()) if not unicodedata.combining(c))
            return " ".join(s.split()).strip(" :*")
        labels=("cpf/cnpj do reu/executado","cpf/cnpj do executado","cpf/cnpj do reu","cpf/cnpj","cpf ou cnpj do reu/executado")
        found=[]
        for item in window.descendants(control_type="Edit"):
            try:
                if not item.is_visible() or not item.is_enabled():
                    continue
                names=[item.window_text(),item.element_info.name]
                try:
                    names.append(item.element_info.element.CurrentHelpText)
                except Exception:
                    pass
                if not any(norm(name) in labels for name in names):
                    continue
                rect=item.rectangle()
                if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                    found.append(item)
            except Exception:
                continue
        if len(found)!=1:
            raise RuntimeError("documento: imagem localizada, mas campo editável correspondente não identificado de forma única.")
        check()
        edit=found[0]
        edit.click_input()
        wait(.3)
        log("documento: clique no campo editável enviado")
        if not edit.has_keyboard_focus():
            raise RuntimeError("documento: campo não recebeu foco.")
        check()
        pg.hotkey("ctrl","a")
        paste(text)
        wait(.3)
        if digits(edit.get_value())!=text:
            raise RuntimeError("documento: valor digitado diverge da planilha.")
        log("documento: CPF/CNPJ preenchido e conferido")
    def valor_field(amount):
        check()
        log("valor: procurando campo de valor aplicado a todos os réus/executados")
        point,score=procurar(refs["valor"],ctx,stop,scroll=True)
        log(f"valor: imagem localizada ({score:.3f})")
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            s="".join(c for c in unicodedata.normalize("NFKD",str(s).casefold()) if not unicodedata.combining(c))
            return " ".join(s.replace(" /","/").replace("/ ","/").split()).strip(" :*")
        labels=("valor aplicado a todos os reus/executados","valor aplicado a todos os reus/executados (r$)")
        found=[]
        for item in window.descendants(control_type="Edit"):
            try:
                if not item.is_visible() or not item.is_enabled():
                    continue
                names=[item.window_text(),item.element_info.name]
                try:
                    names.append(item.element_info.element.CurrentHelpText)
                except Exception:
                    pass
                if not any(norm(name) in labels for name in names):
                    continue
                rect=item.rectangle()
                if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                    found.append(item)
            except Exception:
                continue
        if len(found)!=1:
            raise RuntimeError("valor: imagem localizada, mas campo monetário não identificado de forma única.")
        edit=found[0]
        def conferir():
            check()
            try:
                actual=parse_money(edit.get_value())
            except Exception:
                raise RuntimeError("valor: não foi possível interpretar o valor exibido no campo.")
            if actual!=amount:
                raise RuntimeError("valor: valor exibido diverge da CDA; botão não acionado.")
        check()
        edit.click_input()
        wait(.4)
        log("valor: clique no campo editável enviado")
        if not edit.has_keyboard_focus():
            raise RuntimeError("valor: campo não recebeu foco.")
        check()
        pg.hotkey("ctrl","a")
        paste(format(amount,".2f").replace(".",","))
        wait(.4)
        conferir()
        log("valor: CDA preenchida e conferida")
        return conferir, edit
    def aplicar_valor(conferir, edit):
        # Search only the row immediately beside the verified global value
        # field. Identical icons elsewhere must not participate in matching.
        check()
        conferir()
        anchor=edit.rectangle()
        width,height=ctx[1]
        ref=refs["aplicar"]
        rw,rh=ref.size
        if not (0<=anchor.left<anchor.right<=width and 0<=anchor.top<anchor.bottom<=height):
            raise RuntimeError("aplicar: campo da CDA fora da área visível.")
        left=max(0,anchor.right-rw//2)
        right=min(width,anchor.right+3*rw)
        top=max(0,anchor.top-rh//2)
        bottom=min(height,anchor.bottom+rh//2)
        if right-left<rw or bottom-top<rh:
            raise RuntimeError("aplicar: região lateral do campo não está visível.")
        log("aplicar: busca restrita à direita do campo da CDA")
        try:
            local,score=locate_unique(pg.screenshot().crop((left,top,right,bottom)),ref)
        except ValueError as exc:
            raise RuntimeError("aplicar: "+str(exc)+" na região do campo da CDA.") from exc
        point=(left+local[0],top+local[1])
        log(f"aplicar: imagem localizada na região ({score:.3f})")
        window=Desktop(backend="uia").window(handle=ctx[0])
        found=[]
        for item in window.descendants(control_type="Button"):
            try:
                if not item.is_visible() or not item.is_enabled():
                    continue
                rect=item.rectangle()
                if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                    found.append(item)
            except Exception:
                continue
        if len(found)!=1:
            raise RuntimeError("aplicar: botão não identificado de forma única pela acessibilidade; nenhum clique enviado.")
        button=found[0]
        rect=button.rectangle()
        conferir()
        check()
        if edit.rectangle()!=anchor or button.rectangle()!=rect or not button.is_enabled():
            raise RuntimeError("aplicar: campo ou botão mudou antes do clique.")
        button.click_input()
        log("aplicar: clique enviado")
        wait(1.0)
    def tratar_aviso_documento():
        # Only dismiss the precise informational message, never other alerts.
        phrase="o cpf/cnpj informado não está com situação cadastral regular/ativo na receita federal."
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            return " ".join(str(s).casefold().split()).rstrip(".")
        def alert():
            check()
            return [i for i in window.descendants(control_type="Text")
                    if i.is_visible() and norm(i.window_text())==norm(phrase)]
        for _ in range(10):
            check()
            matches=alert()
            if len(matches)>1:
                raise RuntimeError("aviso: mensagem ambígua; nenhum clique enviado.")
            if matches:
                log("aviso: situação cadastral irregular/inativa na Receita Federal.")
                # Require the OK button within the same notification container.
                parent=matches[0].parent()
                buttons=[]
                for _ in range(3):
                    if parent is None or parent.element_info.control_type in ("Document","Window","Pane"):
                        break
                    buttons=[b for b in parent.descendants(control_type="Button")
                             if b.is_visible() and b.is_enabled() and norm(b.window_text())=="ok"]
                    if buttons:
                        break
                    parent=parent.parent()
                if len(buttons)!=1:
                    raise RuntimeError("aviso: OK não identificado unicamente no aviso.")
                check()
                buttons[0].click_input()
                log("aviso: OK enviado; verificando inclusão efetiva do executado.")
                expected_doc=digits(values[4])
                expected_name=norm(values[3])
                for _ in range(10):
                    wait(.3)
                    rows=[]
                    for row in window.descendants():
                        try:
                            if row.element_info.control_type not in ("DataItem","ListItem") or not row.is_visible():
                                continue
                            texts=[row.window_text()]+[item.window_text() for item in row.descendants(control_type="Text") if item.is_visible()]
                            if any(digits(t)==expected_doc for t in texts) and any(norm(t)==expected_name for t in texts):
                                rows.append(row)
                        except Exception:
                            continue
                    if len(rows)==1:
                        log("aviso: executado identificado na grade por nome e documento; prosseguindo.")
                        return
                    if len(rows)>1:
                        raise RuntimeError("aviso: identificação ambígua na grade; registro não salvo.")
                raise RuntimeError("aviso: inclusão não confirmada após OK; registro não salvo.")
            wait(.3)
        log("aviso: mensagem específica não identificada.")
    def salvar_minuta():
        check()
        log("salvar: retornando ao topo da página")
        pg.hotkey("ctrl","home")
        wait(.5)
        check()
        pg.scroll(25)
        wait(.35)
        for delta in [0]+[20]*12:
            check()
            if delta:
                pg.scroll(delta)
                wait(.25)
            try:
                point,score=procurar(refs["salvar"],ctx,stop)
                break
            except ValueError as exc:
                if not (str(exc).startswith("Alvo não localizado") or str(exc).startswith("Alvo não encontrado")):
                    raise
        else:
            raise RuntimeError("salvar: botão não localizado após rolagem.")
        log(f"salvar: imagem localizada ({score:.3f})")
        window=Desktop(backend="uia").window(handle=ctx[0])
        found=[]
        for item in window.descendants(control_type="Button"):
            try:
                if not item.is_visible() or not item.is_enabled():
                    continue
                if item.window_text().strip().casefold()!="salvar":
                    continue
                rect=item.rectangle()
                if rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom:
                    found.append(item)
            except Exception:
                continue
        if len(found)!=1:
            raise RuntimeError("salvar: botão Salvar não identificado de forma única.")
        check()
        found[0].click_input()
        log("salvar: clique enviado uma única vez")
        wait(1.0)
        log("Salvamento solicitado. Confira o resultado no SISBAJUD; nenhum protocolo enviado.")
    def combo(key,text,search=True,allow_code=False):
        click(key)
        if search:
            paste(text)
        log(key+": aguardando opção correspondente")
        exact_option(text,allow_code)
        log(key+": opção selecionada")
    click("nova")
    wait(1.2)
    procurar(refs["cadastro"],ctx,stop,scroll=False)
    combo("juiz",values[0])
    log("Magistrado selecionado; iniciando próximo campo: Vara/Juízo")
    combo("vara","76834",allow_code=True)
    log("Vara selecionada; iniciando número do processo")
    wait(.6)
    process_field(digits(values[1]))
    combo("natureza","Execução fiscal",search=False)
    log("Natureza selecionada; iniciando nome do exequente")
    wait(.6)
    exequente_field(values[2])
    log("Exequente conferido; rolando até o final do formulário")
    point,_=rolar_ate_fim(ctx,stop,log,refs["documento"])
    documento_field(digits(values[4]),point)
    log("incluir: procurando botão azul de inclusão")
    click("incluir")
    wait(1.0)
    tratar_aviso_documento()
    log("Inclusão solicitada; iniciando preenchimento da CDA")
    conferir_valor,campo_valor=valor_field(parse_money(values[5]))
    log("aplicar: procurando botão azul de aplicação do valor")
    aplicar_valor(conferir_valor,campo_valor)
    log("Aplicação solicitada; iniciando retorno ao topo para salvar.")
    salvar_minuta()
