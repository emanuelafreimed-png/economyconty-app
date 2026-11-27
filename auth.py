import sqlite3
import hashlib
import os
from datetime import datetime

DB_NAME = "financas_comercial.db"

TERMO_ACEITE_LGPD_TEXTO = """
#### 📜 TERMO DE ACEITE, PRIVACIDADE DE DADOS (LGPD) E REGRAS DE USO — PROGRAMA DE TESTES (BETA)
**Aplicativo:** EconomyContY • Inteligência Financeira & Patrimonial

Ao criar sua conta ou acessar o ambiente de testes do **EconomyContY**, você declara ter lido e concordado com as diretrizes abaixo:

**1. Finalidade do Ambiente de Testes (Versão Beta)**
* **1.1.** O aplicativo encontra-se em fase de **avaliação e homologação (Beta Test)**, tendo como objetivo validar funcionalidades de organização financeira pessoal, Regra 50/30/20, leitura inteligente de cupons/extratos, gestão de patrimônio e planejamento de metas (*Sonhos & Caixinhas*).
* **1.2. Isenção de Consultoria Regulatória:** Os indicadores, projeções de CDI/Selic e análises geradas pela assistente virtual **Manu** possuem caráter exclusivamente **educativo, informativo e organizacional**, não configurando recomendação oficial de compra/venda de ativos (CVM) ou declaração oficial de Imposto de Renda junto à Receita Federal.

**2. Segurança e Privacidade dos Seus Dados (Conformidade LGPD — Lei nº 13.709/2018)**
* **2.1. Criptografia de Credenciais:** Sua senha de acesso é protegida por criptografia unidirecional **SHA-256 combinada com Salt aleatório de 128 bits**. Nem mesmo os administradores do sistema têm acesso à sua senha em texto aberto.
* **2.2. Isolamento de Conta (Multi-Tenant):** Todos os lançamentos, metas, patrimônio, caixinhas e faturas cadastrados são vinculados exclusivamente ao seu identificador único (`user_id`), sendo invisíveis para outros usuários do sistema.
* **2.3. Ausência de Vínculo Bancário Direto:** O EconomyContY **NÃO solicita e NÃO armazena** senhas bancárias, tokens, número completo de cartão de crédito, CVV ou CPF, e não realiza movimentações financeiras reais.
* **2.4. Processamento Volátil de Documentos e Imagens:** Fotos de cupons fiscais, recibos, PDFs e planilhas CSV/Excel enviados para importação são processados **apenas em memória temporária (RAM)** para extração dos textos e valores, **não ficando armazenados como arquivos de imagem/documento** no servidor.
* **2.5. Autonomia e Exclusão (Art. 18 da LGPD):** Você possui controle total sobre seus registros, podendo editar, exportar ou excluir definitivamente seus lançamentos, faturas, metas e dados patrimoniais a qualquer momento dentro do próprio aplicativo.

**3. Recomendações e Regras para o Testador**
* **3.1.** Durante o período de testes em nuvem, recomendamos que o usuário **mantenha cópia/backup próprio** de suas planilhas originais, pois atualizações técnicas da versão Beta podem ocorrer.
* **3.2.** Nunca insira senhas bancárias ou códigos de segurança nos campos de descrição.
* **3.3.** O usuário compromete-se a reportar eventuais falhas (*bugs*) ou sugestões de melhoria à equipe responsável pelo projeto e a não compartilhar indevidamente credenciais de acesso.
"""

def _gerar_hash(senha, salt=None):
    if salt is None:
        salt = os.urandom(16).hex()
    hash_obj = hashlib.sha256((senha + salt).encode('utf-8'))
    return hash_obj.hexdigest(), salt

def init_auth_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            nome TEXT NOT NULL,
            senha_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            plano TEXT DEFAULT 'Gratuito',
            criado_em TEXT,
            aceite_termos_em TEXT
        )
    ''')
    c.execute("PRAGMA table_info(usuarios)")
    cols_usr = [col[1] for col in c.fetchall()]
    if "aceite_termos_em" not in cols_usr:
        c.execute("ALTER TABLE usuarios ADD COLUMN aceite_termos_em TEXT")
    
    # Criar um usuário demo padrão caso a tabela esteja vazia
    c.execute("SELECT COUNT(*) FROM usuarios")
    if c.fetchone()[0] == 0:
        senha_hash, salt = _gerar_hash("123456")
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute('''
            INSERT INTO usuarios (usuario, email, nome, senha_hash, salt, plano, criado_em, aceite_termos_em)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', ("demo", "demo@economyconty.com", "Usuário Demonstração", senha_hash, salt, "Premium", agora, agora))
        
    conn.commit()
    conn.close()

