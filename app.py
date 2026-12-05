import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os
import importlib
import database
import auth
import termo_piloto
try:
    importlib.reload(database)
    importlib.reload(auth)
    importlib.reload(termo_piloto)
except Exception:
    pass

from auth import (
    init_auth_db, verificar_credenciais, cadastrar_usuario, alterar_senha,
    TERMO_ACEITE_LGPD_TEXTO, listar_usuarios_cadastrados,
    gerar_html_email_boas_vindas, gerar_texto_whatsapp_boas_vindas,
    enviar_email_boas_vindas_smtp, obter_dados_usuario, usuario_precisa_assinar_termo,
    cadastrar_participante_piloto, registrar_assinatura_termo,
    obter_assinatura_usuario, listar_assinaturas_termo, atualizar_status_email_termo,
    solicitar_codigo_recuperacao, redefinir_senha_com_codigo,
    redefinir_senha_por_cpf_termo, admin_resetar_senha_usuario
)
from database import (
    init_db, adicionar_lancamento, excluir_lancamento, 
    carregar_lancamentos, obter_resumo_kpis, processar_e_importar_csv,
    SUBCATEGORIAS_DESPESAS, SUBCATEGORIAS_RECEITAS, TODAS_SUBCATEGORIAS,
    MAPA_SUBCATEGORIA_503020, inferir_subcategoria_icone,
    ICONES_SONHOS, listar_sonhos, criar_sonho, aportar_sonho, excluir_sonho,
    obter_config_comercial, salvar_config_comercial
)
from ai_scanner import extrair_dados_recibo_ia


# Inicializar Bancos
init_auth_db()
init_db()

