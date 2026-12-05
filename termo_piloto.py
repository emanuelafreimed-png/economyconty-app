import hashlib
import io
import os
import smtplib
import textwrap
import uuid
from datetime import datetime
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from PIL import Image, ImageDraw, ImageFont


EMAIL_DESTINO_PADRAO = "emanuela.freimed@gmail.com"

TITULO_TERMO_PILOTO = "TERMO DE PARTICIPAÇÃO E USO — TESTE PILOTO ECONOMYCONTY"

SECOES_TERMO_PILOTO = [
    (
        "1. OBJETIVO",
        "O EconomyContY é uma plataforma de organização e gestão financeira pessoal, disponível em https://economyconty.streamlit.app/. O teste piloto, gratuito, será realizado de 16/11/2026 a 20/12/2026 com um grupo inicial de 10 participantes, sob responsabilidade de Fb Consulte Economy ContY."
    ),
    (
        "2. PARTICIPAÇÃO VOLUNTÁRIA",
        "A participação é voluntária. O participante pode deixar de usar a plataforma e solicitar o encerramento a qualquer momento. Eventual contratação futura dependerá de proposta e aceite específicos."
    ),
    (
        "3. CONSULTORIA COM A ECONOMISTA EMANUELA FREIRES",
        "Após o aceite, a empresa entrará em contato para agendar o primeiro atendimento com Emanuela Freires, conforme a disponibilidade do participante e da economista. A consultoria permite esclarecer dúvidas, interpretar indicadores, relatórios e simulações, e definir prioridades para receitas, despesas e metas financeiras."
    ),
    (
        "3.1. AUTORIZAÇÃO PARA GRAVAÇÃO DOS ENCONTROS",
        "Comunicado previamente sobre a gravação, o participante poderá autorizar que os encontros sejam gravados em áudio e/ou vídeo, exclusivamente para registro, acompanhamento, avaliação e melhoria do teste piloto. As gravações serão confidenciais, com acesso restrito, sem divulgação pública ou uso publicitário sem autorização específica e separada. A autorização pode ser recusada ou retirada a qualquer momento, sem prejuízo à participação ou à consultoria."
    ),
    (
        "4. SUGESTÕES E AJUSTES NO APLICATIVO",
        "O participante pode propor melhorias, relatar erros e dificuldades de uso pelo contato indicado. O envio é facultativo; a equipe decidirá quais ajustes incorporar. Nome, imagem, voz ou depoimento identificável só serão divulgados com autorização específica e separada."
    ),
    (
        "5. CONFIDENCIALIDADE E CONDUTA",
        "Até o encerramento do piloto, informações não públicas recebidas no teste ou na consultoria devem ser usadas somente para os fins do piloto e não compartilhadas sem autorização prévia e por escrito. O participante deve agir com respeito e boa-fé com Emanuela Freires, a equipe e os demais participantes. Uso do nome, marca ou logotipo do EconomyContY, ou do nome ou imagem de Emanuela Freires, que sugira representação, parceria ou endosso também depende de autorização prévia e por escrito. São preservados o direito de crítica, o relato de problemas, sugestões e os direitos perante autoridades competentes."
    ),
    (
        "6. USO SEGURO DA PLATAFORMA",
        "A plataforma pode apresentar erros, indisponibilidade ou mudanças durante o piloto. Use dados fictícios; não insira documentos reais, dados bancários, senhas ou informações pessoais de terceiros. Confira dados e premissas antes de usar resultados em decisões financeiras, contábeis ou tributárias."
    ),
    (
        "7. CUIDADOS COM A CONTA",
        "Preserve sua senha e comunique suspeitas de acesso indevido. É vedado acessar contas alheias, comprometer a plataforma ou utilizá-la para fins ilícitos."
    ),
    (
        "8. PRIVACIDADE",
        "O Aviso de Privacidade descreve o tratamento de dados pessoais no piloto. Antes do envio de informações pessoais ou financeiras para a consultoria, serão informados os dados solicitados, sua finalidade e o canal de envio."
    ),
    (
        "9. ENCERRAMENTO",
        "O responsável pode encerrar o piloto ou suspender acessos em caso de uso indevido, comunicando os participantes quando possível. Permanecem assegurados os direitos previstos na legislação aplicável."
    ),
]

TEXTO_ACEITE_OBRIGATORIO = (
    "Li e aceito o Termo de Participação e Uso do Teste Piloto EconomyContY, "
    "incluindo os compromissos de confidencialidade e de conduta previstos na seção 5."
)