def cadastrar_usuario(usuario, nome, email, senha, aceitou_termos=True):
    init_auth_db()
    usuario = usuario.strip().lower()
    email = email.strip().lower() if email else None
    nome = nome.strip()
    
    if not aceitou_termos:
        return False, "É obrigatório ler e aceitar o Termo de Uso e Privacidade de Dados (LGPD) para criar sua conta.", None
    if len(usuario) < 3:
        return False, "O nome de usuário deve ter pelo menos 3 caracteres.", None
    if len(senha) < 6:
        return False, "A senha deve ter pelo menos 6 caracteres.", None
        
    senha_hash, salt = _gerar_hash(senha)
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        c.execute('''
            INSERT INTO usuarios (usuario, email, nome, senha_hash, salt, plano, criado_em, aceite_termos_em)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (usuario, email, nome, senha_hash, salt, "Gratuito", agora, agora))
        user_id = c.lastrowid
        conn.commit()
        return True, "Cadastro realizado com sucesso! Faça login para continuar.", user_id
    except sqlite3.IntegrityError as e:
        erro_str = str(e).lower()
        if "email" in erro_str:
            return False, "Este e-mail já está cadastrado.", None
        return False, "Este nome de usuário já está em uso.", None
    finally:
        conn.close()

def verificar_credenciais(identificador, senha):
    init_auth_db()
    identificador = identificador.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT id, usuario, nome, senha_hash, salt, plano 
        FROM usuarios 
        WHERE usuario = ? OR email = ?
    ''', (identificador, identificador))
    row = c.fetchone()
    conn.close()
    
    if not row:
        return False, None, None, None
        
    user_id, usuario, nome, senha_hash_salva, salt, plano = row
    senha_hash_calc, _ = _gerar_hash(senha, salt)
    
    if senha_hash_calc == senha_hash_salva:
        return True, user_id, nome, plano
    return False, None, None, None

def alterar_senha(user_id, senha_atual, nova_senha):
    init_auth_db()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT senha_hash, salt FROM usuarios WHERE id = ?", (user_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return False, "Usuário não encontrado."
        
    senha_hash_salva, salt = row
    senha_hash_calc, _ = _gerar_hash(senha_atual, salt)
    
    if senha_hash_calc != senha_hash_salva:
        conn.close()
        return False, "Senha atual incorreta."
        
    if len(nova_senha) < 6:
        conn.close()
        return False, "A nova senha deve ter no mínimo 6 caracteres."
        
    novo_hash, novo_salt = _gerar_hash(nova_senha)
    c.execute("UPDATE usuarios SET senha_hash = ?, salt = ? WHERE id = ?", (novo_hash, novo_salt, user_id))
    conn.commit()
    conn.close()
    return True, "Senha alterada com sucesso!"