st.set_page_config(
    page_title="EconomyContY • Inteligência Financeira",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilização Executiva Premium + Proteção Anti-Tradução do Navegador (Evita React NotFoundError removeChild)
import streamlit.components.v1 as _comp_nt_com
_comp_nt_com.html("""
<script>
try {
    const doc = window.parent.document;
    doc.documentElement.setAttribute("translate", "no");
    doc.documentElement.classList.add("notranslate");
    doc.documentElement.setAttribute("lang", "pt-BR");
    if (doc.body) {
        doc.body.setAttribute("translate", "no");
        doc.body.classList.add("notranslate");
    }
    if (!doc.querySelector('meta[name="google"]')) {
        const m = doc.createElement("meta");
        m.name = "google";
        m.content = "notranslate";
        doc.head.appendChild(m);
    }
} catch (e) {}
</script>
""", height=0)
st.html("""
<meta name="google" content="notranslate">
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

/* --- VARIÁVEIS OFICIAIS DO GUIA DE IDENTIDADE CROMÁTICA V1.0 --- */
:root {
    --verde-petroleo: #193035;       /* Fundo estrutural e institucional */
    --azul-petroleo: #0E3646;        /* Quadros técnicos e informativos */
    --azul-marinho: #16253D;         /* Rodapés e fundos especiais */
    --vinho-profundo: #4A1728;       /* Títulos expressivos e alertas estratégicos */
    --ameixa-elegante: #7D5768;      /* Apoio, subtítulos e ícones */
    --dourado-champagne: #C2A35C;    /* Ênfase: filetes, selos, números (5%) */
    --dourado-intenso: #B88A2D;      /* Destaques, hover e grafismos */
    --marfim: #F9F8F4;               /* Textos claros, respiro e composição */
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

h1, h2, h3, .brand-title {
    font-family: 'Georgia', 'Playfair Display', serif !important;
    letter-spacing: 0.02em;
    text-transform: none !important;
}

h4, h5, h6, .stMarkdown h4, .stMarkdown h5 {
    color: #FFDE7A !important;
    font-weight: 700 !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8);
}

/* Fundo Executivo - Verde-Petróleo Profundo & Azul-Marinho */
.stApp {
    background: radial-gradient(circle at 85% 15%, #0E3646 0%, #193035 50%, #0F1D21 100%) !important;
    color: #F9F8F4 !important;
}

/* Sidebar Padronizada Estilo App Mobile (Verde-Petróleo Esmeralda & Menu Limpo) */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E3F37 0%, #16302B 55%, #102420 100%) !important;
    border-right: 1px solid rgba(194, 163, 92, 0.25) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 1rem !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.32rem !important;
}

/* Itens de Menu da Sidebar Estilo Drawer Mobile (1 Clique, alinhados à esquerda) */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #F3F4F6 !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    box-shadow: none !important;
    letter-spacing: 0.01em !important;
    transition: all 0.18s ease !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #F3F4F6 !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.09) !important;
    border-left: 3px solid rgba(255, 222, 122, 0.65) !important;
    transform: translateX(2px) !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}

/* Item Ativo do Menu na Sidebar */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(212, 175, 55, 0.18) !important;
    color: #FFDE7A !important;
    border: 1px solid rgba(212, 175, 55, 0.35) !important;
    border-left: 4px solid #FFDE7A !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.22) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}

/* Botão Popover (+ Lançamento Rápido) em Destaque Ouro Redondo/Pílula */
section[data-testid="stSidebar"] [data-testid="stPopover"] > div > button {
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 55%, #B88928 100%) !important;
    color: #041418 !important;
    font-weight: 800 !important;
    border: none !important;
    border-radius: 24px !important;
    padding: 9px 18px !important;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.4) !important;
}
section[data-testid="stSidebar"] [data-testid="stPopover"] > div > button p {
    color: #041418 !important;
    font-weight: 800 !important;
}

/* Card de KPI */
.kpi-card {
    background: linear-gradient(135deg, rgba(25, 48, 53, 0.85) 0%, rgba(14, 54, 70, 0.9) 100%);
    border: 1px solid rgba(194, 163, 92, 0.3);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(12px);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    border-color: #C2A35C;
    box-shadow: 0 12px 32px rgba(194, 163, 92, 0.15);
}
.kpi-label {
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #FFDE7A !important; /* Dourado Luminoso para legibilidade máxima */
    margin-bottom: 6px;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8);
}
.kpi-val {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 1.65rem;
    font-weight: 800;
    color: #FFFFFF !important; /* Branco Puro para clareza máxima */
}

/* Cores de Destaque Oficiais */
.gold-text { color: #FFDE7A !important; }
.gold-intense { color: #E6CA65 !important; }
.green-text { color: #10B981 !important; }
.red-text { color: #EF4444 !important; }
.wine-text { color: #FFDE7A !important; }
.plum-text { color: #E2EEF0 !important; }

/* Botões Customizados - Dourado Champagne & Ouro Vibrante */
.stButton > button {
    background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 50%, #B88928 100%) !important;
    color: #041418 !important; /* Texto Escuro Executivo para Contraste Máximo */
    font-weight: 800 !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    transition: all 0.3s ease !important;
    letter-spacing: 0.03em !important;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.35) !important;
}
.stButton > button:hover {
    box-shadow: 0 0 20px rgba(255, 222, 122, 0.6) !important;
    transform: scale(1.02) !important;
}

/* Botões Secundários (Atalhos de Navegação Rápida no Topo) */
.stButton > button[kind="secondary"] {
    background: rgba(14, 54, 70, 0.65) !important;
    color: #E2EEF0 !important;
    border: 1px solid rgba(194, 163, 92, 0.32) !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
.stButton > button[kind="secondary"] p {
    color: #E2EEF0 !important;
    font-weight: 600 !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(194, 163, 92, 0.2) !important;
    border-color: #FFDE7A !important;
    color: #FFDE7A !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25) !important;
}
.stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}

/* Sobrescrita Específica para os Itens de Menu da Sidebar (Estilo Drawer Mobile da Referência) */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #F3F4F6 !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #F3F4F6 !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.09) !important;
    border-left: 3px solid rgba(255, 222, 122, 0.65) !important;
    transform: translateX(2px) !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p {
    color: #FFDE7A !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(212, 175, 55, 0.18) !important;
    color: #FFDE7A !important;
    border: 1px solid rgba(212, 175, 55, 0.35) !important;
    border-left: 4px solid #FFDE7A !important;
    border-radius: 8px !important;
    padding: 9px 14px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.22) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] div[data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}

/* Abas de Navegação Globais */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1.5px solid rgba(212, 175, 55, 0.35) !important;
    background: rgba(4, 20, 24, 0.6) !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 4px 6px !important;
}
.stTabs [data-baseweb="tab"] {
    padding: 10px 18px;
    border-radius: 8px 8px 0 0;
    transition: all 0.2s ease !important;
}
.stTabs [data-baseweb="tab"] p, 
.stTabs [data-baseweb="tab"] span {
    color: #B5D5DC !important; /* Prata Ciano Nítido */
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}
.stTabs [data-baseweb="tab"]:hover p {
    color: #FFDE7A !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(212, 175, 55, 0.2) !important;
    border-bottom: 2.5px solid #FFDE7A !important;
}
.stTabs [aria-selected="true"] p, 
.stTabs [aria-selected="true"] span {
    color: #FFDE7A !important;
    font-weight: 800 !important;
}

/* Navegação da Barra Lateral (Sidebar) com Alto Contraste */
section[data-testid="stSidebar"] [data-testid="stRadio"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: #E2EEF0 !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    opacity: 1 !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover p {
    color: #FFDE7A !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[aria-checked="true"] + div p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] p {
    color: #FFDE7A !important;
    font-weight: 800 !important;
}

/* Rótulos de Formulários e Widgets Globais (Alto Contraste Ouro) */
.stSelectbox label, .stSelectbox label p,
.stMultiSelect label, .stMultiSelect label p,
.stDateInput label, .stDateInput label p,
.stNumberInput label, .stNumberInput label p,
.stTextInput label, .stTextInput label p,
.stTextArea label, .stTextArea label p,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span {
    color: #FFDE7A !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8) !important;
    opacity: 1 !important;
}

/* Rádio Buttons Internos das Páginas */
[data-testid="stRadio"] label p, 
[data-testid="stRadio"] label span {
    color: #F0F6F8 !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}

/* Subtítulos e Textos Gerais Nítidos */
.stMarkdown p, .stMarkdown span {
    color: #E2EEF0;
}

/* Badges e Selos */
.brand-badge {
    background: rgba(212, 175, 55, 0.18);
    border: 1px solid rgba(212, 175, 55, 0.45);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.76rem;
    color: #FFDE7A;
    font-weight: 700;
    display: inline-block;
}
</style>
""")

# Gestão de Sessão do Usuário
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = False
    st.session_state.user_id = None
    st.session_state.nome_usuario = ""
    st.session_state.plano_usuario = "Gratuito"

# ==============================================================================
# TELA DE LOGIN & CADASTRO (MULTI-TENANT / COMERCIAL)
# ==============================================================================
if not st.session_state.usuario_logado:
    st.html("""
    <style>
    /* Fundo da Página em Esmeralda Profundo Executivo */
    .stApp {
        background: radial-gradient(circle at 75% 25%, #0B2B33 0%, #06191E 55%, #030F12 100%) !important;
    }
    .block-container {
        padding-top: max(1.5rem, calc((100vh - 660px) / 2)) !important;
        padding-bottom: 1.5rem !important;
        max-width: 1140px !important;
        margin: 0 auto !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.2rem !important;
    }

    /* Rótulos dos Campos com Máxima Visibilidade (Ouro Imperial) */
    .stTextInput label, 
    .stTextInput label *, 
    [data-testid="stWidgetLabel"], 
    [data-testid="stWidgetLabel"] * {
        color: #FFDE7A !important;
        font-weight: 800 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.5px !important;
        text-shadow: 0 1px 4px rgba(0,0,0,0.9) !important;
        opacity: 1 !important;
    }

    /* Abas de Navegação (Opções: Entrar na Conta / Criar Nova Conta) */
    [data-baseweb="tab-list"] {
        background: rgba(3, 16, 20, 0.9) !important;
        border: 1.5px solid rgba(212, 175, 55, 0.45) !important;
        border-radius: 12px !important;
        padding: 6px !important;
        margin-bottom: 20px !important;
        gap: 8px !important;
    }
    [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(212, 175, 55, 0.25) !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
        transition: all 0.25s ease !important;
    }
    [data-baseweb="tab"] * {
        color: #E2EEF0 !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        opacity: 1 !important;
    }
    [data-baseweb="tab"]:hover {
        background: rgba(212, 175, 55, 0.2) !important;
    }
    [data-baseweb="tab"]:hover * {
        color: #FFF2C2 !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, rgba(212, 175, 55, 0.35) 0%, rgba(11, 48, 56, 0.9) 100%) !important;
        border: 1.5px solid #FFDE7A !important;
        border-bottom: 3px solid #FFDE7A !important;
        box-shadow: 0 4px 16px rgba(212, 175, 55, 0.35) !important;
    }
    [data-baseweb="tab"][aria-selected="true"] * {
        color: #FFFFFF !important;
        font-weight: 800 !important;
        text-shadow: 0 1px 4px rgba(0,0,0,0.8) !important;
    }

    /* Campos de Entrada (Harmonia Esmeralda e Borda Dourada Nítida) */
    [data-baseweb="input"], .stTextInput > div > div {
        background: rgba(5, 24, 30, 0.9) !important;
        border: 1.5px solid rgba(212, 175, 55, 0.45) !important;
        border-radius: 10px !important;
        transition: all 0.25s ease !important;
    }
    [data-baseweb="input"]:focus-within, .stTextInput > div > div:focus-within {
        border-color: #FFDE7A !important;
        box-shadow: 0 0 16px rgba(255, 222, 122, 0.5) !important;
        background: rgba(7, 34, 42, 0.98) !important;
    }
    .stTextInput input {
        background: transparent !important;
        border: none !important;
        color: #FFFFFF !important;
        font-size: 0.98rem !important;
        padding: 12px 14px !important;
        font-weight: 500 !important;
    }
    .stTextInput input::placeholder {
        color: rgba(200, 225, 230, 0.65) !important;
        opacity: 1 !important;
    }

    /* Botão Principal Ouro Nobre Vibrante */
    .stButton > button {
        background: linear-gradient(135deg, #FFDE7A 0%, #D4AF37 50%, #B88928 100%) !important;
        color: #041418 !important;
        font-weight: 800 !important;
        font-size: 0.98rem !important;
        letter-spacing: 1.2px !important;
        text-transform: uppercase !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        box-shadow: 0 6px 20px rgba(212, 175, 55, 0.45) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #FFF0B8 0%, #FFDE7A 50%, #C9972E 100%) !important;
        box-shadow: 0 8px 28px rgba(212, 175, 55, 0.65) !important;
        transform: translateY(-2px) !important;
    }
    </style>
    """)
    
    col_art, col_auth = st.columns([1, 1.15], gap="large")
    
    with col_art:
        import base64
        poster_b64 = ""
        poster_file = "manu_avatar.jpg" if os.path.exists("manu_avatar.jpg") else "logo_economyconty.jpg"
        if os.path.exists(poster_file):
            with open(poster_file, "rb") as f_img:
                poster_b64 = base64.b64encode(f_img.read()).decode("utf-8")
                
        if poster_b64:
            st.html(f"""
            <div class="notranslate" translate="no" style="display: flex; justify-content: center; align-items: center; height: 100%;">
                <img src="data:image/jpeg;base64,{poster_b64}" 
                     alt="Manu EconomyContY" 
                     style="max-height: 575px; width: auto; max-width: 100%; border-radius: 18px; border: 1.5px solid rgba(194, 163, 92, 0.45); box-shadow: 0 20px 48px rgba(0,0,0,0.6); object-fit: contain;" />
            </div>
            """)
        elif os.path.exists("logo_economyconty.jpg"):
            st.image("logo_economyconty.jpg", use_container_width=True)
            
    with col_auth:
        st.html("""
        <div class="notranslate" translate="no" style="margin-bottom: 16px;">
            <div style="display: inline-flex; align-items: center; gap: 6px; background: rgba(212, 175, 55, 0.18); border: 1px solid rgba(212, 175, 55, 0.45); border-radius: 20px; padding: 5px 14px; margin-bottom: 10px;">
                <span style="color: #ECC86A; font-size: 0.78rem; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase;">Portal Executivo • Ambiente Demo & Comercial</span>
            </div>
            <div style="color: #FFFFFF; font-family: 'Cinzel', serif; font-size: 1.65rem; font-weight: 700; letter-spacing: 0.8px; line-height: 1.2; text-shadow: 0 2px 10px rgba(0,0,0,0.5);">
                Finanças & Consultoria
            </div>
            <div style="color: #B5D5DC; font-size: 0.88rem; margin-top: 5px; font-weight: 500;">
                Plataforma Comercial de Inteligência Contábil & Gestão Patrimonial
            </div>
        </div>
        """)
        
        tab_login, tab_cadastro, tab_planos_login = st.tabs(["🔐 Entrar na Conta", "✨ Criar Nova Conta", "👑 Planos & Preços"])
        
        with tab_login:
            identificador = st.text_input("Usuário ou E-mail", key="login_user", placeholder="ex: seu.usuario ou seu@email.com")
            senha = st.text_input("Senha", type="password", key="login_pass", placeholder="••••••••")
            
            if st.button("ACESSAR PLATAFORMA", use_container_width=True):
                if not identificador or not senha:
                    st.warning("Preencha todos os campos para entrar.")
                else:
                    sucesso, uid, nome, plano = verificar_credenciais(identificador, senha)
                    if sucesso:
                        st.session_state.usuario_logado = True
                        st.session_state.user_id = uid
                        st.session_state.nome_usuario = nome
                        st.session_state.plano_usuario = plano
                        st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
                        st.rerun()
                    else:
                        st.error("Credenciais inválidas. Verifique seu usuário e senha.")

            with st.expander("🔑 Esqueci minha senha (Redefinir acesso)", expanded=False):
                tab_rec_email, tab_rec_cpf = st.tabs(["📧 Código no E-mail", "🪪 Validar com CPF"])

                with tab_rec_email:
                    st.caption("Digite seu **usuário ou e-mail** para receber um código de **6 dígitos** (válido por 15 min) e criar uma nova senha.")
                    rec_ident = st.text_input("Usuário ou E-mail cadastrado:", value=identificador, placeholder="ex: karla.santana ou seu@email.com", key="rec_email_ident")
                    if st.button("📧 Enviar Código de 6 dígitos", use_container_width=True, key="btn_enviar_cod_rec"):
                        cfg_rec = obter_config_comercial()
                        st_sec_r = None
                        try:
                            st_sec_r = st.secrets
                        except Exception:
                            st_sec_r = None
                        smtp_rec = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_rec, st_secrets=st_sec_r)
                        ok_cod, msg_cod = solicitar_codigo_recuperacao(rec_ident, smtp_rec)
                        if ok_cod:
                            st.success(msg_cod)
                            st.session_state["rec_ident_ativo"] = rec_ident.strip()
                        else:
                            st.warning(msg_cod)

                    st.markdown("<div style='margin: 8px 0; border-top: 1px solid rgba(255,255,255,0.12);'></div>", unsafe_allow_html=True)
                    rec_cod_in = st.text_input("Código de 6 dígitos recebido no e-mail:", placeholder="Ex: 482913", key="rec_cod_6")
                    rec_n1, rec_n2 = st.columns(2)
                    with rec_n1:
                        rec_nova_s = st.text_input("Nova Senha (mín. 6 dígitos):", type="password", key="rec_nova_s1")
                    with rec_n2:
                        rec_conf_s = st.text_input("Confirmar Nova Senha:", type="password", key="rec_nova_s2")
                    if st.button("🔓 REDEFINIR MINHA SENHA AGORA", type="primary", use_container_width=True, key="btn_confirmar_cod_rec"):
                        ident_alvo = rec_ident.strip() or st.session_state.get("rec_ident_ativo", "")
                        if rec_nova_s != rec_conf_s:
                            st.error("⚠️ A confirmação da senha não confere.")
                        else:
                            ok_red, msg_red = redefinir_senha_com_codigo(ident_alvo, rec_cod_in, rec_nova_s)
                            if ok_red:
                                st.success(msg_red)
                            else:
                                st.error(msg_red)

                with tab_rec_cpf:
                    st.caption("Se você já assinou o Termo Piloto no app, informe seu **Usuário** e o **CPF cadastrado na assinatura** para criar uma nova senha na hora:")
                    cpf_rec_ident = st.text_input("Seu Usuário de Login:", value=identificador, placeholder="ex: karla.santana", key="rec_cpf_ident")
                    cpf_rec_num = st.text_input("Seu CPF (11 dígitos):", placeholder="000.000.000-00", key="rec_cpf_num")
                    rc1, rc2 = st.columns(2)
                    with rc1:
                        cpf_nova_s = st.text_input("Nova Senha (mín. 6 dígitos):", type="password", key="rec_cpf_s1")
                    with rc2:
                        cpf_conf_s = st.text_input("Confirmar Nova Senha:", type="password", key="rec_cpf_s2")
                    if st.button("🔓 VALIDAR CPF E REDEFINIR SENHA", type="primary", use_container_width=True, key="btn_confirmar_cpf_rec"):
                        if cpf_nova_s != cpf_conf_s:
                            st.error("⚠️ A confirmação da senha não confere.")
                        else:
                            ok_rcpf, msg_rcpf = redefinir_senha_por_cpf_termo(cpf_rec_ident, cpf_rec_num, cpf_nova_s)
                            if ok_rcpf:
                                st.success(msg_rcpf)
                            else:
                                st.error(msg_rcpf)
                        
            st.html("""
            <div class="notranslate" translate="no" style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 16px; margin-bottom: 12px;">
                <div style="background: rgba(7, 30, 36, 0.75); border: 1px solid rgba(212, 175, 55, 0.28); border-radius: 10px; padding: 9px 5px; text-align: center;">
                    <div style="font-size: 1.05rem;">🔒</div>
                    <div style="font-size: 0.72rem; color: #ECC86A; font-weight: 700; margin-top: 3px;">Criptografia</div>
                    <div style="font-size: 0.65rem; color: #A3C9D0;">Segurança Bancária</div>
                </div>
                <div style="background: rgba(7, 30, 36, 0.75); border: 1px solid rgba(212, 175, 55, 0.28); border-radius: 10px; padding: 9px 5px; text-align: center;">
                    <div style="font-size: 1.05rem;">📸</div>
                    <div style="font-size: 0.72rem; color: #ECC86A; font-weight: 700; margin-top: 3px;">Scanner IA</div>
                    <div style="font-size: 0.65rem; color: #A3C9D0;">Leitura de Cupons</div>
                </div>
                <div style="background: rgba(7, 30, 36, 0.75); border: 1px solid rgba(212, 175, 55, 0.28); border-radius: 10px; padding: 9px 5px; text-align: center;">
                    <div style="font-size: 1.05rem;">📊</div>
                    <div style="font-size: 0.72rem; color: #ECC86A; font-weight: 700; margin-top: 3px;">Banco Central</div>
                    <div style="font-size: 0.65rem; color: #A3C9D0;">Dados Oficiais SGS</div>
                </div>
            </div>

            <div class="notranslate" translate="no" style="text-align: center; margin-top: 14px; font-size: 0.74rem; color: #9CA3AF;">
                <span style="color: #C2A35C; font-weight: 700; letter-spacing: 0.5px;">EconomyContY</span> • Inteligência Contábil & Gestão Financeira<br>
                <span style="font-size: 0.70rem; color: #6B7280;">© Todos os direitos reservados • Emanuela Freires</span>
            </div>
            """)
            with st.expander("📜 Consultar Termo de Uso, Segurança de Dados (LGPD) e Regras de Teste", expanded=False):
                st.markdown(TERMO_ACEITE_LGPD_TEXTO)
            
        with tab_cadastro:
            novo_nome = st.text_input("Seu Nome Completo", key="cad_nome", placeholder="Ex: Emanuela Freires")
            novo_user = st.text_input("Escolha um Nome de Usuário", key="cad_user", placeholder="Ex: emanuela")
            novo_email = st.text_input("Seu E-mail", key="cad_email", placeholder="Ex: emanuela@contabilidade.com")
            nova_senha = st.text_input("Crie uma Senha (mín. 6 dígitos)", type="password", key="cad_pass", placeholder="••••••••")
            
            with st.expander("📜 Ler Termo de Aceite, Segurança de Dados (LGPD) e Regras de Teste (Obrigatório)", expanded=False):
                st.markdown(TERMO_ACEITE_LGPD_TEXTO)
                
            aceite_lgpd = st.checkbox(
                "✅ Li e concordo com os Termos de Uso, Diretrizes de Segurança de Dados (LGPD) e Regras do Programa de Testes do EconomyContY.",
                value=False,
                key="cad_aceite_lgpd"
            )
            
            if st.button("CRIAR MINHA CONTA", use_container_width=True):
                if not novo_nome or not novo_user or not nova_senha:
                    st.warning("Preencha nome, usuário e senha para cadastrar.")
                elif not aceite_lgpd:
                    st.warning("⚠️ Para criar sua conta e participar dos testes, é obrigatório ler e marcar o aceite do Termo de Segurança de Dados (LGPD) e Regras de Teste.")
                else:
                    ok, msg, uid = cadastrar_usuario(novo_user, novo_nome, novo_email, nova_senha, aceitou_termos=aceite_lgpd)
                    if ok:
                        st.success(msg)
                        html_bv_novo = gerar_html_email_boas_vindas(
                            nome_participante=novo_nome,
                            usuario_login=novo_user.strip().lower(),
                            email_destino=novo_email
                        )
                        st.download_button(
                            label=f"📩 Baixar Meu Cartão/E-mail de Boas-Vindas ({novo_nome.split()[0]})",
                            data=html_bv_novo.encode("utf-8"),
                            file_name=f"boas_vindas_{novo_user.strip().lower()}.html",
                            mime="text/html",
                            use_container_width=True,
                            key="dl_bv_cadastro"
                        )
                    else:
                        st.error(msg)

        with tab_planos_login:
            from database import obter_config_comercial as _obter_cfg_login
            _cfg_l = _obter_cfg_login()
            _wpp_num_l = "".join(c for c in _cfg_l.get("whatsapp_comercial", "") if c.isdigit()) or "5562999999999"
            _url_mensal_l = _cfg_l.get("link_checkout_mensal") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20assinar%20o%20Plano%20Mensal%20do%20EconomyContY"
            _url_anual_l = _cfg_l.get("link_checkout_anual") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20garantir%20a%20Oferta%20de%20Lan%C3%A7amento%20Anual%20({(_cfg_l['preco_anual_por'])})%20do%20EconomyContY"
            _url_vip_l = _cfg_l.get("link_checkout_vip") or f"https://wa.me/{_wpp_num_l}?text=Ol%C3%A1%20Emanuela!%20Quero%20o%20Plano%20VIP%20(App%20%2B%20Consultoria%20Financeira%20e%20IRPF)"

            st.markdown(f"""
            <div class="notranslate" translate="no" style="display:flex; flex-direction:column; gap:10px; margin-top:4px;">
                <div style="background: rgba(14, 54, 70, 0.70); border: 1px solid rgba(255,255,255,0.16); border-left: 4px solid #38BDF8; border-radius: 12px; padding: 11px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFFFFF; font-size:0.95rem;">📅 1. Plano App Mensal</span>
                        <span style="font-weight:800; color:#38BDF8; font-size:1.05rem;">{_cfg_l['preco_mensal']}/mês</span>
                    </div>
                    <div style="font-size:0.78rem; color:#CBD5E1; margin-top:3px;">
                        Acesso completo às 3 Caixinhas 50/30/20, Scanner IA, Faturas, Lembretes e Patrimônio (sem fidelidade).
                    </div>
                </div>
                <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.90) 100%); border: 2px solid #10B981; border-radius: 12px; padding: 12px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFFFFF; font-size:0.98rem;">🔥 2. Plano App Anual (Oferta Lançamento)</span>
                        <span style="background:#10B981; color:#041418; font-weight:800; font-size:0.68rem; padding:2px 8px; border-radius:999px;">MAIS ESCOLHIDO</span>
                    </div>
                    <div style="margin-top:4px;">
                        <span style="text-decoration:line-through; color:#94A3B8; font-size:0.80rem;">De {_cfg_l['preco_anual_de']}</span>
                        <span style="font-weight:900; color:#FFDE7A; font-size:1.20rem; margin-left:6px;">Por {_cfg_l['preco_anual_por']}/ano</span>
                        <span style="color:#E2EEF0; font-size:0.76rem;"> ({_cfg_l['parcela_anual']})</span>
                    </div>
                    <div style="font-size:0.78rem; color:#E2EEF0; margin-top:3px;">
                        App completo o ano inteiro + <b>Simulador de IRPF (Saúde/Educação/INSS)</b> + Consultora IA Manu.
                    </div>
                </div>
                <div style="background: linear-gradient(135deg, rgba(212, 175, 55, 0.22) 0%, rgba(14, 54, 70, 0.92) 100%); border: 2px solid #D4AF37; border-radius: 12px; padding: 12px 14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:800; color:#FFDE7A; font-size:0.98rem;">👑 3. VIP: App Anual + Consultoria & IRPF</span>
                        <span style="background:#D4AF37; color:#041418; font-weight:800; font-size:0.68rem; padding:2px 8px; border-radius:999px;">COM MENTORIA</span>
                    </div>
                    <div style="margin-top:4px;">
                        <span style="text-decoration:line-through; color:#94A3B8; font-size:0.80rem;">De {_cfg_l['preco_vip_de']}</span>
                        <span style="font-weight:900; color:#FFFFFF; font-size:1.20rem; margin-left:6px;">Por {_cfg_l['preco_vip_por']}/ano</span>
                        <span style="color:#FFDE7A; font-size:0.76rem;"> ({_cfg_l['parcela_vip']})</span>
                    </div>
                    <div style="font-size:0.78rem; color:#E2EEF0; margin-top:3px;">
                        1 Ano de App + <b>Setup Assistido de Extratos/Faturas</b> + <b>Sessão de Diagnóstico Financeiro 50/30/20 & Planejamento IRPF com Emanuela Freires</b>.
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            cp_l1, cp_l2 = st.columns(2)
            with cp_l1:
                st.link_button(f"🔥 Assinar Anual ({_cfg_l['preco_anual_por']})", _url_anual_l, use_container_width=True, type="primary")
            with cp_l2:
                st.link_button(f"👑 Quero VIP + Consultoria", _url_vip_l, use_container_width=True)
            st.link_button(f"📅 Assinar Plano Mensal ({_cfg_l['preco_mensal']}/mês)", _url_mensal_l, use_container_width=True)
                        
    st.stop()

# ==============================================================================
# ÁREA LOGADA DO USUÁRIO
# ==============================================================================
user_id = st.session_state.user_id
nome_usuario = st.session_state.nome_usuario
_dados_usr_atual = obter_dados_usuario(user_id) or {"usuario": "", "email": "", "nome": nome_usuario}

# ------------------------------------------------------------------------------
# GATE DE ASSINATURA ELETRÔNICA DO TERMO DO TESTE PILOTO (SEM PRECISAR DE GOV.BR)
# ------------------------------------------------------------------------------
if st.session_state.get("termo_recem_assinado_info"):
    _info_rec = st.session_state["termo_recem_assinado_info"]
    st.markdown(f"""
    <div style="max-width: 820px; margin: 18px auto 14px auto; background: linear-gradient(135deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.96) 100%); border: 2px solid #10B981; border-radius: 18px; padding: 26px 28px; box-shadow: 0 16px 38px rgba(0,0,0,0.45);">
        <div style="font-size: 0.78rem; color: #34D399; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase;">
            ✅ ASSINATURA ELETRÔNICA CONFIRMADA • ECONOMYCONTY
        </div>
        <h2 style="margin: 6px 0 8px 0; color: #FFFFFF; font-size: 1.7rem;">
            Obrigada, {_info_rec['nome_assinante']}! Seu acesso ao Teste Piloto está liberado!
        </h2>
        <p style="color: #E2EEF0; font-size: 0.92rem; line-height: 1.55; margin-bottom: 12px;">
            Seu <b>Termo de Participação e Uso — Teste Piloto EconomyContY</b> foi assinado eletronicamente e registrado com validade jurídica (<b>Protocolo:</b> <code>{_info_rec['protocolo']}</code> • <b>Data/Hora:</b> {_info_rec['assinado_em']}).
        </p>
        <div style="background: rgba(0,0,0,0.28); border-radius: 10px; padding: 10px 14px; font-size: 0.82rem; color: #FFDE7A;">
            📧 <b>Envio do Documento:</b> {_info_rec['email_msg']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_ok1, c_ok2, c_ok3 = st.columns([0.6, 1.4, 1.4])
    with c_ok2:
        st.download_button(
            label="📥 Baixar Minha Cópia do Termo Assinado (PDF)",
            data=_info_rec["pdf_bytes"],
            file_name=_info_rec["nome_arquivo"],
            mime="application/pdf",
            use_container_width=True,
            key="btn_dl_termo_recem_assinado"
        )
    with c_ok3:
        if st.button("🚀 ENTRAR NO ECONOMYCONTY AGORA", type="primary", use_container_width=True, key="btn_entrar_pos_termo"):
            st.session_state.pop("termo_recem_assinado_info", None)
            st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
            st.rerun()
    st.stop()

if usuario_precisa_assinar_termo(user_id):
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #112D30 0%, #0A2229 100%); border: 1.5px solid #C2A35C; border-radius: 16px; padding: 22px 26px; margin-bottom: 16px; box-shadow: 0 12px 30px rgba(0,0,0,0.4);">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <div style="font-size: 0.76rem; color: #C2A35C; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase;">
                    ECONOMY CONTY • ASSINATURA ELETRÔNICA NO APLICATIVO (SEM GOV.BR)
                </div>
                <h1 style="margin: 4px 0 0 0; font-size: 1.65rem; font-weight: 800; color: #FFFFFF;">
                    📜 {termo_piloto.TITULO_TERMO_PILOTO}
                </h1>
            </div>
            <span style="background: rgba(16,185,129,0.20); border: 1px solid #10B981; color: #34D399; padding: 5px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;">
                👤 Participante: {nome_usuario}
            </span>
        </div>
        <div style="margin-top: 10px; font-size: 0.88rem; color: #D7E6E9;">
            Olá, <b>{nome_usuario.split()[0]}</b>! Para facilitar sua participação, <b>você não precisa assinar pelo GOV.BR</b>. Basta ler o termo abaixo, marcar o aceite e confirmar sua assinatura eletrônica aqui mesmo — o PDF assinado é gerado automaticamente e enviado para a equipe da <b>Emanuela Freires</b>.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Renderiza todas as 9 cláusulas em cartão Marfim legível (usando st.html para nunca virar bloco de código Markdown)
    partes_clausulas = []
    for tit_cl, txt_cl in termo_piloto.SECOES_TERMO_PILOTO:
        partes_clausulas.append(
            f'<div style="margin-bottom: 12px;">'
            f'<div style="font-weight: 800; color: #112D30; font-size: 0.92rem; margin-bottom: 3px;">{tit_cl}</div>'
            f'<div style="color: #1F2F33; font-size: 0.87rem; line-height: 1.52; text-align: justify;">{txt_cl}</div>'
            f'</div>'
        )
    html_clausulas = "".join(partes_clausulas)

    st.html(
        f'<div style="background: #F7F4ED; border: 2px solid #C2A35C; border-radius: 14px; padding: 24px 28px; margin-bottom: 18px; max-height: 440px; overflow-y: auto; box-shadow: 0 8px 24px rgba(0,0,0,0.25); font-family: Plus Jakarta Sans, Segoe UI, Arial, sans-serif;">'
        f'<div style="font-size: 1.08rem; font-weight: 900; color: #112D30; border-bottom: 2px solid #C2A35C; padding-bottom: 8px; margin-bottom: 14px;">'
        f'{termo_piloto.TITULO_TERMO_PILOTO}'
        f'</div>'
        f'{html_clausulas}'
        f'<div style="margin-top: 14px; padding-top: 10px; border-top: 1px solid #D5CEBE; font-size: 0.78rem; color: #52676C;">'
        f'Emanuela Freires • EconomyContY • Termo resumido (1 página) • Validade jurídica: MP nº 2.200-2/2001 e Lei nº 14.063/2020.'
        f'</div>'
        f'</div>'
    )

    st.markdown("### ✍️ Assinatura Eletrônica do Participante")
    with st.form("form_assinatura_termo_piloto"):
        chk_gravacao = st.checkbox(
            f"🎥 [Seção 3.1 — Opcional] {termo_piloto.TEXTO_AUTORIZACAO_GRAVACAO}",
            value=True,
            help="Você pode marcar ou desmarcar esta opção sem qualquer prejuízo à sua participação ou à consultoria."
        )
        chk_aceite_piloto = st.checkbox(
            f"✅ [Obrigatório] {termo_piloto.TEXTO_ACEITE_OBRIGATORIO}",
            value=False
        )

        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        col_as1, col_as2, col_as3 = st.columns([1.4, 1.0, 1.2])
        with col_as1:
            nome_ass_in = st.text_input("Nome Completo do Participante *", value=nome_usuario)
        with col_as2:
            cpf_ass_in = st.text_input("CPF (para constar no documento) *", placeholder="Ex: 000.000.000-00")
        with col_as3:
            email_ass_in = st.text_input(
                "Seu E-mail (receber cópia do PDF)",
                value=_dados_usr_atual.get("email", ""),
                placeholder="seuemail@exemplo.com"
            )

        assinatura_digitada = st.text_input(
            "✍️ Assinatura Eletrônica (digite seu nome completo abaixo para assinar) *",
            placeholder=f"Digite: {nome_usuario}"
        )

        col_btn_ass1, col_btn_ass2 = st.columns([2.2, 0.8])
        with col_btn_ass1:
            submit_assinar = st.form_submit_button("✍️ ASSINAR TERMO ELETRONICAMENTE E LIBERAR MEU ACESSO", type="primary", use_container_width=True)
        with col_btn_ass2:
            submit_sair = st.form_submit_button("🚪 Sair da Conta", use_container_width=True)

        if submit_sair:
            st.session_state.usuario_logado = False
            st.session_state.user_id = None
            st.session_state.nome_usuario = ""
            st.rerun()

        if submit_assinar:
            cpf_limpo = "".join(c for c in cpf_ass_in if c.isdigit())
            if not chk_aceite_piloto:
                st.error("⚠️ Para prosseguir, marque a caixa obrigatória de ACEITE do Termo de Participação e Uso.")
            elif len(nome_ass_in.strip()) < 5:
                st.error("⚠️ Informe seu nome completo.")
            elif len(cpf_limpo) != 11:
                st.error("⚠️ Informe um CPF válido com 11 dígitos (somente números ou no formato 000.000.000-00).")
            elif len(assinatura_digitada.strip()) < 4:
                st.error("⚠️ Digite seu nome no campo 'Assinatura Eletrônica' para confirmar a assinatura.")
            else:
                cpf_formatado = f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
                agora_dt = datetime.now()
                agora_iso = agora_dt.strftime("%Y-%m-%d %H:%M:%S")
                agora_br = agora_dt.strftime("%d/%m/%Y %H:%M:%S")
                prot_termo, hash_termo = termo_piloto.gerar_protocolo_e_hash(
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    assinado_em_iso=agora_iso,
                )
                pdf_bytes = termo_piloto.gerar_pdf_termo_assinado(
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em_dt=agora_dt,
                    base_dir=os.path.dirname(os.path.abspath(__file__)),
                )

                # Envia automaticamente o PDF assinado para o e-mail da Emanuela (e cópia ao participante)
                cfg_smtp_bd = obter_config_comercial()
                st_sec_obj = None
                try:
                    st_sec_obj = st.secrets
                except Exception:
                    st_sec_obj = None
                smtp_cfg = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_smtp_bd, st_secrets=st_sec_obj)
                enviado_ok, msg_email_env = termo_piloto.enviar_termo_assinado_email(
                    pdf_bytes=pdf_bytes,
                    nome_assinante=nome_ass_in.strip(),
                    usuario=_dados_usr_atual.get("usuario", ""),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em_str=agora_br,
                    smtp_cfg=smtp_cfg,
                )

                registrar_assinatura_termo(
                    user_id=user_id,
                    usuario=_dados_usr_atual.get("usuario", ""),
                    nome_assinante=nome_ass_in.strip(),
                    cpf=cpf_formatado,
                    email_participante=email_ass_in.strip(),
                    autoriza_gravacao=chk_gravacao,
                    protocolo=prot_termo,
                    hash_sha256=hash_termo,
                    assinado_em=agora_iso,
                    pdf_bytes=pdf_bytes,
                    email_enviado=enviado_ok,
                    email_status=msg_email_env,
                )

                nome_arq_limpo = "".join(c if c.isalnum() else "_" for c in nome_ass_in.strip()).strip("_")[:40] or "participante"
                st.session_state["termo_recem_assinado_info"] = {
                    "nome_assinante": nome_ass_in.strip(),
                    "protocolo": prot_termo,
                    "assinado_em": agora_br,
                    "pdf_bytes": pdf_bytes,
                    "nome_arquivo": f"Termo_Piloto_EconomyContY_{nome_arq_limpo}_{prot_termo}.pdf",
                    "email_msg": msg_email_env if enviado_ok else "Documento assinado e arquivado com sucesso na plataforma da Emanuela Freires (você já pode baixar sua cópia em PDF abaixo).",
                }
                st.rerun()

    st.stop()

# Barra Lateral Estilo App Mobile (Referência de Mercado: Perfil + Saldo no Topo + Menu 1 Clique)
if "nav_menu_comercial" not in st.session_state:
    st.session_state["nav_menu_comercial"] = "✍️ Lançamentos"
if "nav_redirect_menu" in st.session_state and st.session_state["nav_redirect_menu"]:
    st.session_state["nav_menu_comercial"] = st.session_state.pop("nav_redirect_menu")

# Calcula o Saldo: Saldo Inicial de 01/01/2026 + Entradas - Saídas (mesma regra do Painel Principal)
try:
    from database import listar_lancamentos as _listar_lanc_sb, obter_saldo_inicial as _obter_si_sb
    _df_sb = _listar_lanc_sb(user_id)
    _si_sb = float(_obter_si_sb(user_id, banco="Itaú", ano=2026))
    if not _df_sb.empty:
        _df_sb["valor"] = pd.to_numeric(_df_sb["valor"], errors="coerce").fillna(0.0)
        _df_sb["data_pagamento"] = pd.to_datetime(_df_sb["data_pagamento"], errors="coerce")
        _df_2026_sb = _df_sb[_df_sb["data_pagamento"].dt.year == 2026]
        _df_sem_cartao_sb = _df_2026_sb[~_df_2026_sb["banco"].astype(str).str.contains("Cartão", case=False, na=False)]
        _estornos_cartao_sb = _df_2026_sb[
            (_df_2026_sb["tipo"] == "Receita")
            & (_df_2026_sb["banco"].astype(str).str.contains("Cartão", case=False, na=False))
        ]["valor"].sum()
        _ent_sb = _df_sem_cartao_sb[_df_sem_cartao_sb["tipo"].isin(["Receita", "Outras Receitas", "Resgate de Investimento"])]["valor"].sum()
        _desp_sb = _df_2026_sb[
            (_df_2026_sb["tipo"] == "Despesa")
            & (_df_2026_sb["categoria_503020"] != "Sem Classificação (Fatura Cartão)")
        ]["valor"].sum() - _estornos_cartao_sb
        _saldo_atual_sb = float(_si_sb) + float(_ent_sb) - float(_desp_sb)
    else:
        _saldo_atual_sb = float(_si_sb)
except Exception:
    _saldo_atual_sb = 0.0

_saldo_sb_fmt = f"R$ {_saldo_atual_sb:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
if _saldo_sb_fmt.endswith(",00"):
    _saldo_sb_curto = _saldo_sb_fmt[:-3]
else:
    _saldo_sb_curto = _saldo_sb_fmt

import base64
manu_face_b64 = ""
if os.path.exists("manu_face.png"):
    with open("manu_face.png", "rb") as f_img:
        manu_face_b64 = base64.b64encode(f_img.read()).decode("utf-8")

with st.sidebar:
    if manu_face_b64:
        avatar_html = f'<img src="data:image/png;base64,{manu_face_b64}" style="width: 54px; height: 54px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.35); object-fit: cover; margin-right: 14px; box-shadow: 0 2px 10px rgba(0,0,0,0.3);" />'
    else:
        avatar_html = '<div style="width: 54px; height: 54px; border-radius: 50%; background: #C2A35C; color: #193035; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.1rem; margin-right: 14px;">EC</div>'
        
    st.markdown(f"""
    <div class="notranslate" translate="no" style="padding: 6px 4px 16px 4px; margin-bottom: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.15); display: flex; align-items: center;">
        {avatar_html}
        <div style="overflow: hidden;">
            <div style="font-weight: 600; font-size: 1.12rem; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{nome_usuario}</div>
            <div style="font-size: 0.94rem; color: #E2EEF0; margin-top: 3px; font-weight: 500;">Saldo: <b style="color: #FFDE7A;">{_saldo_sb_curto}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # --- BOTÃO + LANÇAMENTO RÁPIDO EM 1 CLIQUE (INSPIRADO NO '+' DOURADO DA REFERÊNCIA) ---
    with st.popover("➕ Lançamento Rápido", use_container_width=True):
        st.markdown("<p style='font-size:0.85rem; font-weight:800; color:#FFDE7A; margin-bottom:4px;'>⚡ Registro Instantâneo (1 Clique)</p>", unsafe_allow_html=True)
        q_tipo = st.radio("Natureza:", ["Despesa", "Receita"], horizontal=True, key="quick_tipo_sb")
        opcoes_q_sub = SUBCATEGORIAS_DESPESAS if q_tipo == "Despesa" else SUBCATEGORIAS_RECEITAS
        q_sub = st.selectbox("Categoria com Ícone:", opcoes_q_sub, key="quick_sub_sb")
        q_sonho_id = None
        if q_tipo == "Despesa" and "Patrimônio" in q_sub:
            df_sonhos_sb = listar_sonhos(user_id)
            if not df_sonhos_sb.empty:
                opcoes_sonhos_sb = {"Não vincular a Caixinha": None}
                for _, rs in df_sonhos_sb.iterrows():
                    opcoes_sonhos_sb[f"🎯 {rs['titulo']} (Falta {max(100.0 - (float(rs['valor_atual'])/max(float(rs['valor_alvo']),0.01)*100.0), 0.0):.1f}%)"] = int(rs['id'])
                escolha_sb = st.selectbox("🎯 Destinar para qual Caixinha / Sonho?", list(opcoes_sonhos_sb.keys()), key="quick_sonho_sb")
                q_sonho_id = opcoes_sonhos_sb[escolha_sb]
        q_desc = st.text_input("Descrição:", placeholder="Ex: Almoço, Uber, Supermercado...", key="quick_desc_sb")
        q_col1, q_col2 = st.columns(2)
        with q_col1:
            q_val = st.number_input("Valor (R$):", min_value=0.0, step=10.0, format="%.2f", key="quick_val_sb")
        with q_col2:
            q_banco = st.text_input("Conta/Banco:", value="Itaú", key="quick_banco_sb")
        q_col3, q_col4 = st.columns(2)
        with q_col3:
            q_data = st.date_input("Data:", value=date.today(), key="quick_data_sb")
        with q_col4:
            q_status = st.selectbox("Status:", ["Pago", "Pendente"], index=0, key="quick_status_sb")
        
        if st.button("💾 Salvar Agora", type="primary", use_container_width=True, key="btn_quick_save_sb"):
            if q_val <= 0:
                st.warning("Informe um valor maior que R$ 0,00.")
            else:
                import uuid
                desc_final_q = q_desc.strip() if q_desc.strip() else q_sub.split(" ", 1)[-1]
                cat_503020_q = MAPA_SUBCATEGORIA_503020.get(q_sub, "Desejo (30%)" if q_tipo == "Despesa" else "Renda (Não se aplica)")
                ded_q = 1 if q_sub in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"] else 0
                dt_q_str = q_data.strftime("%Y-%m-%d")
                adicionar_lancamento(
                    user_id=user_id,
                    tipo=q_tipo,
                    descricao=desc_final_q,
                    valor=q_val,
                    data_vencimento=dt_q_str,
                    categoria=cat_503020_q,
                    subcategoria=q_sub,
                    conta=q_banco.strip() or "Itaú",
                    status=q_status,
                    protocolo=f"FAST-{str(uuid.uuid4())[:6].upper()}",
                    data_pagamento=dt_q_str,
                    tributavel=0,
                    dedutivel=ded_q,
                    origem="Lançamento Rápido"
                )
                if q_sonho_id is not None:
                    info_ap = aportar_sonho(user_id, q_sonho_id, q_val, registrar_lancamento=False, banco=q_banco.strip() or "Itaú", data_aporte=dt_q_str)
                    if info_ap:
                        st.session_state["alerta_aporte_sonho"] = info_ap
                        st.toast(
                            f"🎯 Aplicação na Caixinha '{info_ap['titulo']}'! "
                            f"Você já atingiu {info_ap['pct_atingido']:.1f}% — Falta apenas {info_ap['pct_falta']:.1f}% (R$ {info_ap['valor_falta']:,.2f}) para realizar seu sonho!"
                        )
                else:
                    st.toast(f"✅ {q_sub}: R$ {q_val:,.2f} salvo com sucesso!")
                st.rerun()

    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    # --- LISTA DE MENU EM 1 TOQUE (ESTILO DRAWER NATIVO DA REFERÊNCIA) ---
    ITENS_MENU_DRAWER = [
        ("✍️  Lançamentos & 3 Caixinhas", "✍️ Lançamentos"),
        ("🪙  Painel & Gráficos", "🏠 Painel Principal"),
        ("💰  Contas & Extrato", "📊 Extrato e Alertas"),
        ("📝  Lembretes & Anotações", "📝 Lembretes & Anotações"),
        ("🔄  Pagamentos & Faturas", "💳 Faturas de Cartão"),
        ("📊  Meu Patrimônio", "💼 Meu Patrimônio"),
        ("🎯  Sonhos & Caixinhas", "🎯 Sonhos & Caixinhas"),
        ("👑  Planos & Consultoria VIP", "👑 Planos & Consultoria"),
        ("📖  Guia: Como Usar o App", "📖 Guia de Como Usar"),
        ("⚙️  Configurações", "⚙️ Minha Conta"),
    ]

    menu_atual = st.session_state.get("nav_menu_comercial", "✍️ Lançamentos")
    for rotulo_visivel, chave_destino in ITENS_MENU_DRAWER:
        ativo = (menu_atual == chave_destino)
        if st.button(
            rotulo_visivel,
            key=f"btn_nav_sb_{chave_destino}",
            use_container_width=True,
            type="primary" if ativo else "secondary"
        ):
            st.session_state["nav_menu_comercial"] = chave_destino
            st.rerun()

    st.markdown("<div style='margin: 8px 0; border-top: 1px solid rgba(255,255,255,0.12);'></div>", unsafe_allow_html=True)

    # --- AÇÕES RÁPIDAS DO MENU (COMPARTILHAR / AVALIAR / CONTATO - IGUAL À REFERÊNCIA) ---
    if "painel_util_sb" not in st.session_state:
        st.session_state["painel_util_sb"] = None

    if st.button("🔗  Compartilhar com amigos", key="btn_sb_share", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "share" else "share"
        st.rerun()
    if st.session_state["painel_util_sb"] == "share":
        st.code(
            "👑 Conheça o EconomyContY • Inteligência Financeira & Patrimonial!\n"
            "Acesse e teste gratuitamente: https://economyconty.streamlit.app",
            language="markdown"
        )

    if st.button("⭐  Avalie o aplicativo", key="btn_sb_rate", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "rate" else "rate"
        st.rerun()
    if st.session_state["painel_util_sb"] == "rate":
        nota_app = st.select_slider("Sua nota:", options=["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"], value="⭐⭐⭐⭐⭐", key="sl_rate_sb")
        if st.button("Enviar Avaliação", key="btn_send_rate_sb", use_container_width=True, type="primary"):
            st.toast(f"💛 Obrigado pela avaliação {nota_app}!")
            st.session_state["painel_util_sb"] = None
            st.rerun()

    if st.button("✉️  Entre em contato com a equipe", key="btn_sb_contact", use_container_width=True, type="secondary"):
        st.session_state["painel_util_sb"] = None if st.session_state["painel_util_sb"] == "contact" else "contact"
        st.rerun()
    if st.session_state["painel_util_sb"] == "contact":
        st.caption("📩 **Suporte EconomyContY:**\nEnvie dúvidas ou sugestões para a equipe técnica ou acesse **⚙️ Configurações**.")

    if st.button("🚪  Sair da Conta", key="btn_sb_logout", use_container_width=True, type="secondary"):
        st.session_state.usuario_logado = False
        st.session_state.user_id = None
        st.session_state.nome_usuario = ""
        st.rerun()

    agora_sync_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    st.markdown(f"""
    <div class="notranslate" translate="no" style="margin-top: 18px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1); display: flex; align-items: center; justify-content: space-between; font-size: 0.78rem; color: #B5D5DC;">
        <span>🔄 {agora_sync_str}</span>
        <span style="color: #C2A35C; font-weight: 700;">EconomyContY</span>
    </div>
    """, unsafe_allow_html=True)

menu = st.session_state.get("nav_menu_comercial", "✍️ Lançamentos")
user_id = st.session_state.user_id
nome_usuario = st.session_state.nome_usuario

# --- BARRA DE ACESSO RÁPIDO NO TOPO DA TELA (FACILITA O ACESSO MESMO COM O MENU LATERAL FECHADO) ---
cols_top_nav = st.columns([1.1, 0.9, 0.95, 1.1, 0.95, 1.15, 0.95, 0.95, 0.85, 0.9])
ATALHOS_TOPO = [
    ("✍️ Caixinhas", "✍️ Lançamentos"),
    ("🪙 Painel", "🏠 Painel Principal"),
    ("💰 Extrato", "📊 Extrato e Alertas"),
    ("📝 Lembretes", "📝 Lembretes & Anotações"),
    ("🔄 Faturas", "💳 Faturas de Cartão"),
    ("📊 Patrimônio", "💼 Meu Patrimônio"),
    ("🎯 Sonhos", "🎯 Sonhos & Caixinhas"),
    ("👑 Planos", "👑 Planos & Consultoria"),
    ("📖 Guia", "📖 Guia de Como Usar"),
    ("⚙️ Config.", "⚙️ Minha Conta"),
]
for idx_tn, (lbl_tn, dest_tn) in enumerate(ATALHOS_TOPO):
    with cols_top_nav[idx_tn]:
        if st.button(
            lbl_tn,
            key=f"top_quick_nav_{dest_tn}",
            use_container_width=True,
            type="primary" if menu == dest_tn else "secondary"
        ):
            st.session_state["nav_menu_comercial"] = dest_tn
            st.rerun()

# Notificação persistente de evolução de Sonho / Caixinha quando houver aporte recente
if st.session_state.get("alerta_aporte_sonho"):
    info_s = st.session_state.pop("alerta_aporte_sonho")
    if info_s["pct_falta"] <= 0:
        st.balloons()
        st.success(
            f"🏆 **PARABÉNS! SONHO 100% REALIZADO!** Com a aplicação de **R$ {info_s['valor_aporte']:,.2f}**, "
            f"sua Caixinha **{info_s['titulo']}** chegou a **R$ {info_s['novo_valor']:,.2f}** (Meta: R$ {info_s['valor_alvo']:,.2f})! **Falta 0,0%!**"
        )
    else:
        st.info(
            f"🎯 **Sinalizador de Sonho ({info_s['titulo']}):** Aplicação de **R$ {info_s['valor_aporte']:,.2f}** registrada na caixinha! "
            f"Saldo acumulado: **R$ {info_s['novo_valor']:,.2f}** ({info_s['pct_atingido']:.1f}% concluído) • "
            f"⏳ **Falta {info_s['pct_falta']:.1f}% (R$ {info_s['valor_falta']:,.2f}) para atingir seu sonho!**"
        )

# ------------------------------------------------------------------------------
# ROTEAMENTO EXECUTIVO MULTI-TENANT (ECONOMYCONTY COMERCIAL & DEMO)
# ------------------------------------------------------------------------------
import importlib

if "Painel Principal" in menu:
    import modules.painel as _m_painel
    importlib.reload(_m_painel)
    _m_painel.render_painel_principal(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Lançamentos" in menu:
    import modules.lancamentos as _m_lanc
    importlib.reload(_m_lanc)
    _m_lanc.render_lancamentos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Extrato" in menu:
    import modules.extrato as _m_ext
    importlib.reload(_m_ext)
    _m_ext.render_extrato(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Fatura" in menu:
    import modules.faturas as _m_fat
    importlib.reload(_m_fat)
    _m_fat.render_faturas(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Patrimônio" in menu:
    import modules.patrimonio as _m_pat
    importlib.reload(_m_pat)
    _m_pat.render_patrimonio(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Sonhos" in menu:
    import modules.sonhos as _m_son
    importlib.reload(_m_son)
    _m_son.render_sonhos(user_id=user_id, nome_usuario=nome_usuario, manu_face_b64=manu_face_b64)

elif "Lembretes" in menu or "Anotações" in menu:
    import database as _db_lemb
    importlib.reload(_db_lemb)
    st.markdown("""
    <div style="margin-bottom: 1.2rem; padding-bottom: 0.8rem; border-bottom: 1px solid rgba(212, 175, 55, 0.25);">
        <h1 style="margin: 0; font-size: 2rem; font-weight: 800; background: linear-gradient(90deg, #F9FAFB, #FFDE7A); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            📝 Bloco de Anotações & Lembretes de Contas
        </h1>
        <p style="margin: 4px 0 0 0; color: #9CA3AF; font-size: 0.92rem;">
            Anote suas despesas e datas de vencimento para nunca esquecer de pagar nenhuma conta • <b>Independente do Extrato e do Saldo</b>
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background: rgba(16, 185, 129, 0.10); border: 1px solid rgba(16, 185, 129, 0.35); border-left: 4px solid #10B981; border-radius: 10px; padding: 10px 16px; margin-bottom: 18px; font-size: 0.84rem; color: #E2EEF0;">
        🔒 <b>Bloco 100% Independente:</b> Tudo o que você anotar aqui funciona como sua agenda pessoal de vencimentos e rascunhos. <b>Não altera o seu Saldo nem os gráficos do Painel Principal.</b>
    </div>
    """, unsafe_allow_html=True)

    def _extrair_dia_venc_c(val_raw, padrao=10) -> int:
        try:
            s = str(val_raw).strip()
            if s.isdigit():
                return max(1, min(31, int(s)))
            if "-" in s or "/" in s:
                return max(1, min(31, int(pd.to_datetime(s).day)))
            return max(1, min(31, int(float(s))))
        except Exception:
            return padrao

    df_anot_c = _db_lemb.listar_anotacoes_vencimentos(user_id)
    hoje_dia_c = date.today().day
    if not df_anot_c.empty:
        df_anot_c["dia_num"] = df_anot_c["data_vencimento"].apply(lambda x: _extrair_dia_venc_c(x, hoje_dia_c))
        df_anot_c["ordem_status"] = df_anot_c["status_lembrete"].apply(lambda s: 0 if str(s) == "Pendente" else 1)
        df_anot_c = df_anot_c.sort_values(["ordem_status", "dia_num", "id"], ascending=[True, True, False]).reset_index(drop=True)

    qtd_urg_c, val_urg_c = 0, 0.0
    qtd_p7_c, val_p7_c = 0, 0.0
    qtd_pend_c, val_pend_c = 0, 0.0
    qtd_pg_c = 0

    if not df_anot_c.empty:
        for _, r_ac in df_anot_c.iterrows():
            st_lc = str(r_ac.get("status_lembrete", "Pendente"))
            v_ec = float(r_ac.get("valor_estimado") or 0.0)
            dia_vc = int(r_ac.get("dia_num", hoje_dia_c))
            dias_rc = dia_vc - hoje_dia_c
            if st_lc == "Pendente":
                qtd_pend_c += 1
                val_pend_c += v_ec
                if dias_rc <= 0:
                    qtd_urg_c += 1
                    val_urg_c += v_ec
                elif 0 < dias_rc <= 7:
                    qtd_p7_c += 1
                    val_p7_c += v_ec
            else:
                qtd_pg_c += 1

    kc1, kc2, kc3, kc4 = st.columns(4)
    with kc1:
        st.metric("🚨 Vencem Hoje / Atrasadas", f"{qtd_urg_c} conta(s)", delta=f"R$ {val_urg_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="inverse" if qtd_urg_c > 0 else "off")
    with kc2:
        st.metric("⏳ Vencem nos Próximos 7 Dias", f"{qtd_p7_c} conta(s)", delta=f"R$ {val_p7_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="off")
    with kc3:
        st.metric("📌 Total Pendente no Bloco", f"{qtd_pend_c} conta(s)", delta=f"R$ {val_pend_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta_color="off")
    with kc4:
        st.metric("✅ Já Pagas / Baixadas", f"{qtd_pg_c} conta(s)", delta="Concluídas", delta_color="normal")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    col_esq_c, col_dir_c = st.columns([1.45, 1.0], gap="large")

    with col_esq_c:
        st.markdown("### 📅 1. Anotar Conta & Dia de Vencimento")
        with st.form("form_nova_anotacao_comercial", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns([1.9, 0.9, 1.0])
            with fc1:
                ac_desc = st.text_input("Despesa / Conta a Pagar *", placeholder="Ex: Luz Enel, Condomínio, Fatura Itaú, Escola...")
            with fc2:
                ac_dia = st.number_input("Dia de Vencimento *", min_value=1, max_value=31, value=hoje_dia_c, step=1, format="%d")
            with fc3:
                ac_val = st.number_input("Valor Estimado (R$)", min_value=0.0, step=10.0, format="%.2f")
            fc4, fc5 = st.columns([2.2, 1.0])
            with fc4:
                ac_obs = st.text_input("Observação / Código Pix ou Boleto (Opcional)", placeholder="Ex: Pagar via Pix, Boleto no e-mail...")
            with fc5:
                st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
                ac_rec = st.checkbox("🔁 Repetir todo mês", value=True)
            if st.form_submit_button("➕ Adicionar ao Bloco de Vencimentos", use_container_width=True):
                if not ac_desc.strip():
                    st.warning("⚠️ Informe o nome da conta ou despesa para anotar.")
                else:
                    _db_lemb.adicionar_anotacao_vencimento(user_id, ac_desc.strip(), f"{int(ac_dia):02d}", float(ac_val), ac_obs.strip(), 1 if ac_rec else 0)
                    st.toast(f"📝 '{ac_desc.strip()}' anotada para o Dia {int(ac_dia):02d}!")
                    st.rerun()

        st.markdown("---")
        filtro_vis_c = st.radio("Exibir lembretes:", ["📌 Apenas Pendentes", "📋 Todos (Pendentes + Pagos)", "✏️ Editar Tudo em Tabela"], horizontal=True, key="rad_filtro_anot_com")

        if df_anot_c.empty:
            st.info("✨ Nenhuma conta anotada ainda. Use o quadro acima para anotar suas próximas contas e o dia de vencimento!")
        elif filtro_vis_c == "✏️ Editar Tudo em Tabela":
            df_ed_c = st.data_editor(
                df_anot_c[["id", "descricao", "dia_num", "valor_estimado", "observacao", "status_lembrete", "recorrente_mensal"]],
                column_config={
                    "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
                    "descricao": st.column_config.TextColumn("Conta / Despesa", width="medium"),
                    "dia_num": st.column_config.NumberColumn("Dia Vencimento", min_value=1, max_value=31, step=1, format="Dia %d", width="small"),
                    "valor_estimado": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f", width="small"),
                    "observacao": st.column_config.TextColumn("Observação / Pix / Boleto", width="medium"),
                    "status_lembrete": st.column_config.SelectboxColumn("Status", options=["Pendente", "Pago"], width="small"),
                    "recorrente_mensal": st.column_config.CheckboxColumn("Mensal?", width="small"),
                },
                hide_index=True,
                use_container_width=True,
                key="editor_anotacoes_comercial"
            )
            if st.button("💾 Salvar Alterações da Tabela", type="primary", use_container_width=True, key="btn_save_tbl_anot_c"):
                for _, r_ec in df_ed_c.iterrows():
                    dia_ed_c = max(1, min(31, int(r_ec["dia_num"] or 1)))
                    _db_lemb.atualizar_anotacao_completa(
                        user_id, int(r_ec["id"]), r_ec["descricao"], f"{dia_ed_c:02d}",
                        float(r_ec["valor_estimado"] or 0.0), r_ec["observacao"], r_ec["status_lembrete"], 1 if r_ec["recorrente_mensal"] else 0
                    )
                st.success("✅ Anotações atualizadas com sucesso!")
                st.rerun()
        else:
            df_show_c = df_anot_c[df_anot_c["status_lembrete"] == "Pendente"] if filtro_vis_c == "📌 Apenas Pendentes" else df_anot_c
            if df_show_c.empty:
                st.success("🎉 Todas as contas anotadas já estão marcadas como Pagas!")
            else:
                for _, r_ic in df_show_c.iterrows():
                    id_ic = int(r_ic["id"])
                    desc_ic = str(r_ic["descricao"])
                    val_ic = float(r_ic.get("valor_estimado") or 0.0)
                    obs_ic = str(r_ic.get("observacao") or "")
                    st_ic = str(r_ic.get("status_lembrete") or "Pendente")
                    rec_ic = int(r_ic.get("recorrente_mensal") or 0)
                    dia_ic = int(r_ic.get("dia_num", hoje_dia_c))
                    dt_fmt_ic = f"Dia {dia_ic:02d}"
                    dias_ic = dia_ic - hoje_dia_c
                    if st_ic == "Pago":
                        cor_b, bg_c, b_txt, b_bg = "#10B981", "rgba(16, 185, 129, 0.08)", "✅ PAGA", "#059669"
                    elif dias_ic < 0:
                        cor_b, bg_c, b_txt, b_bg = "#EF4444", "rgba(239, 68, 68, 0.14)", f"🔴 ATRASADA HÁ {abs(dias_ic)} DIA(S)", "#DC2626"
                    elif dias_ic == 0:
                        cor_b, bg_c, b_txt, b_bg = "#F59E0B", "rgba(245, 158, 11, 0.16)", "🚨 VENCE HOJE!", "#D97706"
                    elif dias_ic <= 5:
                        cor_b, bg_c, b_txt, b_bg = "#FBBF24", "rgba(251, 191, 36, 0.11)", f"⚠️ VENCE EM {dias_ic} DIA(S)", "#B45309"
                    else:
                        cor_b, bg_c, b_txt, b_bg = "#38BDF8", "rgba(14, 54, 70, 0.55)", f"🗓️ FALTAM {dias_ic} DIAS", "#0284C7"

                    val_str_ic = f"R$ {val_ic:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if val_ic > 0 else "Valor livre / a definir"
                    tag_rc = " • 🔁 Todo mês" if rec_ic else ""
                    obs_hc = f"<div style='font-size:0.80rem; color:#CBD5E1; margin-top:4px;'>💬 {obs_ic}</div>" if obs_ic else ""

                    cc_card, cc_a1, cc_a2 = st.columns([3.4, 1.05, 0.55], vertical_alignment="center")
                    with cc_card:
                        st.markdown(f"""
                        <div style="background:{bg_c}; border:1px solid rgba(255,255,255,0.12); border-left:5px solid {cor_b}; border-radius:12px; padding:10px 14px; margin-bottom:6px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                                <div style="font-size:0.98rem; font-weight:800; color:#FFFFFF;">
                                    {desc_ic} <span style="font-size:0.76rem; color:#FFDE7A; font-weight:600;">({val_str_ic}{tag_rc})</span>
                                </div>
                                <span style="background:{b_bg}; color:#FFF; font-size:0.70rem; font-weight:800; padding:2px 9px; border-radius:999px;">
                                    {b_txt} • 📅 {dt_fmt_ic}
                                </span>
                            </div>
                            {obs_hc}
                        </div>
                        """, unsafe_allow_html=True)
                    with cc_a1:
                        if st_ic == "Pendente":
                            if st.button("✅ Paguei", key=f"btn_ok_anot_c_{id_ic}", use_container_width=True, type="primary"):
                                _db_lemb.atualizar_status_anotacao(user_id, id_ic, "Pago")
                                st.toast(f"✅ '{desc_ic}' (Dia {dia_ic:02d}) marcada como Paga!")
                                st.rerun()
                        else:
                            if st.button("↩️ Reabrir", key=f"btn_reopen_anot_c_{id_ic}", use_container_width=True):
                                _db_lemb.atualizar_status_anotacao(user_id, id_ic, "Pendente")
                                st.rerun()
                    with cc_a2:
                        if st.button("🗑️", key=f"btn_del_anot_c_{id_ic}", help="Excluir anotação", use_container_width=True):
                            _db_lemb.excluir_anotacao_vencimento(user_id, id_ic)
                            st.rerun()

    with col_dir_c:
        st.markdown("### 📒 2. Caderno / Rascunho Livre")
        texto_salvo_c, dt_ult_salvo_c = _db_lemb.obter_bloco_notas_livre(user_id)
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(212, 175, 55, 0.16) 0%, rgba(14, 54, 70, 0.75) 100%); border: 1px solid rgba(212, 175, 55, 0.40); border-top: 4px solid #D4AF37; border-radius: 14px; padding: 12px 16px; margin-bottom: 10px;">
            <div style="font-size: 0.90rem; font-weight: 800; color: #FFDE7A;">📌 Post-it & Anotações Gerais</div>
            <div style="font-size: 0.78rem; color: #E2EEF0; margin-top: 2px;">
                Espaço livre para anotar lembretes gerais, chaves Pix, datas de fechamento de cartões ou recados do mês.
                {f'<br><span style="color:#34D399; font-weight:700;">🕒 Última gravação: {dt_ult_salvo_c}</span>' if dt_ult_salvo_c else ''}
            </div>
        </div>
        """, unsafe_allow_html=True)
        novo_texto_livre_c = st.text_area(
            "Suas anotações livres:",
            value=texto_salvo_c,
            height=360,
            placeholder="Exemplo:\n• Dia 05: Conferir boleto do condomínio\n• Dia 10: Vencimento Cartão Itaú\n• Dia 15: Vencimento Cartão Santander...",
            key="txt_area_bloco_livre_comercial"
        )
        if st.button("💾 Salvar Caderno Livre", type="primary", use_container_width=True, key="btn_salvar_caderno_comercial"):
            _db_lemb.salvar_bloco_notas_livre(user_id, novo_texto_livre_c)
            st.success("✅ Suas anotações livres foram salvas!")
            st.rerun()

elif "Guia" in menu:
    st.markdown("""
    <div style="margin-bottom: 1.2rem; padding-bottom: 0.8rem; border-bottom: 1px solid rgba(212, 175, 55, 0.25);">
        <h1 style="margin: 0; font-size: 2rem; font-weight: 800; background: linear-gradient(90deg, #F9FAFB, #FFDE7A); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            📖 Guia Rápido: Como Utilizar o EconomyContY
        </h1>
        <p style="margin: 4px 0 0 0; color: #9CA3AF; font-size: 0.92rem;">
            Resumo simplificado do passo a passo e da função de cada aba do aplicativo
        </p>
    </div>
    """, unsafe_allow_html=True)

    GUIA_ABAS_COMERCIAL = [
        (
            "1️⃣ ✍️ Lançamentos & As 3 Caixinhas (50/30/20)",
            "Página Inicial do App",
            "#10B981",
            "É por onde tudo começa! Escolha entre <b>📤 DESPESAS</b> ou <b>📥 RENDA</b>, clique no <b>ícone circular colorido</b> dentro de uma das 3 Caixinhas (<b>50% Essencial</b>, <b>30% Estilo de Vida</b> ou <b>20% Futuro</b>), informe o valor e clique em <b>Salvar</b>. Você também pode ler cupons fiscais com o <b>📸 Scanner IA</b> ou importar extratos na aba <b>📂 Importar CSV</b>.",
            "✍️ Lançamentos",
            "✍️ Abrir Lançamentos & 3 Caixinhas"
        ),
        (
            "2️⃣ 🪙 Painel & Gráficos (Dashboard Executivo)",
            "Visão Geral & Termômetro 50/30/20",
            "#D4AF37",
            "Mostra o resumo das suas Entradas, Saídas, Disponibilidade em Conta e o <b>Termômetro da Regra 50/30/20</b>. No botão <b>🏦 Saldo Inicial</b> você informa quanto tinha na conta no começo do ano. <b>Dica:</b> Clique em qualquer barra dos gráficos para ver e editar os lançamentos daquela categoria na mesma hora!",
            "🏠 Painel Principal",
            "🪙 Abrir Painel & Gráficos"
        ),
        (
            "3️⃣ 💰 Contas & Extrato (Tabela Editável e Alertas)",
            "Consulta, Filtros e Reclassificação",
            "#38BDF8",
            "Liste todos os seus lançamentos filtrando por mês, categoria, banco ou busca por texto. Na <b>✏️ Tabela Editável</b>, basta dar 2 cliques em qualquer linha para trocar a categoria, o ícone ou mudar o status de <i>Pendente</i> para <i>Pago</i>.",
            "📊 Extrato e Alertas",
            "💰 Abrir Contas & Extrato"
        ),
        (
            "4️⃣ 📝 Lembretes & Anotações (Bloco Independente)",
            "Agenda de Vencimentos & Post-it",
            "#F59E0B",
            "Funciona como seu caderno pessoal para <b>não esquecer de pagar nenhuma conta</b> (não altera o saldo nem os gráficos). Basta digitar o nome da conta e o <b>Dia do Vencimento (1 a 31)</b>. Quando pagar, clique em <b>✅ Paguei</b>. Ao lado, use o <b>Caderno Livre</b> para rascunhos gerais.",
            "📝 Lembretes & Anotações",
            "📝 Abrir Lembretes & Anotações"
        ),
        (
            "5️⃣ 🔄 Pagamentos & Faturas de Cartão",
            "Importação de Faturas & Melhor Dia de Compra",
            "#EC4899",
            "Descubra o melhor dia para comprar no seu cartão e faça upload das suas faturas em <b>Excel (Itaú/Nubank)</b> ou <b>PDF (Santander, inclusive com senha)</b>. O sistema classifica os itens automaticamente para você revisar antes de salvar.",
            "💳 Faturas de Cartão",
            "🔄 Abrir Faturas de Cartão"
        ),
        (
            "6️⃣ 📊 Meu Patrimônio & Consultor IA",
            "Investimentos, Reserva e Evolução",
            "#8B5CF6",
            "Cadastre seus saldos bancários e investimentos (CDB, Tesouro Direto, Previdência, FGTS, Cripto e Caixinhas). Acompanhe o gráfico de evolução patrimonial mês a mês e receba análises da <b>Consultora IA Manu</b>.",
            "💼 Meu Patrimônio",
            "📊 Abrir Meu Patrimônio"
        ),
        (
            "7️⃣ 🎯 Sonhos & Caixinhas Planejadas",
            "Metas Financeiras com Barra de Progresso",
            "#14B8A6",
            "Crie objetivos específicos (ex: <i>Reserva de Emergência, Viagem, Casa, Carro</i>) com valor-alvo e prazo. Sempre que guardar dinheiro, clique em <b>💰 + Aplicar na Caixinha</b> e o app mostrará exatamente quantos % faltam para realizar seu sonho!",
            "🎯 Sonhos & Caixinhas",
            "🎯 Abrir Sonhos & Caixinhas"
        ),
        (
            "8️⃣ ⚙️ Configurações & Segurança",
            "Perfil, Chave de IA e Senha",
            "#64748B",
            "Altere sua senha de acesso, consulte os dados do seu perfil e, se desejar, configure sua chave gratuita do Google Gemini para leitura de cupons por foto.",
            "⚙️ Minha Conta",
            "⚙️ Abrir Configurações"
        ),
    ]

    for i_g in range(0, len(GUIA_ABAS_COMERCIAL), 2):
        par_g = GUIA_ABAS_COMERCIAL[i_g:i_g + 2]
        cols_g = st.columns(2, gap="medium")
        for j_g, (tit_g, sub_g, cor_g, desc_g, dest_g, lbl_btn_g) in enumerate(par_g):
            with cols_g[j_g]:
                st.markdown(f"""
                <div style="background: rgba(14, 54, 70, 0.55); border: 1px solid rgba(255,255,255,0.12); border-left: 5px solid {cor_g}; border-radius: 14px; padding: 16px 18px; margin-bottom: 8px; min-height: 165px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                        <div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF;">{tit_g}</div>
                        <span style="background: rgba(0,0,0,0.35); color: #FFDE7A; border: 1px solid rgba(212,175,55,0.35); font-size: 0.72rem; font-weight: 700; padding: 2px 9px; border-radius: 999px;">
                            {sub_g}
                        </span>
                    </div>
                    <div style="font-size: 0.85rem; color: #E2EEF0; margin-top: 10px; line-height: 1.45;">
                        {desc_g}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(lbl_btn_g, key=f"btn_guia_ir_{dest_g}", use_container_width=True):
                    st.session_state["nav_menu_comercial"] = dest_g
                    st.rerun()
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

elif "Planos" in menu or "Consultoria" in menu:
    import database as _db_planos
    importlib.reload(_db_planos)
    cfg_p = _db_planos.obter_config_comercial()
    wpp_digits = "".join(c for c in cfg_p.get("whatsapp_comercial", "") if c.isdigit()) or "5562999999999"

    url_mensal = cfg_p.get("link_checkout_mensal") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20assinar%20o%20Plano%20Mensal%20({cfg_p['preco_mensal']})%20do%20EconomyContY."
    url_anual = cfg_p.get("link_checkout_anual") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20garantir%20a%20Oferta%20de%20Lan%C3%A7amento%20do%20Plano%20Anual%20({cfg_p['preco_anual_por']})%20do%20EconomyContY."
    url_vip = cfg_p.get("link_checkout_vip") or f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Quero%20contratar%20o%20Plano%20VIP%20(App%20EconomyContY%20%2B%20Consultoria%20Financeira%2050/30/20%20e%20IRPF)."
    url_duvidas = f"https://wa.me/{wpp_digits}?text=Ol%C3%A1%20Emanuela!%20Estou%20testando%20o%20EconomyContY%20e%20gostaria%20de%20tirar%20uma%20d%C3%BAvida%20sobre%20os%20planos."

    st.markdown("""
    <div style="margin-bottom: 1.2rem; padding-bottom: 0.8rem; border-bottom: 1px solid rgba(212, 175, 55, 0.25);">
        <h1 style="margin: 0; font-size: 2.05rem; font-weight: 800; background: linear-gradient(90deg, #F9FAFB, #FFDE7A); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            👑 Planos de Assinatura & Consultoria Financeira VIP
        </h1>
        <p style="margin: 4px 0 0 0; color: #CBD5E1; font-size: 0.94rem;">
            Escolha entre usar o aplicativo no seu ritmo ou contar com o acompanhamento especializado da <b>Emanuela Freires</b> para organizar suas 3 Caixinhas e seu IRPF
        </p>
    </div>
    """, unsafe_allow_html=True)

    col_pl1, col_pl2, col_pl3 = st.columns(3, gap="medium")

    with col_pl1:
        st.markdown(f"""
        <div style="background: rgba(14, 54, 70, 0.65); border: 1px solid rgba(255, 255, 255, 0.16); border-top: 4px solid #38BDF8; border-radius: 18px; padding: 22px 20px; min-height: 430px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <span style="background: rgba(56, 189, 248, 0.18); color: #38BDF8; font-size: 0.72rem; font-weight: 800; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                    FLEXIBILIDADE MENSAL
                </span>
                <div style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF; margin-top: 10px;">
                    📅 Plano App Mensal
                </div>
                <div style="font-size: 0.82rem; color: #94A3B8; margin-top: 2px;">
                    Para quem prefere renovar mês a mês sem fidelidade
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(255,255,255,0.1); border-bottom: 1px solid rgba(255,255,255,0.1);">
                    <div style="font-size: 2.0rem; font-weight: 900; color: #FFFFFF; line-height: 1.1;">
                        {cfg_p['preco_mensal']}<span style="font-size: 0.9rem; font-weight: 500; color: #94A3B8;">/mês</span>
                    </div>
                    <div style="font-size: 0.78rem; color: #38BDF8; margin-top: 4px; font-weight: 600;">
                        Cancele quando quiser
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #E2EEF0; line-height: 1.65;">
                    ✅ <b>Método Visual das 3 Caixinhas</b> (50/30/20)<br>
                    ✅ <b>Lançamento em 1 Clique</b> + Termômetro<br>
                    ✅ <b>Importador de Faturas</b> (Excel & PDF)<br>
                    ✅ <b>Importador de Extratos CSV</b><br>
                    ✅ <b>Bloco de Lembretes</b> & Post-it Livre<br>
                    ✅ <b>Gestão de Patrimônio</b> & Sonhos<br>
                    ✅ <b>Scanner de Cupons com IA</b>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.link_button(f"📅 Assinar Plano Mensal ({cfg_p['preco_mensal']})", url_mensal, use_container_width=True)

    with col_pl2:
        st.markdown(f"""
        <div style="background: linear-gradient(160deg, rgba(16, 185, 129, 0.22) 0%, rgba(14, 54, 70, 0.95) 100%); border: 2px solid #10B981; border-top: 6px solid #10B981; border-radius: 18px; padding: 22px 20px; min-height: 430px; box-shadow: 0 12px 32px rgba(16, 185, 129, 0.20); display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="background: #10B981; color: #041418; font-size: 0.72rem; font-weight: 900; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                        🔥 OFERTA DE LANÇAMENTO
                    </span>
                    <span style="color: #FFDE7A; font-size: 0.75rem; font-weight: 800;">⭐ Mais Escolhido</span>
                </div>
                <div style="font-size: 1.28rem; font-weight: 800; color: #FFFFFF; margin-top: 10px;">
                    🚀 Plano App Anual
                </div>
                <div style="font-size: 0.82rem; color: #CBD5E1; margin-top: 2px;">
                    12 meses de controle total por menos de R$ 0,30 por dia
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(255,255,255,0.14); border-bottom: 1px solid rgba(255,255,255,0.14);">
                    <div style="font-size: 0.82rem; color: #94A3B8; text-decoration: line-through;">
                        De {cfg_p['preco_anual_de']}/ano
                    </div>
                    <div style="font-size: 2.15rem; font-weight: 900; color: #FFDE7A; line-height: 1.1;">
                        {cfg_p['preco_anual_por']}<span style="font-size: 0.9rem; font-weight: 600; color: #E2EEF0;">/ano à vista</span>
                    </div>
                    <div style="font-size: 0.80rem; color: #34D399; margin-top: 4px; font-weight: 700;">
                        ou {cfg_p['parcela_anual']} no cartão
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #FFFFFF; line-height: 1.65;">
                    ✅ <b>Tudo do Plano Mensal</b> durante 12 meses<br>
                    ✅ <b>Simulador Anual de IRPF Integrado</b> (Saúde, Educação, INSS e Dedução Legal vs. Simplificada)<br>
                    ✅ <b>Consultora IA Manu</b> para análise de carteira<br>
                    ✅ <b>Comparativo com CDI, Selic e IPCA</b> (Banco Central)<br>
                    ✅ <b>Gráficos Interativos</b> com edição em 1 clique<br>
                    ✅ <b>Economia imediata de mais de 65%</b> sobre o mensal
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.link_button(f"🔥 Garantir Oferta Anual ({cfg_p['preco_anual_por']})", url_anual, use_container_width=True, type="primary")

    with col_pl3:
        st.markdown(f"""
        <div style="background: linear-gradient(160deg, rgba(212, 175, 55, 0.24) 0%, rgba(14, 54, 70, 0.96) 100%); border: 2px solid #D4AF37; border-top: 6px solid #FFDE7A; border-radius: 18px; padding: 22px 20px; min-height: 430px; box-shadow: 0 12px 32px rgba(212, 175, 55, 0.22); display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="background: linear-gradient(90deg, #FFDE7A, #D4AF37); color: #041418; font-size: 0.72rem; font-weight: 900; padding: 3px 10px; border-radius: 999px; letter-spacing: 0.5px;">
                        👑 APP + CONSULTORIA VIP
                    </span>
                    <span style="color: #FFDE7A; font-size: 0.75rem; font-weight: 800;">Vagas Limitadas</span>
                </div>
                <div style="font-size: 1.25rem; font-weight: 800; color: #FFDE7A; margin-top: 10px;">
                    👑 App + Mentoria & IRPF
                </div>
                <div style="font-size: 0.82rem; color: #E2EEF0; margin-top: 2px;">
                    Você não precisa fazer sozinho(a): acompanhamento direto com <b>Emanuela Freires</b>
                </div>
                <div style="margin: 18px 0 14px 0; padding: 12px 0; border-top: 1px solid rgba(212,175,55,0.28); border-bottom: 1px solid rgba(212,175,55,0.28);">
                    <div style="font-size: 0.82rem; color: #94A3B8; text-decoration: line-through;">
                        De {cfg_p['preco_vip_de']}
                    </div>
                    <div style="font-size: 2.15rem; font-weight: 900; color: #FFFFFF; line-height: 1.1;">
                        {cfg_p['preco_vip_por']}<span style="font-size: 0.9rem; font-weight: 600; color: #FFDE7A;">/pacote anual</span>
                    </div>
                    <div style="font-size: 0.80rem; color: #FFDE7A; margin-top: 4px; font-weight: 700;">
                        ou {cfg_p['parcela_vip']} no cartão
                    </div>
                </div>
                <div style="font-size: 0.84rem; color: #FFFFFF; line-height: 1.65;">
                    👑 <b>1 Ano de Acesso Completo ao EconomyContY</b><br>
                    👑 <b>Implantação Assistida:</b> apoio para importar seus primeiros extratos e faturas de cartão<br>
                    👑 <b>Diagnóstico Individual 50/30/20:</b> análise personalizada das suas 3 Caixinhas e metas<br>
                    👑 <b>Planejamento Tributário de IRPF:</b> revisão das suas despesas dedutíveis para pagar menos imposto ou restituir mais<br>
                    👑 <b>Suporte Prioritário via WhatsApp</b>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.link_button(f"👑 Quero o Plano VIP + Consultoria ({cfg_p['preco_vip_por']})", url_vip, use_container_width=True, type="primary")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    c_gar, c_wpp = st.columns([2.2, 1.0], vertical_alignment="center")
    with c_gar:
        st.markdown("""
        <div style="background: rgba(16, 185, 129, 0.10); border: 1px solid rgba(16, 185, 129, 0.35); border-radius: 12px; padding: 12px 18px; font-size: 0.85rem; color: #E2EEF0;">
            🛡️ <b>Garantia Incondicional de 7 Dias + Segurança LGPD:</b> Você pode assinar, testar todas as funcionalidades com seus dados reais e, se não ficar 100% satisfeito(a), solicitar reembolso integral em até 7 dias.
        </div>
        """, unsafe_allow_html=True)
    with c_wpp:
        st.link_button("💬 Tirar Dúvidas no WhatsApp", url_duvidas, use_container_width=True)

elif "Minha Conta" in menu:
    st.markdown("<h2 class='brand-title' style='margin-bottom: 5px;'>Minha Conta & Segurança</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94A3B8; margin-bottom: 25px;'>Gerencie seus dados de acesso e preferências do aplicativo.</p>", unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.markdown(f"""
            <div class='kpi-card' style='margin-bottom: 20px;'>
                <div class='kpi-label'>Perfil do Usuário</div>
                <div style='font-size: 1.2rem; font-weight: 700; color: #FFFFFF;'>{nome_usuario}</div>
                <div style='color: #94A3B8; font-size: 0.85rem; margin-top: 4px;'>ID da Conta: #{user_id}</div>
                <div style='color: #D4AF37; font-size: 0.85rem; margin-top: 4px;'>Plano Atual: {st.session_state.plano_usuario}</div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("#### 🤖 Inteligência Artificial (Visão de Cupom)")
        with st.expander("Configurar Chave Google Gemini API (Opcional)", expanded=False):
            st.markdown("<p style='font-size: 0.82rem; color: #94A3B8;'>Para habilitar leitura multimodal em tempo real com precisão máxima pelo modelo Gemini 1.5 Flash, insira sua chave gratuita do Google AI Studio.</p>", unsafe_allow_html=True)
            gemini_key_input = st.text_input("Chave Gemini API", value=st.session_state.get("gemini_api_key", ""), type="password", placeholder="AIzaSy...")
            if st.button("SALVAR CHAVE DE IA"):
                st.session_state.gemini_api_key = gemini_key_input.strip()
                st.success("Chave de IA configurada com sucesso!")
        
    with col_p2:
        st.markdown("#### 🔒 Alterar Senha")
        with st.form("form_change_pass"):
            senha_atual = st.text_input("Senha Atual", type="password")
            nova_senha = st.text_input("Nova Senha (mín. 6 dígitos)", type="password")
            conf_senha = st.text_input("Confirmar Nova Senha", type="password")
            
            if st.form_submit_button("ATUALIZAR SENHA", use_container_width=True):
                if nova_senha != conf_senha:
                    st.error("A confirmação da senha não confere.")
                else:
                    ok, msg = alterar_senha(user_id, senha_atual, nova_senha)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    st.markdown("---")
    st.markdown("#### 👑 Configuração Comercial da Vitrine de Planos (Kiwify / Hotmart / Asaas / WhatsApp)")
    st.caption("Configure abaixo os preços exibidos na aba **👑 Planos & Consultoria VIP** e cole os links do seu checkout (Kiwify, Hotmart, Asaas ou Mercado Pago). Se deixar o link em branco, o botão do plano abrirá automaticamente uma conversa no seu WhatsApp Comercial já com a mensagem preenchida!")

    import database as _db_cfg_adm
    cfg_atual_adm = _db_cfg_adm.obter_config_comercial()
    with st.expander("💳 Editar Preços, WhatsApp e Links de Pagamento dos 3 Planos", expanded=False):
        with st.form("form_config_comercial_planos"):
            c_adm1, c_adm2, c_adm3 = st.columns(3)
            with c_adm1:
                st.markdown("**📅 1. Plano App Mensal**")
                in_p_mensal = st.text_input("Preço Mensal:", value=cfg_atual_adm["preco_mensal"])
                in_l_mensal = st.text_input("Link Checkout Mensal (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_mensal"], placeholder="https://pay.kiwify.com.br/...")
            with c_adm2:
                st.markdown("**🔥 2. Plano App Anual (Lançamento)**")
                in_p_anual_de = st.text_input("Preço Original Riscado (De):", value=cfg_atual_adm["preco_anual_de"])
                in_p_anual_por = st.text_input("Preço Oferta Anual (Por):", value=cfg_atual_adm["preco_anual_por"])
                in_parc_anual = st.text_input("Texto Parcelamento Anual:", value=cfg_atual_adm["parcela_anual"])
                in_l_anual = st.text_input("Link Checkout Anual (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_anual"], placeholder="https://pay.kiwify.com.br/...")
            with c_adm3:
                st.markdown("**👑 3. Plano VIP (App + Consultoria & IRPF)**")
                in_p_vip_de = st.text_input("Preço Original VIP Riscado (De):", value=cfg_atual_adm["preco_vip_de"])
                in_p_vip_por = st.text_input("Preço Oferta VIP (Por):", value=cfg_atual_adm["preco_vip_por"])
                in_parc_vip = st.text_input("Texto Parcelamento VIP:", value=cfg_atual_adm["parcela_vip"])
                in_l_vip = st.text_input("Link Checkout VIP (Kiwify/Hotmart):", value=cfg_atual_adm["link_checkout_vip"], placeholder="https://pay.kiwify.com.br/...")

            in_wpp_com = st.text_input(
                "📲 Seu WhatsApp Comercial com DDD (usado no botão de dúvidas e nos planos sem link externo):",
                value=cfg_atual_adm["whatsapp_comercial"],
                placeholder="Ex: 5562999999999"
            )
            if st.form_submit_button("💾 SALVAR CONFIGURAÇÕES COMERCIAIS & LINKS DE VENDA", use_container_width=True):
                _db_cfg_adm.salvar_config_comercial({
                    "preco_mensal": in_p_mensal,
                    "preco_anual_de": in_p_anual_de,
                    "preco_anual_por": in_p_anual_por,
                    "parcela_anual": in_parc_anual,
                    "preco_vip_de": in_p_vip_de,
                    "preco_vip_por": in_p_vip_por,
                    "parcela_vip": in_parc_vip,
                    "whatsapp_comercial": in_wpp_com,
                    "link_checkout_mensal": in_l_mensal,
                    "link_checkout_anual": in_l_anual,
                    "link_checkout_vip": in_l_vip,
                })
                st.success("✅ Preços e links de pagamento atualizados com sucesso na Vitrine de Planos!")
                st.rerun()

    st.markdown("---")
    st.markdown("#### 📜 Central de Termos Piloto Assinados, Acessos & Envio Automático por E-mail")

    # Se o usuário logado assinou o termo, exibe o botão da própria cópia em PDF
    minha_assinatura = obter_assinatura_usuario(user_id)
    if minha_assinatura:
        col_ma1, col_ma2 = st.columns([2.2, 1.0], vertical_alignment="center")
        with col_ma1:
            st.success(
                f"✅ **Seu Termo Piloto está assinado eletronicamente!** "
                f"Protocolo: `{minha_assinatura['protocolo']}` • Assinado em: `{minha_assinatura['assinado_em']}`"
            )
        with col_ma2:
            st.download_button(
                label="📥 Baixar Meu Termo Assinado (PDF)",
                data=minha_assinatura["pdf_blob"],
                file_name=f"Termo_Piloto_EconomyContY_{minha_assinatura['usuario']}_{minha_assinatura['protocolo']}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="btn_dl_meu_termo_cfg"
            )

    tab_t_status, tab_t_novo, tab_t_smtp = st.tabs([
        "📋 Status & PDFs Assinados",
        "➕ Criar Acesso Participante Piloto",
        "📧 Configurar E-mail Automático (Receber PDFs)"
    ])

    with tab_t_status:
        usuarios_pil = listar_usuarios_cadastrados()
        assinaturas_all = listar_assinaturas_termo()
        mapa_assin_uid = {a["user_id"]: a for a in assinaturas_all}

        participantes_piloto = [u for u in usuarios_pil if u["usuario"] not in ("demo", "emanuela")]
        qtd_ass = sum(1 for u in participantes_piloto if u["termo_piloto_assinado"] == 1 or u["id"] in mapa_assin_uid)
        qtd_pend_t = len(participantes_piloto) - qtd_ass

        kt1, kt2, kt3 = st.columns(3)
        kt1.metric("👥 Participantes Piloto Cadastrados", f"{len(participantes_piloto)} / 10")
        kt2.metric("✅ Termos Assinados", f"{qtd_ass}")
        kt3.metric("⏳ Aguardando Assinatura", f"{qtd_pend_t}")

        if not participantes_piloto:
            st.info("Nenhum participante piloto cadastrado ainda.")
        else:
            st.caption("Assim que cada participante entra no aplicativo e assina, o **PDF oficial assinado** aparece aqui para download imediato e é enviado automaticamente para o seu e-mail.")
            cfg_smtp_now = _db_cfg_adm.obter_config_comercial()
            st_sec_cfg = None
            try:
                st_sec_cfg = st.secrets
            except Exception:
                st_sec_cfg = None
            smtp_cfg_now = termo_piloto.obter_credenciais_smtp_termos(cfg_banco=cfg_smtp_now, st_secrets=st_sec_cfg)

            for u_p in participantes_piloto:
                ass_u = mapa_assin_uid.get(u_p["id"])
                c_tp1, c_tp2, c_tp3 = st.columns([2.4, 1.0, 1.0], vertical_alignment="center")
                with c_tp1:
                    if ass_u:
                        grav_tag = "🎥 Gravação: SIM" if ass_u["autoriza_gravacao"] else "🎥 Gravação: NÃO"
                        em_tag = "📧 Enviado ao e-mail" if ass_u["email_enviado"] else "📁 Salvo no painel"
                        st.markdown(f"""
                        <div style="background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.35); border-left: 4px solid #10B981; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px;">
                            <div style="font-weight: 800; color: #FFFFFF; font-size: 0.94rem;">✅ {ass_u['nome_assinante']} <span style="color:#94A3B8; font-weight:500;">(@{u_p['usuario']})</span></div>
                            <div style="font-size: 0.78rem; color: #CBD5E1; margin-top: 2px;">
                                CPF: <b>{ass_u['cpf']}</b> • Assinado em: <b>{ass_u['assinado_em']}</b> • {grav_tag} • {em_tag} • Protocolo: <code>{ass_u['protocolo']}</code>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="background: rgba(245,158,11,0.10); border: 1px solid rgba(245,158,11,0.35); border-left: 4px solid #F59E0B; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px;">
                            <div style="font-weight: 800; color: #FFFFFF; font-size: 0.94rem;">⏳ {u_p['nome']} <span style="color:#FFDE7A; font-weight:600;">(Usuário: {u_p['usuario']})</span></div>
                            <div style="font-size: 0.78rem; color: #CBD5E1; margin-top: 2px;">
                                Aguardando 1º acesso para assinatura eletrônica do Termo Piloto dentro do app.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                with c_tp2:
                    if ass_u:
                        st.download_button(
                            label="📥 Baixar PDF",
                            data=ass_u["pdf_blob"],
                            file_name=f"Termo_Piloto_{u_p['usuario']}_{ass_u['protocolo']}.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                            key=f"dl_pdf_adm_{ass_u['id']}"
                        )
                    else:
                        st.caption("Senha inicial: `piloto2026`")
                        with st.popover("🔑 Resetar Senha", use_container_width=True):
                            nova_s_adm = st.text_input("Nova senha:", value="piloto2026", key=f"adm_rst_s_{u_p['id']}")
                            if st.button("Confirmar Reset", type="primary", use_container_width=True, key=f"btn_adm_rst_{u_p['id']}"):
                                ok_ar, msg_ar = admin_resetar_senha_usuario(u_p["id"], nova_s_adm)
                                if ok_ar:
                                    st.success(msg_ar)
                                else:
                                    st.error(msg_ar)
                with c_tp3:
                    if ass_u:
                        if st.button("📧 Enviar p/ E-mail", key=f"btn_reenv_pdf_{ass_u['id']}", use_container_width=True):
                            ok_re, msg_re = termo_piloto.enviar_termo_assinado_email(
                                pdf_bytes=ass_u["pdf_blob"],
                                nome_assinante=ass_u["nome_assinante"],
                                usuario=ass_u["usuario"],
                                cpf=ass_u["cpf"],
                                email_participante=ass_u["email_participante"],
                                autoriza_gravacao=ass_u["autoriza_gravacao"],
                                protocolo=ass_u["protocolo"],
                                hash_sha256=ass_u["hash_sha256"],
                                assinado_em_str=ass_u["assinado_em"],
                                smtp_cfg=smtp_cfg_now,
                            )
                            atualizar_status_email_termo(ass_u["id"], ok_re, msg_re)
                            if ok_re:
                                st.success(msg_re)
                            else:
                                st.warning(msg_re)
                    else:
                        with st.popover("📲 Convite WhatsApp", use_container_width=True):
                            st.code(
                                f"Olá, {u_p['nome'].split()[0]}! 👑\n\n"
                                f"Para facilitar (sem precisar usar o GOV.BR!), já liberei seu acesso ao Teste Piloto do *EconomyContY* e coloquei o Termo de Participação para você assinar direto dentro do aplicativo em 10 segundos:\n\n"
                                f"🔗 *Link:* https://economyconty.streamlit.app\n"
                                f"👤 *Usuário:* `{u_p['usuario']}`\n"
                                f"🔑 *Senha inicial:* `piloto2026`\n\n"
                                f"Assim que entrar, vai aparecer o Termo na tela — é só confirmar seu nome e CPF e clicar em *Assinar Eletronicamente* para liberar o app! Qualquer dúvida, me chama aqui. 💛\n"
                                f"— *Emanuela Freires • EconomyContY*",
                                language="markdown"
                            )

    with tab_t_novo:
        st.caption("Crie rapidamente o acesso de mais participantes do Teste Piloto (até 10 participantes). No 1º login, o Termo de Participação e Uso aparecerá automaticamente para assinatura eletrônica.")
        with st.form("form_criar_participante_piloto", clear_on_submit=True):
            cn1, cn2 = st.columns(2)
            with cn1:
                pil_nome = st.text_input("Nome Completo do Participante *", placeholder="Ex: Maria Clara Souza")
                pil_user = st.text_input("Usuário de Login (sem espaços) *", placeholder="Ex: maria.souza")
            with cn2:
                pil_email = st.text_input("E-mail do Participante (Opcional)", placeholder="Ex: maria@email.com")
                pil_senha = st.text_input("Senha Inicial *", value="piloto2026")
            if st.form_submit_button("➕ CRIAR ACESSO DE TESTE PILOTO", use_container_width=True):
                if not pil_nome.strip() or not pil_user.strip() or not pil_senha.strip():
                    st.warning("⚠️ Preencha Nome Completo, Usuário e Senha Inicial.")
                else:
                    ok_pil, msg_pil, _ = cadastrar_participante_piloto(pil_user, pil_nome, pil_senha, pil_email)
                    if ok_pil:
                        st.success(msg_pil)
                        st.rerun()
                    else:
                        st.error(msg_pil)

    with tab_t_smtp:
        st.caption("Configure abaixo para receber automaticamente no seu e-mail o **PDF oficial assinado** no exato momento em que cada participante assinar o termo dentro do aplicativo.")
        cfg_smtp_ed = _db_cfg_adm.obter_config_comercial()
        with st.form("form_config_smtp_termos"):
            cs1, cs2 = st.columns(2)
            with cs1:
                in_email_dest = st.text_input(
                    "📥 Seu E-mail que receberá os PDFs Assinados *",
                    value=cfg_smtp_ed.get("email_destino_termos", "emanuela.freimed@gmail.com"),
                    placeholder="emanuela.freimed@gmail.com"
                )
                in_smtp_rem = st.text_input(
                    "📤 E-mail Remetente SMTP (Ex: seu Gmail)",
                    value=cfg_smtp_ed.get("smtp_remetente", "emanuela.freimed@gmail.com"),
                    placeholder="emanuela.freimed@gmail.com"
                )
                in_smtp_pass = st.text_input(
                    "🔑 Senha de App (16 dígitos do Google / Outlook)",
                    value=cfg_smtp_ed.get("smtp_senha_app", ""),
                    type="password",
                    help="No Gmail: Conta Google -> Segurança -> Verificação em 2 etapas -> Senhas de app (gera uma senha de 16 letras segura só para o app)."
                )
            with cs2:
                in_smtp_srv = st.text_input(
                    "🌐 Servidor SMTP",
                    value=cfg_smtp_ed.get("smtp_servidor", "smtp.gmail.com"),
                    help="Gmail: smtp.gmail.com (porta 587) | Outlook/Hotmail: smtp-mail.outlook.com (porta 587)"
                )
                in_smtp_port = st.text_input(
                    "🔌 Porta SMTP",
                    value=cfg_smtp_ed.get("smtp_porta", "587")
                )
            c_sm_b1, c_sm_b2 = st.columns(2)
            with c_sm_b1:
                salvar_smtp_btn = st.form_submit_button("💾 Salvar Configuração de E-mail Automático", use_container_width=True)
            with c_sm_b2:
                testar_smtp_btn = st.form_submit_button("🧪 Salvar e Enviar PDF de Teste Agora", use_container_width=True)

            if salvar_smtp_btn or testar_smtp_btn:
                _db_cfg_adm.salvar_config_comercial({
                    "email_destino_termos": in_email_dest,
                    "smtp_remetente": in_smtp_rem,
                    "smtp_senha_app": in_smtp_pass,
                    "smtp_servidor": in_smtp_srv,
                    "smtp_porta": in_smtp_port,
                })
                if testar_smtp_btn:
                    pdf_teste = termo_piloto.gerar_pdf_termo_assinado(
                        nome_assinante="Teste de Envio Automático — EconomyContY",
                        usuario="teste.piloto",
                        cpf="000.000.000-00",
                        email_participante="",
                        autoriza_gravacao=True,
                        base_dir=os.path.dirname(os.path.abspath(__file__)),
                    )
                    ok_tst, msg_tst = termo_piloto.enviar_termo_assinado_email(
                        pdf_bytes=pdf_teste,
                        nome_assinante="Teste de Envio Automático — EconomyContY",
                        usuario="teste.piloto",
                        cpf="000.000.000-00",
                        email_participante="",
                        autoriza_gravacao=True,
                        protocolo="EC-TESTE-OK",
                        hash_sha256="TESTE-DE-VERIFICACAO-SMTP-ECONOMYCONTY",
                        assinado_em_str=datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                        smtp_cfg={
                            "email_destino": in_email_dest,
                            "smtp_email": in_smtp_rem,
                            "smtp_senha": in_smtp_pass,
                            "smtp_servidor": in_smtp_srv,
                            "smtp_porta": int(in_smtp_port or 587),
                        }
                    )
                    if ok_tst:
                        st.success(msg_tst)
                    else:
                        st.error(msg_tst)
                else:
                    st.success("✅ Configuração de e-mail automático salva com sucesso!")

    st.markdown("---")
    st.markdown("#### 🛡️ Segurança de Dados (LGPD) & Termo de Aceite do Programa de Testes")
    st.markdown("""
        <div style='background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 10px; padding: 12px 16px; margin-bottom: 12px; font-size: 0.86rem; color: #E2EEF0;'>
            ✅ <b>Status de Conformidade:</b> Termo de Uso, Privacidade de Dados (LGPD — Lei nº 13.709/2018) e Regras de Teste Beta aceitos e ativos para esta conta. Seus dados são isolados por <code>user_id</code> e protegidos com hash criptográfico <code>SHA-256 + Salt</code>.
        </div>
    """, unsafe_allow_html=True)
    with st.expander("📜 Visualizar Termo Completo de Aceite, Privacidade (LGPD) e Regras de Teste", expanded=False):
        st.markdown(TERMO_ACEITE_LGPD_TEXTO)

    st.markdown("---")
    st.markdown("#### ✉️ Central de E-mails & Convites Personalizados por Usuário")
    st.caption("Selecione qualquer usuário cadastrado na plataforma (ou digite um novo convidado) para gerar o **E-mail HTML Oficial na paleta da marca** e a **mensagem de WhatsApp** personalizados com o nome, login e e-mail exclusivos dele.")

    usuarios_lista = listar_usuarios_cadastrados()
    opcoes_usr = {"✍️ Preencher Convidado Manualmente": None}
    for u in usuarios_lista:
        email_tag = f" ({u['email']})" if u['email'] else ""
        opcoes_usr[f"👤 {u['nome']} — @{u['usuario']}{email_tag}"] = u

    col_em1, col_em2 = st.columns([1.2, 1.8])
    with col_em1:
        escolha_u = st.selectbox("Selecionar Usuário Cadastrado:", list(opcoes_usr.keys()), key="sel_usr_email_pers")
        dados_u = opcoes_usr[escolha_u]

        val_nome_p = dados_u["nome"] if dados_u else ""
        val_login_p = dados_u["usuario"] if dados_u else ""
        val_email_p = dados_u["email"] if dados_u else ""
        val_senha_p = "123456" if (dados_u and dados_u["usuario"] == "demo") else "Definida no seu cadastro (SHA-256)"

        p_nome = st.text_input("Nome do Participante:", value=val_nome_p, placeholder="Ex: Carlos Mendes", key="em_p_nome")
        p_login = st.text_input("Usuário de Login (@):", value=val_login_p, placeholder="Ex: carlos.mendes", key="em_p_login")
        p_email = st.text_input("E-mail do Participante:", value=val_email_p, placeholder="Ex: carlos@empresa.com", key="em_p_email")
        p_link = st.text_input("Link Oficial do App:", value="https://economyconty.streamlit.app", key="em_p_link")
        p_senha_txt = st.text_input("Texto de Senha exibido no E-mail:", value=val_senha_p, key="em_p_senha")

        html_personalizado = gerar_html_email_boas_vindas(
            nome_participante=p_nome or "Participante Convidado",
            usuario_login=p_login or "demo",
            email_destino=p_email,
            link_app=p_link,
            senha_exibicao=p_senha_txt
        )
        txt_whats_personalizado = gerar_texto_whatsapp_boas_vindas(
            nome_participante=p_nome or "Participante Convidado",
            usuario_login=p_login or "demo",
            link_app=p_link,
            senha_exibicao=p_senha_txt
        )

        nome_arq_usr = (p_login.strip().lower() if p_login.strip() else "convidado").replace(" ", "_")
        st.download_button(
            label=f"📥 Baixar E-mail HTML de {(p_nome or 'Convidado').split()[0]} ({nome_arq_usr}.html)",
            data=html_personalizado.encode("utf-8"),
            file_name=f"email_boas_vindas_{nome_arq_usr}.html",
            mime="text/html",
            use_container_width=True,
            key="btn_dl_html_pers"
        )

        with st.expander("📲 Copiar Convite Personalizado para WhatsApp", expanded=False):
            st.code(txt_whats_personalizado, language="markdown")

        with st.expander("🚀 Enviar Direto por E-mail (SMTP Gmail / Outlook)", expanded=False):
            st.caption("Envie o e-mail HTML diretamente daqui usando sua conta Gmail/Outlook (use uma 'Senha de App' do Google).")
            smtp_rem = st.text_input("Seu E-mail Remetente:", placeholder="seuemail@gmail.com", key="smtp_rem_in")
            smtp_pass = st.text_input("Senha de App (16 caracteres):", type="password", key="smtp_pass_in")
            smtp_srv = st.text_input("Servidor SMTP:", value="smtp.gmail.com", key="smtp_srv_in")
            if st.button("📨 DISPARAR E-MAIL PERSONALIZADO AGORA", use_container_width=True, key="btn_send_smtp_pers"):
                with st.spinner(f"Enviando e-mail personalizado para {p_email}..."):
                    ok_env, msg_env = enviar_email_boas_vindas_smtp(
                        destinatario_email=p_email,
                        nome_participante=p_nome or "Participante",
                        usuario_login=p_login or "demo",
                        link_app=p_link,
                        smtp_email=smtp_rem,
                        smtp_senha_app=smtp_pass,
                        smtp_servidor=smtp_srv,
                        senha_exibicao=p_senha_txt
                    )
                    if ok_env:
                        st.success(msg_env)
                    else:
                        st.error(msg_env)

    with col_em2:
        st.markdown(f"**🖼️ Pré-visualização ao Vivo do E-mail de `{(p_nome or 'Participante Convidado')}`:**")
        import streamlit.components.v1 as components
        components.html(html_personalizado, height=680, scrolling=True)
