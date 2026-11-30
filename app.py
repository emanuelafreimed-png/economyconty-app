import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os

from auth import (
    init_auth_db, verificar_credenciais, cadastrar_usuario, alterar_senha,
    TERMO_ACEITE_LGPD_TEXTO, listar_usuarios_cadastrados,
    gerar_html_email_boas_vindas, gerar_texto_whatsapp_boas_vindas,
    enviar_email_boas_vindas_smtp
)
from database import (
    init_db, adicionar_lancamento, excluir_lancamento, 
    carregar_lancamentos, obter_resumo_kpis, processar_e_importar_csv,
    SUBCATEGORIAS_DESPESAS, SUBCATEGORIAS_RECEITAS, TODAS_SUBCATEGORIAS,
    MAPA_SUBCATEGORIA_503020, inferir_subcategoria_icone,
    ICONES_SONHOS, listar_sonhos, criar_sonho, aportar_sonho, excluir_sonho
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
        
        tab_login, tab_cadastro = st.tabs(["🔐 Entrar na Conta", "✨ Criar Nova Conta"])
        
        with tab_login:
            identificador = st.text_input("Usuário ou E-mail", key="login_user", placeholder="ex: demo ou seu@email.com")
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

            <div class="notranslate" translate="no" style="background: rgba(8, 38, 46, 0.85); border: 1.5px solid rgba(212, 175, 55, 0.4); border-radius: 10px; padding: 12px 16px; font-size: 0.82rem; color: #E5EEF0; text-align: center; box-shadow: 0 4px 18px rgba(0,0,0,0.35);">
                👑 <b style="color: #ECC86A;">Conta de Demonstração Rápida:</b><br>
                <div style="margin-top: 5px;">
                    Usuário: <code style="color: #041418; background: #ECC86A; padding: 2px 7px; border-radius: 5px; font-weight: 800; font-size: 0.85rem;">demo</code> &nbsp;|&nbsp; Senha: <code style="color: #041418; background: #ECC86A; padding: 2px 7px; border-radius: 5px; font-weight: 800; font-size: 0.85rem;">123456</code>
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
                        
    st.stop()

# ==============================================================================
# ÁREA LOGADA DO USUÁRIO
# ==============================================================================
user_id = st.session_state.user_id
nome_usuario = st.session_state.nome_usuario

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
cols_top_nav = st.columns([1.15, 0.95, 1.0, 1.1, 1.0, 1.05, 1.0, 0.95, 0.85])
ATALHOS_TOPO = [
    ("✍️ 3 Caixinhas", "✍️ Lançamentos"),
    ("🪙 Painel", "🏠 Painel Principal"),
    ("💰 Extrato", "📊 Extrato e Alertas"),
    ("📝 Lembretes", "📝 Lembretes & Anotações"),
    ("🔄 Faturas", "💳 Faturas de Cartão"),
    ("📊 Patrimônio", "💼 Meu Patrimônio"),
    ("🎯 Sonhos", "🎯 Sonhos & Caixinhas"),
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