def listar_usuarios_cadastrados():
    init_auth_db()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT id, usuario, COALESCE(email, ''), nome, plano, COALESCE(criado_em, ''), COALESCE(aceite_termos_em, '')
        FROM usuarios
        ORDER BY id DESC
    """)
    rows = c.fetchall()
    conn.close()
    resultado = []
    for r in rows:
        resultado.append({
            "id": r[0],
            "usuario": r[1],
            "email": r[2],
            "nome": r[3],
            "plano": r[4],
            "criado_em": r[5],
            "aceite_termos_em": r[6]
        })
    return resultado


def gerar_html_email_boas_vindas(
    nome_participante: str,
    usuario_login: str,
    email_destino: str = "",
    link_app: str = "https://economyconty.streamlit.app",
    senha_exibicao: str = "Definida no seu cadastro (Criptografada SHA-256)"
) -> str:
    """Gera o HTML personalizado de Boas-Vindas por usuário seguindo o Guia de Identidade Cromática V1.0."""
    nome_limpo = (nome_participante or "Participante").strip()
    user_limpo = (usuario_login or "demo").strip()
    email_info = f" ({email_destino.strip()})" if email_destino and email_destino.strip() else ""
    link_limpo = (link_app or "https://economyconty.streamlit.app").strip()

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boas-Vindas ao EconomyContY • {nome_limpo}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #ECEAE2; font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif; color: #193035; -webkit-font-smoothing: antialiased;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #ECEAE2; padding: 32px 12px;">
        <tr>
            <td align="center">
                <table role="presentation" width="640" cellspacing="0" cellpadding="0" border="0" style="max-width: 640px; width: 100%; background-color: #F9F8F4; border: 1px solid #DCD7C8; border-radius: 8px; overflow: hidden; box-shadow: 0 10px 30px rgba(25, 48, 53, 0.12);">
                    <!-- CABEÇALHO INSTITUCIONAL (Verde-Petróleo Profundo #193035 + Dourado Champagne #C2A35C) -->
                    <tr>
                        <td style="background-color: #193035; padding: 34px 40px 28px 40px; border-bottom: 4px solid #C2A35C;">
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: #C2A35C; margin-bottom: 8px;">
                                PROGRAMA EXCLUSIVO DE AVALIAÇÃO • VERSÃO BETA
                            </div>
                            <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 28px; font-weight: normal; letter-spacing: 1px; color: #F9F8F4; line-height: 1.2;">
                                EMANUELA FREIRES
                            </div>
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; font-weight: 700; letter-spacing: 1.4px; text-transform: uppercase; color: #C2A35C; margin-top: 6px;">
                                ECONOMYCONTY • FINANCE &amp; CONSULTING
                            </div>
                        </td>
                    </tr>
                    <!-- CORPO PRINCIPAL (Fundo Marfim #F9F8F4) -->
                    <tr>
                        <td style="padding: 38px 40px 24px 40px; background-color: #F9F8F4;">
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #7D5768; margin-bottom: 6px;">
                                CREDENCIAIS EXCLUSIVAS DE ACESSO
                            </div>
                            <h1 style="font-family: Georgia, 'Times New Roman', serif; font-size: 24px; font-weight: normal; color: #4A1728; margin: 0 0 18px 0; line-height: 1.35;">
                                Olá, <strong>{nome_limpo}</strong>. É uma honra ter você em nosso grupo de avaliação.
                            </h1>
                            <div style="width: 64px; height: 3px; background-color: #C2A35C; margin-bottom: 22px;"></div>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 15px; line-height: 1.65; color: #193035; margin: 0 0 16px 0;">
                                Você foi convidado(a) para experimentar, em primeira mão, a plataforma comercial <strong>EconomyContY</strong> — um sistema desenvolvido para unir <strong>credibilidade técnica, sofisticação, clareza e precisão</strong> na gestão financeira pessoal e patrimonial.
                            </p>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 15px; line-height: 1.65; color: #193035; margin: 0 0 24px 0;">
                                Ao longo deste período de testes, nossa assistente inteligente <strong>Manu</strong> guiará sua experiência na leitura de cupons com IA, diagnóstico da Regra 50/30/20, controle de faturas e planejamento de metas futuras conectadas ao seu patrimônio.
                            </p>
                            <!-- QUADRO TÉCNICO PERSONALIZADO DO USUÁRIO (Azul-Petróleo #0E3646 + Dourado Champagne #C2A35C) -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #0E3646; border-left: 5px solid #C2A35C; border-radius: 6px; margin-bottom: 28px;">
                                <tr>
                                    <td style="padding: 24px 26px;">
                                        <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 17px; color: #F9F8F4; margin-bottom: 12px;">
                                            🔑 Dados de Acesso de {nome_limpo}
                                        </div>
                                        <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14px; line-height: 1.75; color: #F9F8F4; margin: 0 0 14px 0;">
                                            • <strong>Participante:</strong> {nome_limpo}{email_info}<br>
                                            • <strong>Seu Usuário de Login:</strong> <span style="background-color: #193035; border: 1px solid #C2A35C; color: #F9F8F4; padding: 2px 9px; border-radius: 4px; font-family: Consolas, monospace; font-weight: bold;">{user_limpo}</span><br>
                                            • <strong>Senha:</strong> <span style="background-color: #193035; border: 1px solid #C2A35C; color: #F9F8F4; padding: 2px 9px; border-radius: 4px; font-family: Consolas, monospace;">{senha_exibicao}</span>
                                        </p>
                                        <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; line-height: 1.5; color: #DCD7C8; margin: 0 0 18px 0;">
                                            <em>Dica: Caso queira explorar também um ambiente já preenchido com dados de exemplo, você pode testar a Conta Demo (Usuário: <strong>demo</strong> | Senha: <strong>123456</strong>).</em>
                                        </p>
                                        <table role="presentation" cellspacing="0" cellpadding="0" border="0">
                                            <tr>
                                                <td align="center" style="border-radius: 5px; background-color: #C2A35C;">
                                                    <a href="{link_limpo}" target="_blank" style="display: inline-block; padding: 12px 28px; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; font-weight: 700; color: #193035; text-decoration: none; letter-spacing: 1px; text-transform: uppercase;">
                                                        ACESSAR MINHA CONTA NO ECONOMYCONTY &rarr;
                                                    </a>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                            <!-- ROTEIRO SUGERIDO -->
                            <h2 style="font-family: Georgia, 'Times New Roman', serif; font-size: 19px; font-weight: normal; color: #4A1728; margin: 0 0 14px 0; border-bottom: 1px solid #DCD7C8; padding-bottom: 8px;">
                                Roteiro Sugerido para a Sua Avaliação, {nome_limpo.split()[0]}
                            </h2>
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="margin-bottom: 24px;">
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">01. Lançamento Rápido em 1 Clique &amp; Categorias com Ícones:</strong><br>
                                        Experimente o botão lateral <em>"⚡ + Lançamento Rápido"</em> para registrar despesas ou receitas categorizadas visualmente (Alimentação, Moradia, Lazer, Saúde, etc.).
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">02. Scanner Inteligente de Cupons (Visão com IA):</strong><br>
                                        Na aba <em>"✍️ Lançamentos"</em>, fotografe ou envie a imagem de um cupom fiscal para que a assistente Manu identifique estabelecimento, data, valor e categoria.
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">03. Teto de Gastos &amp; Baixa de Fatura em 1 Clique:</strong><br>
                                        Defina limites mensais por categoria em <em>"📊 Extrato e Alertas"</em> e teste a quitação instantânea na aba <em>"💳 Faturas de Cartão"</em>.
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.55; color: #193035;">
                                        <strong style="color: #4A1728;">04. Meu Patrimônio &amp; Aba "🎯 Sonhos &amp; Caixinhas":</strong><br>
                                        Crie um objetivo futuro (ex.: <em>Comprar TV Nova, Trocar de Carro, Casa Própria</em>) conectado ao seu Patrimônio e faça um aporte simulado para ver o alerta imediato de <strong>quantos % faltam</strong> para realizar sua meta.
                                    </td>
                                </tr>
                            </table>
                            <!-- SEGURANÇA E LGPD -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #F2EFE9; border: 1px solid #D5C8CE; border-left: 4px solid #7D5768; border-radius: 6px; margin-bottom: 26px;">
                                <tr>
                                    <td style="padding: 16px 20px;">
                                        <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 15px; color: #4A1728; font-weight: bold; margin-bottom: 6px;">
                                            🛡️ Compromisso com a Segurança e Privacidade (LGPD)
                                        </div>
                                        <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13px; line-height: 1.55; color: #193035;">
                                            • <strong>Sem Vínculo Bancário Automático:</strong> O aplicativo jamais solicita senhas bancárias, CPF, número completo de cartão ou CVV.<br>
                                            • <strong>Criptografia &amp; Isolamento:</strong> Sua conta (<code>{user_limpo}</code>) possui dados 100% isolados e senha protegida por hash <code>SHA-256 + Salt</code>.<br>
                                            • <strong>Processamento Efêmero:</strong> Fotos de cupons e extratos são lidos em memória temporária (RAM) e não ficam armazenados como arquivos no servidor.
                                        </div>
                                    </td>
                                </tr>
                            </table>
                            <p style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 14.5px; line-height: 1.6; color: #193035; margin: 0 0 18px 0;">
                                Seu feedback é essencial para o aperfeiçoamento contínuo da plataforma. Caso queira compartilhar sugestões ou observações durante o uso, basta responder a este e-mail ou enviar mensagem pelo WhatsApp.
                            </p>
                            <div style="border-top: 2px solid #C2A35C; padding-top: 16px; margin-top: 20px;">
                                <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 16px; color: #193035; font-weight: bold;">
                                    EMANUELA FREIRES <span style="color: #7D5768; font-weight: normal;">| Assistência Técnica Contábil e Financeira</span>
                                </div>
                                <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 13.5px; color: #4A1728; font-weight: 700; margin-top: 3px;">
                                    EconomyContY • Finance &amp; Consulting
                                </div>
                            </div>
                        </td>
                    </tr>
                    <!-- RODAPÉ OFICIAL -->
                    <tr>
                        <td align="center" style="background-color: #193035; padding: 22px 30px; border-top: 1px solid #C2A35C;">
                            <div style="font-family: Georgia, 'Times New Roman', serif; font-size: 13px; letter-spacing: 1.2px; color: #F9F8F4; font-weight: bold; text-transform: uppercase;">
                                CONHECIMENTO TÉCNICO. CLAREZA NA COMUNICAÇÃO.
                            </div>
                            <div style="font-family: 'Aptos', 'Calibri', Arial, sans-serif; font-size: 12px; color: #C2A35C; margin-top: 5px; font-weight: 600;">
                                Emanuela Freires &nbsp;•&nbsp; EconomyContY
                            </div>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""


def gerar_texto_whatsapp_boas_vindas(
    nome_participante: str,
    usuario_login: str,
    link_app: str = "https://economyconty.streamlit.app",
    senha_exibicao: str = "Definida no seu cadastro"
) -> str:
    nome_limpo = (nome_participante or "Participante").strip()
    user_limpo = (usuario_login or "demo").strip()
    return (
        f"👑 *BOAS-VINDAS AO ECONOMYCONTY • FINANCE & CONSULTING*\n\n"
        f"Olá, *{nome_limpo}*! É uma honra ter você em nosso grupo exclusivo de avaliação (Beta Test).\n\n"
        f"🔑 *Seus Dados de Acesso:*\n"
        f"• *Link da Plataforma:* {link_app}\n"
        f"• *Seu Usuário:* `{user_limpo}`\n"
        f"• *Senha:* `{senha_exibicao}`\n"
        f"_(Você também pode explorar a Conta Demo usando usuário `demo` e senha `123456`)_\n\n"
        f"✨ *O que testar primeiro:*\n"
        f"1️⃣ *⚡ Lançamento Rápido em 1 Clique* na barra lateral com categorias por ícones;\n"
        f"2️⃣ *📸 Scanner de Cupom com IA* (fotografe um recibo para a assistente Manu ler);\n"
        f"3️⃣ *🎯 Sonhos & Caixinhas* (crie uma meta como TV Nova, Carro ou Casa vinculada ao Patrimônio e veja o alerta de quantos % faltam a cada aporte!).\n\n"
        f"🛡️ *Segurança LGPD:* Seus dados são 100% isolados, sua senha é criptografada (SHA-256) e nenhuma senha bancária é solicitada.\n\n"
        f"*Emanuela Freires* | Assistência Técnica Contábil e Financeira\n"
        f"_EconomyContY • Conhecimento Técnico. Clareza na Comunicação._"
    )


def enviar_email_boas_vindas_smtp(
    destinatario_email: str,
    nome_participante: str,
    usuario_login: str,
    link_app: str,
    smtp_email: str,
    smtp_senha_app: str,
    smtp_servidor: str = "smtp.gmail.com",
    smtp_porta: int = 587,
    senha_exibicao: str = "Definida no seu cadastro"
):
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    if not destinatario_email or "@" not in destinatario_email:
        return False, "Informe um e-mail de destinatário válido."
    if not smtp_email or not smtp_senha_app:
        return False, "Informe seu e-mail remetente e a Senha de App (SMTP) para envio direto."

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Bem-vindo(a) ao EconomyContY, {nome_participante.split()[0]}! | Credenciais & Roteiro de Avaliação"
        msg["From"] = f"Emanuela Freires • EconomyContY <{smtp_email.strip()}>"
        msg["To"] = destinatario_email.strip()

        texto_puro = gerar_texto_whatsapp_boas_vindas(nome_participante, usuario_login, link_app, senha_exibicao)
        html_corpo = gerar_html_email_boas_vindas(nome_participante, usuario_login, destinatario_email, link_app, senha_exibicao)

        msg.attach(MIMEText(texto_puro, "plain", "utf-8"))
        msg.attach(MIMEText(html_corpo, "html", "utf-8"))

        with smtplib.SMTP(smtp_servidor.strip(), int(smtp_porta), timeout=20) as server:
            server.starttls()
            server.login(smtp_email.strip(), smtp_senha_app.strip())
            server.sendmail(smtp_email.strip(), [destinatario_email.strip()], msg.as_string())

        return True, f"✅ E-mail personalizado enviado com sucesso para {destinatario_email}!"
    except Exception as e:
        return False, f"Erro ao enviar via SMTP: {str(e)}"