TEXTO_AUTORIZACAO_GRAVACAO = (
    "Autorizo a gravação dos encontros de consultoria, nos termos desta seção."
)


def gerar_protocolo_e_hash(
    nome_assinante: str,
    usuario: str,
    cpf: str,
    email_participante: str,
    autoriza_gravacao: bool,
    assinado_em_iso: str,
):
    protocolo = f"EC-PILOTO-{str(uuid.uuid4())[:8].upper()}"
    corpo_hash = "|".join([
        TITULO_TERMO_PILOTO,
        protocolo,
        str(usuario or "").strip().lower(),
        str(nome_assinante or "").strip(),
        str(cpf or "").strip(),
        str(email_participante or "").strip().lower(),
        "GRAVACAO_SIM" if autoriza_gravacao else "GRAVACAO_NAO",
        str(assinado_em_iso),
    ])
    hash_sha256 = hashlib.sha256(corpo_hash.encode("utf-8")).hexdigest().upper()
    return protocolo, hash_sha256


def _carregar_fonte(tamanho: int, negrito: bool = False, serif: bool = False, italico: bool = False):
    candidatos = []
    if serif:
        if negrito:
            candidatos += [
                r"C:\Windows\Fonts\georgiab.ttf",
                r"C:\Windows\Fonts\timesbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            ]
        elif italico:
            candidatos += [
                r"C:\Windows\Fonts\georgiai.ttf",
                r"C:\Windows\Fonts\timesi.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
            ]
        else:
            candidatos += [
                r"C:\Windows\Fonts\georgia.ttf",
                r"C:\Windows\Fonts\times.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            ]
    else:
        if negrito:
            candidatos += [
                r"C:\Windows\Fonts\calibrib.ttf",
                r"C:\Windows\Fonts\arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            ]
        elif italico:
            candidatos += [
                r"C:\Windows\Fonts\calibrii.ttf",
                r"C:\Windows\Fonts\ariali.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
            ]
        else:
            candidatos += [
                r"C:\Windows\Fonts\calibri.ttf",
                r"C:\Windows\Fonts\arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]

    for caminho in candidatos:
        if os.path.exists(caminho):
            try:
                return ImageFont.truetype(caminho, tamanho)
            except Exception:
                continue

    try:
        return ImageFont.load_default(size=tamanho)
    except Exception:
        return ImageFont.load_default()


def _quebrar_texto_por_largura(draw: ImageDraw.ImageDraw, texto: str, font, max_largura: int):
    palavras = texto.split()
    linhas = []
    atual = ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        try:
            largura = draw.textlength(teste, font=font)
        except Exception:
            largura = len(teste) * 8
        if largura <= max_largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def _formatar_data_extenso_pt(dt: datetime) -> str:
    meses = [
        "janeiro", "fevereiro", "março", "abril", "maio", "junho",
        "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"
    ]
    return f"{dt.day:02d} de {meses[dt.month - 1]} de {dt.year} às {dt.strftime('%H:%M:%S')}"


def gerar_pdf_termo_assinado(
    nome_assinante: str,
    usuario: str,
    cpf: str = "",
    email_participante: str = "",
    autoriza_gravacao: bool = True,
    protocolo: str = "",
    hash_sha256: str = "",
    assinado_em_dt: datetime | None = None,
    base_dir: str | None = None,
) -> bytes:
    """
    Gera o PDF oficial (A4, 1 página) do Termo de Participação e Uso — Teste Piloto EconomyContY
    assinado eletronicamente pelo participante, mantendo o layout institucional da marca.
    """
    if assinado_em_dt is None:
        assinado_em_dt = datetime.now()
    if not base_dir:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    if not protocolo or not hash_sha256:
        protocolo, hash_sha256 = gerar_protocolo_e_hash(
            nome_assinante=nome_assinante,
            usuario=usuario,
            cpf=cpf,
            email_participante=email_participante,
            autoriza_gravacao=autoriza_gravacao,
            assinado_em_iso=assinado_em_dt.strftime("%Y-%m-%d %H:%M:%S"),
        )

    # Dimensões A4 em 150 DPI
    W, H = 1240, 1754
    COR_PETROLEO = (17, 45, 48)
    COR_DOURADO = (194, 163, 92)
    COR_MARFIM = (247, 244, 237)
    COR_TEXTO = (26, 38, 42)
    COR_SUB = (70, 90, 95)
    COR_VERDE_OK = (16, 138, 92)
    COR_BRANCO = (255, 255, 255)

    img = Image.new("RGB", (W, H), COR_MARFIM)
    draw = ImageDraw.Draw(img)

    # Fontes
    f_marca = _carregar_fonte(54, negrito=False, serif=True)
    f_sub_topo = _carregar_fonte(18, negrito=False, serif=False)
    f_titulo = _carregar_fonte(30, negrito=True, serif=False)
    f_sec_tit = _carregar_fonte(17, negrito=True, serif=False)
    f_sec_txt = _carregar_fonte(16, negrito=False, serif=False)
    f_aceite_lbl = _carregar_fonte(18, negrito=True, serif=False)
    f_aceite_txt = _carregar_fonte(17, negrito=True, serif=False)
    f_campo_lbl = _carregar_fonte(15, negrito=False, serif=False)
    f_campo_val = _carregar_fonte(20, negrito=True, serif=False)
    f_assinatura = _carregar_fonte(28, negrito=False, serif=True, italico=True)
    f_selo_tit = _carregar_fonte(15, negrito=True, serif=False)
    f_selo_txt = _carregar_fonte(13, negrito=False, serif=False)
    f_rodape = _carregar_fonte(16, negrito=False, serif=False)

    # 1. CABEÇALHO INSTITUCIONAL
    HEADER_H = 172
    draw.rectangle([0, 0, W, HEADER_H], fill=COR_PETROLEO)
    draw.rectangle([0, HEADER_H, W, HEADER_H + 10], fill=COR_DOURADO)

    # Logo à esquerda
    logo_path = os.path.join(base_dir, "logo_economyconty.jpg")
    if os.path.exists(logo_path):
        try:
            logo_im = Image.open(logo_path).convert("RGB")
            logo_im.thumbnail((160, 146), Image.Resampling.LANCZOS)
            lx = 46
            ly = (HEADER_H - logo_im.height) // 2
            draw.rectangle([lx - 3, ly - 3, lx + logo_im.width + 3, ly + logo_im.height + 3], outline=COR_DOURADO, width=2)
            img.paste(logo_im, (lx, ly))
        except Exception:
            pass

    draw.text((246, 36), "Economy ContY", fill=(238, 224, 185), font=f_marca)
    draw.text((248, 108), "TERMO DE PARTICIPAÇÃO E USO  —  TESTE PILOTO ECONOMYCONTY", fill=(208, 222, 224), font=f_sub_topo)

    # 2. TÍTULO PRINCIPAL
    MARGIN_X = 68
    MAX_W = W - (MARGIN_X * 2)
    y = HEADER_H + 34
    draw.text((MARGIN_X, y), TITULO_TERMO_PILOTO, fill=COR_PETROLEO, font=f_titulo)
    y += 48

    # 3. CLÁUSULAS 1 A 9
    for tit_sec, corpo_sec in SECOES_TERMO_PILOTO:
        draw.text((MARGIN_X, y), tit_sec, fill=COR_PETROLEO, font=f_sec_tit)
        y += 22
        linhas = _quebrar_texto_por_largura(draw, corpo_sec, f_sec_txt, MAX_W)
        for ln in linhas:
            draw.text((MARGIN_X, y), ln, fill=COR_TEXTO, font=f_sec_txt)
            y += 20

        if tit_sec.startswith("3.1."):
            y += 4
            # Caixinha visual da seção 3.1 (Autorização de Gravação)
            bx, by = MARGIN_X, y + 1
            draw.rectangle([bx, by, bx + 17, by + 17], fill=COR_VERDE_OK if autoriza_gravacao else COR_BRANCO, outline=COR_PETROLEO, width=2)
            if autoriza_gravacao:
                draw.line([bx + 3, by + 9, bx + 7, by + 13, bx + 14, by + 4], fill=COR_BRANCO, width=3)
            txt_grav = (
                "SIM — " + TEXTO_AUTORIZACAO_GRAVACAO
                if autoriza_gravacao
                else "NÃO — Não autorizo a gravação dos encontros de consultoria neste momento (sem prejuízo à participação)."
            )
            draw.text((bx + 26, y), txt_grav, fill=COR_PETROLEO, font=f_sec_tit)
            y += 24
        y += 10

    # 4. QUADRO DE ACEITE OBRIGATÓRIO
    y += 4
    box_h = 68
    draw.rounded_rectangle(
        [MARGIN_X, y, W - MARGIN_X, y + box_h],
        radius=10,
        fill=COR_BRANCO,
        outline=COR_DOURADO,
        width=2
    )
    draw.text((MARGIN_X + 20, y + 22), "ACEITE", fill=(154, 118, 45), font=f_aceite_lbl)

    cbx, cby = MARGIN_X + 122, y + 19
    draw.rectangle([cbx, cby, cbx + 22, cby + 22], fill=COR_VERDE_OK, outline=COR_PETROLEO, width=2)
    draw.line([cbx + 4, cby + 11, cbx + 9, cby + 17, cbx + 18, cby + 5], fill=COR_BRANCO, width=3)

    linhas_ac = _quebrar_texto_por_largura(draw, TEXTO_ACEITE_OBRIGATORIO, f_aceite_txt, MAX_W - 175)
    ay = y + 14
    for ln_ac in linhas_ac:
        draw.text((cbx + 34, ay), ln_ac, fill=COR_PETROLEO, font=f_aceite_txt)
        ay += 22
    y += box_h + 24

    # 5. CAMPOS DO PARTICIPANTE & DATA
    col_dir_x = MARGIN_X + 560
    draw.text((MARGIN_X, y), "Nome do participante", fill=COR_SUB, font=f_campo_lbl)
    draw.text((col_dir_x, y), "Data e hora da assinatura eletrônica", fill=COR_SUB, font=f_campo_lbl)
    y += 22
    draw.text((MARGIN_X, y), str(nome_assinante).strip(), fill=COR_PETROLEO, font=f_campo_val)
    draw.text((col_dir_x, y), _formatar_data_extenso_pt(assinado_em_dt), fill=COR_PETROLEO, font=f_campo_val)
    y += 30
    draw.rectangle([MARGIN_X, y, MARGIN_X + 520, y + 8], fill=COR_PETROLEO)
    draw.rectangle([col_dir_x, y, W - MARGIN_X, y + 8], fill=COR_PETROLEO)
    y += 22

    # CPF e E-mail (quando informados)
    cpf_fmt = str(cpf or "").strip() or "Não informado"
    email_fmt = str(email_participante or "").strip() or "Não informado"
    draw.text((MARGIN_X, y), f"CPF: {cpf_fmt}   |   Usuário: @{str(usuario).strip()}   |   E-mail: {email_fmt}", fill=COR_SUB, font=f_campo_lbl)
    y += 26

    # 6. ASSINATURA ELETRÔNICA & SELO DE AUTENTICIDADE
    draw.text((MARGIN_X, y), "Assinatura eletrônica do participante", fill=COR_SUB, font=f_campo_lbl)
    y += 20
    draw.text((MARGIN_X + 6, y), str(nome_assinante).strip(), fill=(22, 68, 72), font=f_assinatura)
    y += 38
    draw.rectangle([MARGIN_X, y, MARGIN_X + 540, y + 6], fill=COR_PETROLEO)
    y += 18

    # Caixa de Selo Digital de Autenticidade (esquerda) + Miniatura Manu/Marca (direita)
    selo_w = MAX_W - 150
    selo_h = 98
    draw.rounded_rectangle(
        [MARGIN_X, y, MARGIN_X + selo_w, y + selo_h],
        radius=10,
        fill=(235, 242, 240),
        outline=COR_VERDE_OK,
        width=2
    )
    draw.text((MARGIN_X + 16, y + 10), "ASSINATURA ELETRÔNICA REGISTRADA NA PLATAFORMA ECONOMYCONTY", fill=COR_VERDE_OK, font=f_selo_tit)
    draw.text((MARGIN_X + 16, y + 32), f"Protocolo: {protocolo}   •   Data/Hora: {assinado_em_dt.strftime('%d/%m/%Y %H:%M:%S')}", fill=COR_PETROLEO, font=f_selo_txt)
    draw.text((MARGIN_X + 16, y + 52), f"Hash SHA-256: {hash_sha256}", fill=COR_SUB, font=f_selo_txt)
    draw.text(
        (MARGIN_X + 16, y + 72),
        "Validade jurídica: Assinatura eletrônica com autenticação por login/senha pessoal (MP nº 2.200-2/2001 e Lei nº 14.063/2020).",
        fill=COR_SUB,
        font=f_selo_txt
    )

    # Miniatura da Manu no canto inferior direito (igual ao PDF de referência)
    manu_path = os.path.join(base_dir, "manu_face.png")
    if os.path.exists(manu_path):
        try:
            manu_im = Image.open(manu_path).convert("RGBA")
            manu_im.thumbnail((116, 116), Image.Resampling.LANCZOS)
            mx = W - MARGIN_X - manu_im.width
            my = y - 10
            fundo_m = Image.new("RGB", manu_im.size, COR_MARFIM)
            fundo_m.paste(manu_im, mask=manu_im.split()[3])
            draw.rounded_rectangle([mx - 4, my - 4, mx + manu_im.width + 4, my + manu_im.height + 4], radius=12, outline=COR_DOURADO, width=2)
            img.paste(fundo_m, (mx, my))
        except Exception:
            pass

    # 7. RODAPÉ INSTITUCIONAL
    FOOTER_H = 54
    draw.rectangle([0, H - FOOTER_H - 8, W, H - FOOTER_H], fill=COR_DOURADO)
    draw.rectangle([0, H - FOOTER_H, W, H], fill=COR_PETROLEO)
    draw.text((MARGIN_X, H - FOOTER_H + 17), "Emanuela Freires  •  EconomyContY", fill=COR_BRANCO, font=f_rodape)
    txt_dir_rod = "Termo Assinado Eletronicamente  •  1 página"
    try:
        lw_rod = draw.textlength(txt_dir_rod, font=f_rodape)
    except Exception:
        lw_rod = 320
    draw.text((W - MARGIN_X - lw_rod, H - FOOTER_H + 17), txt_dir_rod, fill=(208, 222, 224), font=f_rodape)

    buf = io.BytesIO()
    img.save(buf, format="PDF", resolution=150.0, title="Termo de Participacao e Uso - Teste Piloto EconomyContY", author="EconomyContY")
    return buf.getvalue()


def obter_credenciais_smtp_termos(cfg_banco: dict | None = None, st_secrets=None) -> dict:
    """
    Resolve as configurações de envio de e-mail buscando em:
    1) Configurações salvas no banco (⚙️ Configurações)
    2) st.secrets (Streamlit Cloud)
    3) Variáveis de ambiente
    """
    cfg_banco = cfg_banco or {}

    def _ler_secret(chave: str) -> str:
        if st_secrets is not None:
            try:
                if chave in st_secrets:
                    return str(st_secrets[chave]).strip()
            except Exception:
                pass
        return str(os.getenv(chave, "")).strip()

    email_destino = (
        str(cfg_banco.get("email_destino_termos", "")).strip()
        or _ler_secret("EMAIL_DESTINO_TERMOS")
        or EMAIL_DESTINO_PADRAO
    )
    smtp_email = (
        str(cfg_banco.get("smtp_remetente", "")).strip()
        or _ler_secret("SMTP_EMAIL")
    )
    smtp_senha = (
        str(cfg_banco.get("smtp_senha_app", "")).strip()
        or _ler_secret("SMTP_SENHA_APP")
    )
    smtp_servidor = (
        str(cfg_banco.get("smtp_servidor", "")).strip()
        or _ler_secret("SMTP_SERVIDOR")
        or "smtp.gmail.com"
    )
    smtp_porta_str = (
        str(cfg_banco.get("smtp_porta", "")).strip()
        or _ler_secret("SMTP_PORTA")
        or "587"
    )
    try:
        smtp_porta = int(smtp_porta_str)
    except Exception:
        smtp_porta = 587

    return {
        "email_destino": email_destino,
        "smtp_email": smtp_email,
        "smtp_senha": smtp_senha,
        "smtp_servidor": smtp_servidor,
        "smtp_porta": smtp_porta,
    }


def enviar_termo_assinado_email(
    pdf_bytes: bytes,
    nome_assinante: str,
    usuario: str,
    cpf: str,
    email_participante: str,
    autoriza_gravacao: bool,
    protocolo: str,
    hash_sha256: str,
    assinado_em_str: str,
    smtp_cfg: dict,
):
    """
    Envia o PDF do Termo de Participação assinado como anexo para o e-mail da administradora
    (Emanuela) e, se o participante informou e-mail válido, envia cópia para o participante.
    """
    email_destino = str(smtp_cfg.get("email_destino") or EMAIL_DESTINO_PADRAO).strip()
    smtp_email = str(smtp_cfg.get("smtp_email") or "").strip()
    smtp_senha = str(smtp_cfg.get("smtp_senha") or "").replace(" ", "").strip()
    smtp_servidor = str(smtp_cfg.get("smtp_servidor") or "smtp.gmail.com").strip()
    smtp_porta = int(smtp_cfg.get("smtp_porta") or 587)

    if not smtp_email or not smtp_senha:
        return False, "SMTP não configurado (PDF salvo com segurança no banco de dados para download no painel)."

    destinatarios = [email_destino]
    if email_participante and "@" in email_participante and email_participante.strip().lower() != email_destino.lower():
        destinatarios.append(email_participante.strip())

    try:
        msg = MIMEMultipart("mixed")
        msg["Subject"] = f"✍️ Termo Piloto Assinado — {nome_assinante} ({protocolo}) | EconomyContY"
        msg["From"] = f"EconomyContY • Assinatura Digital <{smtp_email}>"
        msg["To"] = email_destino
        if len(destinatarios) > 1:
            msg["Cc"] = destinatarios[1]

        grav_txt = "SIM (Autorizou gravação dos encontros)" if autoriza_gravacao else "NÃO (Optou por não autorizar gravação)"
        corpo_html = f"""
        <div style="font-family: Arial, sans-serif; color: #193035; max-width: 620px; margin: 0 auto; border: 1px solid #DCD7C8; border-radius: 10px; overflow: hidden;">
            <div style="background: #193035; color: #F9F8F4; padding: 20px 24px; border-bottom: 4px solid #C2A35C;">
                <div style="font-size: 11px; color: #C2A35C; font-weight: bold; letter-spacing: 1.5px;">ECONOMYCONTY • TESTE PILOTO</div>
                <div style="font-size: 20px; font-weight: bold; margin-top: 4px;">✍️ Novo Termo de Uso Assinado Eletronicamente</div>
            </div>
            <div style="background: #F9F8F4; padding: 22px 24px; line-height: 1.6; font-size: 14px;">
                <p>Olá, <b>Emanuela</b>!</p>
                <p>O(a) participante abaixo leu e assinou eletronicamente o <b>Termo de Participação e Uso — Teste Piloto EconomyContY</b> dentro da plataforma. O arquivo <b>PDF oficial assinado</b> segue em anexo neste e-mail.</p>
                <div style="background: #FFFFFF; border-left: 4px solid #10B981; border: 1px solid #DCD7C8; padding: 14px 16px; border-radius: 6px; margin: 14px 0;">
                    <b>• Participante:</b> {nome_assinante}<br>
                    <b>• Usuário de Acesso:</b> @{usuario}<br>
                    <b>• CPF:</b> {cpf or 'Não informado'}<br>
                    <b>• E-mail do Participante:</b> {email_participante or 'Não informado'}<br>
                    <b>• Autorização de Gravação (Seção 3.1):</b> {grav_txt}<br>
                    <b>• Data/Hora da Assinatura:</b> {assinado_em_str}<br>
                    <b>• Protocolo:</b> <code>{protocolo}</code><br>
                    <b>• Hash SHA-256:</b> <code style="font-size: 11px;">{hash_sha256}</code>
                </div>
                <p style="font-size: 12px; color: #556;">Documento gerado e autenticado eletronicamente pelo aplicativo EconomyContY (MP nº 2.200-2/2001 e Lei nº 14.063/2020).</p>
            </div>
        </div>
        """
        msg.attach(MIMEText(corpo_html, "html", "utf-8"))

        nome_arq_limpo = "".join(c if c.isalnum() else "_" for c in nome_assinante.strip()).strip("_")[:40] or usuario
        nome_pdf = f"Termo_Piloto_EconomyContY_{nome_arq_limpo}_{protocolo}.pdf"
        anexo = MIMEApplication(pdf_bytes, _subtype="pdf")
        anexo.add_header("Content-Disposition", "attachment", filename=nome_pdf)
        msg.attach(anexo)

        if smtp_porta == 465:
            with smtplib.SMTP_SSL(smtp_servidor, smtp_porta, timeout=25) as server:
                server.login(smtp_email, smtp_senha)
                server.sendmail(smtp_email, destinatarios, msg.as_string())
        else:
            with smtplib.SMTP(smtp_servidor, smtp_porta, timeout=25) as server:
                server.starttls()
                server.login(smtp_email, smtp_senha)
                server.sendmail(smtp_email, destinatarios, msg.as_string())

        return True, f"✅ PDF assinado enviado com sucesso para {', '.join(destinatarios)}!"
    except Exception as e:
        return False, f"Falha no envio SMTP ({str(e)}). O PDF permanece salvo no banco para download."
