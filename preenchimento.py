"""Preenchimento, salvamento e confirmação de protocolo de uma minuta.
Seletores de lista exigem opção exata identificável por acessibilidade.
"""
import time
import ctypes
from ctypes import wintypes
import unicodedata
import pyautogui as pg
import pyperclip
from pywinauto import Desktop
from motor import contexto, procurar, rolar_ate_fim
from reconhecimento import locate_unique
from certidao import tratar_sem_relacionamento
from planilha import digits, parse_money, validate

def preencher(refs, values, ctx, stop, log, senha_protocolo=None):
    if validate(values):
        raise ValueError("Registro inválido.")
    if not senha_protocolo:
        raise ValueError("Informe a senha para protocolar antes da execução.")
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
        wait(.3)
    def tratar_aviso(phrase, etapa, tentativas=10):
        # Close only the exact notification and its own OK button.
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(s):
            return " ".join(str(s).casefold().split()).rstrip(".")
        def alert():
            check()
            return [i for i in window.descendants(control_type="Text")
                    if i.is_visible() and norm(i.window_text())==norm(phrase)]
        for _ in range(tentativas):
            check()
            matches=alert()
            if len(matches)>1:
                raise RuntimeError(etapa+": mensagem ambígua; nenhum clique enviado.")
            if matches:
                log(etapa+": aviso identificado: "+phrase)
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
                    raise RuntimeError(etapa+": OK não identificado unicamente no aviso.")
                check()
                buttons[0].click_input()
                log(etapa+": OK enviado.")
                for _ in range(10):
                    wait(.3)
                    if not alert():
                        log(etapa+": aviso fechado; retomando fluxo.")
                        return True
                raise RuntimeError(etapa+": aviso permanece aberto.")
            wait(.3)
        log(etapa+": aviso específico não identificado.")
        return False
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
    def abrir_protocolar():
        # Confirm only the verified dialog and only with the operator's session password.
        expected=digits(values[1])
        window=Desktop(backend="uia").window(handle=ctx[0])
        def norm(text):
            return " ".join(str(text).casefold().split())
        def details():
            items=[]
            for item in window.descendants():
                try:
                    if item.is_visible():
                        items.append((item,norm(item.window_text())))
                except Exception:
                    continue
            heading=any(label=="dados da minuta de bloqueio de valores" for _,label in items)
            process=any(digits(label)==expected for _,label in items)
            buttons=[item for item,label in items if label=="protocolar" and item.element_info.control_type=="Button" and item.is_enabled()]
            return heading and process,buttons
        log("protocolar: aguardando detalhamento e conferência do processo.")
        for _ in range(20):
            check()
            ready,buttons=details()
            if ready and len(buttons)==1:
                break
            wait(.3)
        else:
            raise RuntimeError("protocolar: detalhamento, processo ou botão não confirmado; nenhuma ação de protocolo enviada.")
        if "protocolar" in refs:
            point,score=procurar(refs["protocolar"],ctx,stop)
            rect=buttons[0].rectangle()
            if not (rect.left<=point[0]<rect.right and rect.top<=point[1]<rect.bottom):
                raise RuntimeError("protocolar: imagem não corresponde ao botão acessível.")
            log(f"protocolar: imagem conferida ({score:.3f}).")
        check()
        ready,buttons=details()
        if not ready or len(buttons)!=1:
            raise RuntimeError("protocolar: tela alterada antes do clique.")
        buttons[0].click_input()
        log("protocolar: clique para abrir confirmação enviado.")
        for _ in range(25):
            wait(.2)
            items=[]
            for item in window.descendants():
                try:
                    if item.is_visible():
                        items.append((item,norm(item.window_text())))
                except Exception:
                    continue
            prompt=any("digite sua senha para confirmar a protocolização" in label for _,label in items)
            cancel=any(label=="cancelar" and item.element_info.control_type=="Button" for item,label in items)
            confirm=any(label=="confirmar" and item.element_info.control_type=="Button" for item,label in items)
            if prompt and cancel and confirm:
                log("protocolar: janela de senha localizada.")
                break
        else:
            raise RuntimeError("protocolar: janela de confirmação não reconhecida; nenhuma senha inserida nem confirmação enviada.")
        if not senha_protocolo:
            raise RuntimeError("protocolar: senha obrigatória não fornecida; nenhuma confirmação enviada.")

        def modal_controls():
            # Chromium may flatten the dialog or expose its controls under
            # different parents. Bind them by unique labels and geometry.
            prompts=[]
            edits=[]
            confirms=[]
            cancels=[]
            for item in window.descendants():
                try:
                    if not item.is_visible():
                        continue
                    kind=item.element_info.control_type
                    if kind=="Edit":
                        if item.is_enabled() and bool(item.element_info.element.CurrentIsPassword):
                            edits.append(item)
                        continue
                    label=norm(item.window_text())
                    if "digite sua senha para confirmar a protocolização" in label:
                        prompts.append(item)
                    if kind=="Button":
                        if label=="confirmar":
                            confirms.append(item)
                        elif label=="cancelar" and item.is_enabled():
                            cancels.append(item)
                except Exception:
                    continue
            def dedup(items):
                result={}
                for item in items:
                    try:
                        rect=item.rectangle()
                        key=(rect.left,rect.top,rect.right,rect.bottom)
                        result[key]=item
                    except Exception:
                        continue
                return list(result.values())
            edits,confirms,cancels=map(dedup,(edits,confirms,cancels))
            matches=[]
            for edit in edits:
                er=edit.rectangle()
                for confirm in confirms:
                    cr=confirm.rectangle()
                    for cancel in cancels:
                        ar=cancel.rectangle()
                        if not (er.bottom<=cr.top+8 and er.bottom<=ar.top+8
                                and abs(cr.top-ar.top)<=20 and ar.right<=cr.left+12
                                and er.left<=ar.left and cr.right<=er.right+40
                                and cr.top-er.bottom<=250):
                            continue
                        if any(p.rectangle().top<=er.top+8
                               and p.rectangle().bottom>=er.top-180
                               and p.rectangle().left<=er.right
                               and p.rectangle().right>=er.left for p in prompts):
                            matches.append((edit,confirm))
            if len(matches)!=1:
                return None,(len(prompts),len(edits),len(cancels),len(confirms),len(matches))
            return matches[0],None

        for _ in range(15):
            check()
            controls,diagnostic=modal_controls()
            if controls is not None:
                break
            wait(.2)
        else:
            log("protocolar: diagnóstico (mensagem, campos protegidos, Cancelar, Confirmar, combinações): "+str(diagnostic))
            raise RuntimeError("protocolar: campo protegido de senha ou botão Confirmar não identificado unicamente.")
        log("protocolar: campo protegido e botão Confirmar identificados na janela.")
        edit,confirm_button=controls
        edit_id=tuple(edit.element_info.runtime_id or ())
        confirm_id=tuple(confirm_button.element_info.runtime_id or ())
        if not edit_id or not confirm_id:
            raise RuntimeError("protocolar: identidade dos controles não confirmada.")
        try:
            check()
            edit.click_input()
            check()
            if not edit.has_keyboard_focus():
                raise RuntimeError("foco não confirmado")
            if any(ord(ch)<32 or ord(ch)==127 for ch in senha_protocolo):
                raise RuntimeError("caractere de controle não permitido")
            if confirm_button.is_enabled():
                raise RuntimeError("campo não está no estado inicial esperado")
            # Send real Unicode keyboard events, which trigger the web form's
            # input listeners, unlike UIA ValuePattern in some Chromium forms.
            # No clipboard and no interpretation of punctuation as shortcuts.
            class MOUSEINPUT(ctypes.Structure):
                _fields_=[("dx",wintypes.LONG),("dy",wintypes.LONG),
                          ("mouseData",wintypes.DWORD),("dwFlags",wintypes.DWORD),
                          ("time",wintypes.DWORD),("dwExtraInfo",ctypes.c_size_t)]
            class KEYBDINPUT(ctypes.Structure):
                _fields_=[("wVk",wintypes.WORD),("wScan",wintypes.WORD),
                          ("dwFlags",wintypes.DWORD),("time",wintypes.DWORD),
                          ("dwExtraInfo",ctypes.c_size_t)]
            class HARDWAREINPUT(ctypes.Structure):
                _fields_=[("uMsg",wintypes.DWORD),("wParamL",wintypes.WORD),("wParamH",wintypes.WORD)]
            class INPUTUNION(ctypes.Union):
                _fields_=[("mi",MOUSEINPUT),("ki",KEYBDINPUT),("hi",HARDWAREINPUT)]
            class INPUT(ctypes.Structure):
                _fields_=[("type",wintypes.DWORD),("data",INPUTUNION)]
            send=ctypes.windll.user32.SendInput
            send.argtypes=[wintypes.UINT,ctypes.POINTER(INPUT),ctypes.c_int]
            send.restype=wintypes.UINT
            pg.hotkey("ctrl","a")
            check()
            if not edit.has_keyboard_focus():
                raise RuntimeError("foco alterado")
            pg.press("backspace")
            for ch in senha_protocolo:
                check()
                if not edit.has_keyboard_focus():
                    raise RuntimeError("foco alterado")
                encoded=ch.encode("utf-16-le")
                units=[int.from_bytes(encoded[i:i+2],"little") for i in range(0,len(encoded),2)]
                events=(INPUT*(2*len(units)))()
                for i,unit in enumerate(units):
                    for j,flags in enumerate((0x0004,0x0006)):
                        events[2*i+j].type=1
                        events[2*i+j].data.ki=KEYBDINPUT(0,unit,flags,0,0)
                if send(len(events),events,ctypes.sizeof(INPUT))!=len(events):
                    raise RuntimeError("digitação interrompida")
                if stop.wait(.025):
                    raise RuntimeError("interrompido")
            check()
            if not edit.has_keyboard_focus():
                raise RuntimeError("foco alterado")
        except Exception:
            raise RuntimeError("protocolar: não foi possível preencher o campo protegido; nenhuma confirmação enviada.") from None
        log("protocolar: digitação da senha enviada ao campo protegido; aguardando habilitação de Confirmar.")
        for _ in range(15):
            wait(.2)
            controls,diagnostic=modal_controls()
            if controls is None:
                raise RuntimeError("protocolar: janela alterada; nenhuma confirmação enviada.")
            current_edit,current_confirm=controls
            if tuple(current_edit.element_info.runtime_id or ())!=edit_id or tuple(current_confirm.element_info.runtime_id or ())!=confirm_id:
                raise RuntimeError("protocolar: controles alterados; nenhuma confirmação enviada.")
            if current_confirm.is_enabled():
                check()
                current_confirm.click_input()
                log("protocolar: clique em Confirmar enviado uma única vez. Verifique o resultado no SISBAJUD.")
                return "confirmacao_enviada"
        raise RuntimeError("protocolar: Confirmar permaneceu desabilitado; nenhuma confirmação enviada.")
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
    tratar_aviso("O CPF/CNPJ informado não está com situação cadastral regular/ativo na Receita Federal.", "aviso cadastral")
    log("Inclusão solicitada; iniciando preenchimento da CDA")
    conferir_valor,campo_valor=valor_field(parse_money(values[5]))
    log("aplicar: procurando botão azul de aplicação do valor")
    aplicar_valor(conferir_valor,campo_valor)
    tratar_aviso("Ordem transformada em solidária.", "aviso ordem solidária", tentativas=3)
    outcome=tratar_sem_relacionamento(values,ctx,stop,log,wait,refs)
    if outcome is True:
        return "certidao"
    if outcome=="nome_divergente":
        return outcome
    if outcome=="com_relacionamento":
        log("Com relacionamento: iniciando salvamento da minuta.")
        salvar_minuta()
        return abrir_protocolar()
    raise RuntimeError("Resultado da conferência não reconhecido.")
