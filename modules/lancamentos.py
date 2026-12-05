from dateutil.relativedelta import relativedelta
import streamlit as st
import pandas as pd
import uuid
from datetime import datetime, date
import database
from ai_scanner import extrair_dados_recibo_ia
from utils import render_footer_economyconty
import io

def render_lancamentos(user_id, nome_usuario="", manu_face_b64=""):
    def listar_lancamentos():
        return database.listar_lancamentos(user_id)
    def inserir_lancamento(tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", protocolo=None, data_pagamento=None, tributavel=0, dedutivel=0, subcategoria=None, **kwargs):
        return database.inserir_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, protocolo=protocolo, data_pagamento=data_pagamento, tributavel=tributavel, dedutivel=dedutivel, subcategoria=subcategoria, **kwargs)
    def adicionar_lancamento(tipo, descricao, valor, data_vencimento, categoria="Geral", conta="Conta Principal", status="Realizado", dedutivel=0, tributavel=0, origem="Manual", protocolo=None, data_pagamento=None, subcategoria=None, **kwargs):
        return database.adicionar_lancamento(user_id, tipo, descricao, valor, data_vencimento, categoria=categoria, conta=conta, status=status, dedutivel=dedutivel, tributavel=tributavel, origem=origem, protocolo=protocolo, data_pagamento=data_pagamento, subcategoria=subcategoria, **kwargs)
    SUBCATEGORIAS_DESPESAS = database.SUBCATEGORIAS_DESPESAS
    SUBCATEGORIAS_RECEITAS = database.SUBCATEGORIAS_RECEITAS
    MAPA_SUBCATEGORIA_503020 = database.MAPA_SUBCATEGORIA_503020
    inferir_subcategoria_icone = database.inferir_subcategoria_icone

    st.markdown('''
    <div style="margin-bottom: 0.9rem; padding-bottom: 0.8rem; border-bottom: 1px solid rgba(212, 175, 55, 0.2);">
        <h1 style="margin: 0; font-size: 2rem; font-weight: 800; background: linear-gradient(90deg, #F9FAFB, #D4AF37); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            ✍️ Lançamentos Financeiros & As 3 Caixinhas (50/30/20)
        </h1>
        <p style="margin: 4px 0 0 0; color: #E2EEF0; font-size: 0.95rem; font-weight: 500;">Clique em um ícone das 3 Caixinhas para lançar em segundos, leia cupons com IA ou importe seu extrato</p>
    </div>
    ''', unsafe_allow_html=True)

    with st.expander("📖 Como utilizar o App? (Resumo rápido de cada aba — clique para abrir)", expanded=False):
        st.markdown("""
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; font-size: 0.82rem; color: #E2EEF0;">
            <div style="background:rgba(16,185,129,0.12); border-left:4px solid #10B981; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">1️⃣ ✍️ 3 Caixinhas (Esta Aba):</b> Clique em <b>DESPESAS</b> ou <b>RENDA</b>, escolha o <b>ícone circular colorido</b> dentro da Caixinha (50%, 30% ou 20%), digite o valor e salve!
            </div>
            <div style="background:rgba(212,175,55,0.12); border-left:4px solid #D4AF37; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">2️⃣ 🪙 Painel & Gráficos:</b> Veja seu saldo, defina o <b>🏦 Saldo Inicial</b> do ano, acompanhe o Termômetro 50/30/20 e clique nas barras dos gráficos para editar itens.
            </div>
            <div style="background:rgba(56,189,248,0.12); border-left:4px solid #38BDF8; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">3️⃣ 💰 Contas & Extrato:</b> Filtre seus lançamentos por período ou banco e dê 2 cliques na tabela editável para mudar categorias ou dar baixa.
            </div>
            <div style="background:rgba(245,158,11,0.12); border-left:4px solid #F59E0B; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">4️⃣ 📝 Lembretes & Anotações:</b> Anote contas e o <b>Dia de Vencimento (1 a 31)</b> + use o Caderno Livre para nunca esquecer nenhum pagamento (não altera o saldo).
            </div>
            <div style="background:rgba(236,72,153,0.12); border-left:4px solid #EC4899; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">5️⃣ 🔄 Faturas de Cartão:</b> Importe faturas em Excel (Itaú/Nubank) ou PDF (Santander) e descubra o melhor dia de compra do seu cartão.
            </div>
            <div style="background:rgba(139,92,246,0.12); border-left:4px solid #8B5CF6; padding:10px 12px; border-radius:8px;">
                <b style="color:#FFFFFF;">6️⃣ 📊 Patrimônio & 🎯 Sonhos:</b> Registre seus investimentos/saldos bancários e crie Caixinhas de Sonhos para acompanhar quantos % faltam para sua meta!
            </div>
        </div>
        """, unsafe_allow_html=True)

    tab_manual, tab_ia, tab_csv = st.tabs([
        "📦 As 3 Caixinhas (50/30/20) & Categorias",
        "📸 Scanner de Cupom com IA",
        "📂 Importar via CSV / Extrato"
    ])

    with tab_ia:
        manu_scanner_face = f'<img src="data:image/png;base64,{manu_face_b64}" style="width: 50px; height: 50px; border-radius: 50%; border: 2px solid #C2A35C; object-fit: cover; box-shadow: 0 0 8px rgba(194,163,92,0.35);" />' if manu_face_b64 else ''
        st.markdown(f'''
            <div style='background: linear-gradient(135deg, rgba(25, 48, 53, 0.85) 0%, rgba(14, 54, 70, 0.9) 100%); border: 1px solid rgba(194, 163, 92, 0.3); border-left: 4px solid #C2A35C; padding: 12px 18px; border-radius: 12px; margin-bottom: 20px; display: flex; align-items: center; gap: 14px;'>
                {manu_scanner_face}
                <div>
                    <div style="font-weight: 700; color: #F9F8F4; font-size: 0.95rem;">📸 Scanner Inteligente da Manu</div>
                    <div style="color: #F9F8F4; font-size: 0.84rem; margin-top: 2px;">
                        Aponte a câmera do seu celular para o cupom ou envie uma foto. A <b>Manu</b> lerá o valor, data, estabelecimento e sugerirá a categoria para você revisar e salvar!
                    </div>
                </div>
            </div>
        ''', unsafe_allow_html=True)
        
        # Configuração da Chave Gemini AI
        chave_gemini = st.session_state.get("gemini_api_key", "")
        if not chave_gemini:
            try:
                if "GEMINI_API_KEY" in st.secrets:
                    chave_gemini = str(st.secrets["GEMINI_API_KEY"]).strip()
            except Exception:
                pass
        if not chave_gemini:
            import os
            chave_gemini = os.environ.get("GEMINI_API_KEY", "")

        with st.expander("🔑 Chave de Inteligência Artificial da Manu (Google Gemini)", expanded=not bool(chave_gemini)):
            st.markdown("""
            Para que a Manu leia **o valor exato, data, local e itens** de qualquer foto de cupom fiscal, utilize a visão computacional do Google Gemini.
            * Obtenha sua chave gratuita em: **[Google AI Studio](https://aistudio.google.com/app/apikey)** *(gratuito e sem cartão)*.
            """)
            nova_key = st.text_input("Cole sua chave Gemini API aqui:", value=chave_gemini, type="password", key="input_gemini_key", placeholder="AIzaSy...")
            if nova_key and nova_key.strip() != chave_gemini:
                st.session_state.gemini_api_key = nova_key.strip()
                chave_gemini = nova_key.strip()
                st.success("Chave de IA ativada com sucesso!")

        origem_foto = st.radio(
            "Como deseja enviar o cupom?", 
            ["📁 Escolher da Galeria ou Câmera (Recomendado)", "📷 Câmera ao Vivo no Navegador (Webcam)"], 
            horizontal=True, 
            key="origem_foto_scanner"
        )
        
        imagem_bytes = None
        if origem_foto == "📷 Câmera ao Vivo no Navegador (Webcam)":
            st.caption("ℹ️ *Se a câmera não abrir, verifique se a permissão foi concedida no navegador ou utilize a opção 'Galeria ou Câmera' que usa a câmera nativa do celular.*")
            foto_camera = st.camera_input("Aponte para o cupom ou nota fiscal", key="cam_cupom_ia")
            if foto_camera is not None:
                imagem_bytes = foto_camera.getvalue()
        else:
            st.caption("💡 *No celular, ao tocar no botão abaixo você pode fotografar diretamente com a câmera do smartphone ou selecionar uma foto já tirada.*")
            upload_foto = st.file_uploader("Selecione ou fotografe o recibo/cupom:", type=["jpg", "jpeg", "png"], key="upl_cupom_ia")
            if upload_foto is not None:
                imagem_bytes = upload_foto.getvalue()
                
        if "dados_ia_scanner" not in st.session_state:
            st.session_state.dados_ia_scanner = None
            
        if imagem_bytes is not None:
            col_preview, col_ia = st.columns([1, 1.4])
            with col_preview:
                st.image(imagem_bytes, caption="Cupom Capturado", use_container_width=True)
                if st.button("🔍 ANALISAR COM IA AGORA", use_container_width=True, key="btn_run_ia_scanner"):
                    with st.spinner("Inteligência Artificial analisando texto, valores e categorias..."):
                        resultado_ia = extrair_dados_recibo_ia(imagem_bytes, api_key=chave_gemini)
                        st.session_state.dados_ia_scanner = resultado_ia
                        if resultado_ia.get("sucesso"):
                            st.success("✅ Leitura concluída com sucesso! Confira e edite os campos ao lado.")
                        else:
                            st.warning(resultado_ia.get("mensagem", "Aviso da IA."))
                        
            with col_ia:
                if st.session_state.dados_ia_scanner:
                    d = st.session_state.dados_ia_scanner
                    badge_color = "#10B981" if d.get("sucesso") else "#F59E0B"
                    st.markdown(f'''
                        <div style='background: rgba(16, 185, 129, 0.1); border: 1px solid {badge_color}; border-radius: 8px; padding: 10px 14px; margin-bottom: 15px; font-size: 0.85rem; color: {badge_color};'>
                            ✨ <b>Identificado pela IA:</b> {d.get('origem_ia', 'Leitor Visual')}
                        </div>
                    ''', unsafe_allow_html=True)
                    
                    st.markdown("#### ✍️ Revise e Ajuste as Informações:")
                    with st.form("form_ia_editavel"):
                        ed_desc = st.text_input("Estabelecimento / Descrição", value=d.get("estabelecimento", ""))
                        col_e1, col_e2 = st.columns(2)
                        with col_e1:
                            ed_valor = st.number_input("Valor Total (R$)", value=float(d.get("valor_total", 0.0)), step=1.0, format="%.2f")
                        with col_e2:
                            data_padrao = date.today()
                            try:
                                data_padrao = datetime.strptime(d.get("data", ""), "%Y-%m-%d").date()
                            except Exception:
                                pass
                            ed_data = st.date_input("Data da Emissão", value=data_padrao)
                            
                        sub_ia_sug = inferir_subcategoria_icone(d.get("estabelecimento", "") + " " + d.get("categoria_sugerida", ""), "Despesa")
                        idx_cat = SUBCATEGORIAS_DESPESAS.index(sub_ia_sug) if sub_ia_sug in SUBCATEGORIAS_DESPESAS else 0
                        
                        col_e3, col_e4 = st.columns(2)
                        with col_e3:
                            ed_cat = st.selectbox("Categoria com Ícone (Sugerida pela IA)", SUBCATEGORIAS_DESPESAS, index=idx_cat)
                        with col_e4:
                            ed_conta = st.selectbox("Conta / Meio de Pagamento", ["Cartão de Crédito", "Conta Corrente Principal", "Carteira / Dinheiro Vivo", "Poupança"])
                            
                        ed_itens = st.text_input("Itens Identificados (Opcional)", value=d.get("itens_detectados", ""))
                        
                        salvar_ia = st.form_submit_button("💾 CONFIRMAR E REGISTRAR DESPESA", use_container_width=True)
                        if salvar_ia:
                            if not ed_desc or ed_valor <= 0:
                                st.warning("Informe uma descrição válida e um valor maior que zero.")
                            else:
                                desc_final = f"{ed_desc} ({ed_itens})" if ed_itens else ed_desc
                                cat_503020_ia = MAPA_SUBCATEGORIA_503020.get(ed_cat, "Desejo (30%)")
                                ded_ia = 1 if ed_cat in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"] else 0
                                adicionar_lancamento(
                                    tipo="Despesa",
                                    descricao=desc_final,
                                    valor=ed_valor,
                                    data_vencimento=ed_data.strftime("%Y-%m-%d"),
                                    categoria=cat_503020_ia,
                                    subcategoria=ed_cat,
                                    conta=ed_conta,
                                    dedutivel=ded_ia,
                                    origem="Scanner IA"
                                )
                                st.session_state.dados_ia_scanner = None
                                st.success(f"✅ Despesa de R$ {ed_valor:,.2f} em '{ed_desc}' ({ed_cat}) registrada com sucesso!")
                                st.rerun()
                else:
                    st.info("👆 Tire uma foto do seu cupom fiscal ou selecione da galeria e clique em **ANALISAR COM IA AGORA** para preencher automaticamente.")

    with tab_manual:
        import os
        import base64

        def _carregar_b64_asset(nome_arq):
            for pasta_cand in ["assets", os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")]:
                caminho = os.path.join(pasta_cand, nome_arq)
                if os.path.exists(caminho):
                    with open(caminho, "rb") as f_a:
                        return base64.b64encode(f_a.read()).decode("utf-8")
            return ""

        img_capa_b64 = _carregar_b64_asset("regra_3_caixinhas_capa.jpg")
        img_cx1_b64 = _carregar_b64_asset("caixinha_1_50_essencial.jpg")
        img_cx2_b64 = _carregar_b64_asset("caixinha_2_30_estilo.jpg")
        img_cx3_b64 = _carregar_b64_asset("caixinha_3_20_futuro.jpg")

        # Estado da seleção interativa nas 3 Caixinhas
        if "cx_aba_natureza" not in st.session_state:
            st.session_state["cx_aba_natureza"] = "DESPESAS"
        if "cx_selecionada_503020" not in st.session_state:
            st.session_state["cx_selecionada_503020"] = "Necessidade (50%)"
        if "cx_subcat_selecionada" not in st.session_state:
            st.session_state["cx_subcat_selecionada"] = "🏠 Moradia & Contas"
        if "cx_rotulo_curto" not in st.session_state:
            st.session_state["cx_rotulo_curto"] = "Casa & Luz"

        # Abas superiores estilo App de Mercado: DESPESAS | RENDA
        col_ab_d, col_ab_r, col_ab_guia = st.columns([1.2, 1.2, 1.6], vertical_alignment="center")
        with col_ab_d:
            if st.button(
                "📤 DESPESAS (As 3 Caixinhas: 50% • 30% • 20%)",
                key="btn_tab_cx_despesas",
                use_container_width=True,
                type="primary" if st.session_state["cx_aba_natureza"] == "DESPESAS" else "secondary"
            ):
                st.session_state["cx_aba_natureza"] = "DESPESAS"
                if st.session_state["cx_subcat_selecionada"] not in SUBCATEGORIAS_DESPESAS:
                    st.session_state["cx_selecionada_503020"] = "Necessidade (50%)"
                    st.session_state["cx_subcat_selecionada"] = "🏠 Moradia & Contas"
                    st.session_state["cx_rotulo_curto"] = "Casa & Luz"
                st.rerun()
        with col_ab_r:
            if st.button(
                "📥 RENDA (Salário, Benefícios & Entradas)",
                key="btn_tab_cx_renda",
                use_container_width=True,
                type="primary" if st.session_state["cx_aba_natureza"] == "RENDA" else "secondary"
            ):
                st.session_state["cx_aba_natureza"] = "RENDA"
                if st.session_state["cx_subcat_selecionada"] not in SUBCATEGORIAS_RECEITAS:
                    st.session_state["cx_selecionada_503020"] = "Renda (Não se aplica)"
                    st.session_state["cx_subcat_selecionada"] = "💼 Salário / Pró-Labore"
                    st.session_state["cx_rotulo_curto"] = "Salário / Pró-Labore"
                st.rerun()
        with col_ab_guia:
            with st.popover("✨ Guia Visual: A Regra das 3 Caixinhas (Manu)", use_container_width=True):
                st.markdown("##### 📦 Método 50 / 30 / 20 — Organize sua Vida Financeira")
                g_c1, g_c2 = st.columns(2)
                if img_capa_b64:
                    g_c1.image(f"data:image/jpeg;base64,{img_capa_b64}", use_container_width=True)
                if img_cx1_b64:
                    g_c2.image(f"data:image/jpeg;base64,{img_cx1_b64}", use_container_width=True)
                g_c3, g_c4 = st.columns(2)
                if img_cx2_b64:
                    g_c3.image(f"data:image/jpeg;base64,{img_cx2_b64}", use_container_width=True)
                if img_cx3_b64:
                    g_c4.image(f"data:image/jpeg;base64,{img_cx3_b64}", use_container_width=True)

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # Definição das 3 Caixinhas com os ícones circulares coloridos inspirados na referência
        CAIXINHA_1_ITENS = [
            {"id": "casa", "nome": "Casa & Luz", "icone": "🏠", "cor": "#F97316", "sub": "🏠 Moradia & Contas", "ex": "Aluguel, Luz, Água, Internet"},
            {"id": "mercado", "nome": "Compras de Mercado", "icone": "🛒", "cor": "#22C55E", "sub": "🛒 Supermercado & Feira", "ex": "Supermercado, Feira, Padaria"},
            {"id": "saude", "nome": "Saúde", "icone": "❤️", "cor": "#EF4444", "sub": "💊 Saúde & Farmácia", "ex": "Farmácia, Consultas, Exames"},
            {"id": "educacao", "nome": "Educação", "icone": "🎓", "cor": "#3B82F6", "sub": "🎓 Educação & Cursos", "ex": "Escola, Faculdade, Cursos"},
            {"id": "transporte", "nome": "Transporte", "icone": "🚌", "cor": "#2563EB", "sub": "🚗 Transporte & Combustível", "ex": "Combustível, Uber, Seguro"},
            {"id": "familia", "nome": "Família & Pets", "icone": "👨‍👩‍👧", "cor": "#F59E0B", "sub": "🐾 Pets", "ex": "Família, Cuidados, Pets"},
            {"id": "impostos", "nome": "Impostos & Contas", "icone": "🏛️", "cor": "#64748B", "sub": "🏛️ Impostos & Taxas", "ex": "IPTU, IPVA, Taxas, DARF"},
        ]

        CAIXINHA_2_ITENS = [
            {"id": "lazer", "nome": "Lazer & Hobbies", "icone": "🎉", "cor": "#14B8A6", "sub": "🎉 Lazer & Entretenimento", "ex": "Passeios, Cinema, Shows, Jogos"},
            {"id": "cafe", "nome": "Café & Delivery", "icone": "🍴", "cor": "#A855F7", "sub": "🍽️ Alimentação & Delivery", "ex": "Restaurantes, iFood, Café"},
            {"id": "presentes", "nome": "Presentes & Compras", "icone": "🎁", "cor": "#EC4899", "sub": "🛍️ Compras & Vestuário", "ex": "Presentes, Roupas, Lojas"},
            {"id": "exercicio", "nome": "Exercício & Beleza", "icone": "💪", "cor": "#EA580C", "sub": "💅 Beleza & Cuidados Pessoais", "ex": "Academia, Salão, Bem-Estar"},
            {"id": "assinaturas", "nome": "Assinaturas", "icone": "📱", "cor": "#6366F1", "sub": "📱 Assinaturas & Serviços", "ex": "Streaming, Apps, Clubes"},
            {"id": "viagens", "nome": "Viagens", "icone": "✈️", "cor": "#0EA5E9", "sub": "✈️ Viagens & Hospedagem", "ex": "Hotéis, Passagens, Férias"},
            {"id": "outros", "nome": "Outros", "icone": "❓", "cor": "#6B7280", "sub": "📋 Outros", "ex": "Gastos diversos do dia a dia"},
        ]

        CAIXINHA_3_ITENS = [
            {"id": "reserva", "nome": "Reserva de Emergência", "icone": "🛡️", "cor": "#10B981", "sub": "📈 Aportes & Patrimônio", "ex": "Reserva segura (Liquidez Diária)"},
            {"id": "invest", "nome": "Investimentos (Futuro)", "icone": "📈", "cor": "#8B5CF6", "sub": "📈 Aportes & Patrimônio", "ex": "CDB, Tesouro, FIIs, Ações"},
            {"id": "sonhos_cx", "nome": "Caixinhas de Sonhos", "icone": "🎯", "cor": "#EAB308", "sub": "📈 Aportes & Patrimônio", "ex": "Casa Própria, Carro, Viagem, TV"},
            {"id": "prev", "nome": "Previdência & Longo Prazo", "icone": "🌱", "cor": "#06B6D4", "sub": "📈 Aportes & Patrimônio", "ex": "Aposentadoria e Patrimônio"},
        ]

        RENDA_ITENS = [
            {"id": "salario", "nome": "Salário / Pró-Labore", "icone": "💼", "cor": "#10B981", "sub": "💼 Salário / Pró-Labore", "tipo_lanc": "Receita"},
            {"id": "inss", "nome": "Benefício / INSS", "icone": "🏛️", "cor": "#3B82F6", "sub": "🏛️ Benefício / INSS", "tipo_lanc": "Receita"},
            {"id": "rendimentos", "nome": "Rendimentos & Dividendos", "icone": "📈", "cor": "#EAB308", "sub": "📈 Rendimentos & Dividendos", "tipo_lanc": "Outras Receitas"},
            {"id": "resgate", "nome": "Resgate de Aplicação", "icone": "🔄", "cor": "#06B6D4", "sub": "🔄 Resgate de Aplicação", "tipo_lanc": "Resgate de Investimento"},
            {"id": "extra", "nome": "Renda Extra / Freelance", "icone": "💡", "cor": "#A855F7", "sub": "💡 Renda Extra / Freelance", "tipo_lanc": "Outras Receitas"},
            {"id": "estorno", "nome": "Estorno / Reembolso", "icone": "↩️", "cor": "#F97316", "sub": "↩️ Estorno / Reembolso", "tipo_lanc": "Outras Receitas"},
            {"id": "outras_ent", "nome": "Outras Entradas", "icone": "📋", "cor": "#64748B", "sub": "📋 Outras Entradas", "tipo_lanc": "Outras Receitas"},
        ]

        def _renderizar_grade_icones_caixinha(lista_itens, cat_503020_alvo, cols_por_linha=2):
            cols_g = st.columns(cols_por_linha)
            for idx_it, it in enumerate(lista_itens):
                with cols_g[idx_it % cols_por_linha]:
                    selecionado = (
                        st.session_state.get("cx_rotulo_curto") == it["nome"]
                        and st.session_state.get("cx_selecionada_503020") == cat_503020_alvo
                    )
                    borda_anel = "3px solid #FFDE7A" if selecionado else "2px solid rgba(255,255,255,0.22)"
                    sombra_anel = "0 0 16px rgba(255, 222, 122, 0.75)" if selecionado else "0 4px 10px rgba(0,0,0,0.35)"
                    bg_card_it = "rgba(255, 222, 122, 0.14)" if selecionado else "rgba(10, 25, 30, 0.45)"
                    st.markdown(f"""
                    <div class="notranslate" translate="no" style="background: {bg_card_it}; border: 1px solid {'#FFDE7A' if selecionado else 'rgba(255,255,255,0.08)'}; border-radius: 14px; padding: 10px 6px 6px 6px; text-align: center; margin-bottom: 4px;">
                        <div style="width: 54px; height: 54px; border-radius: 50%; background: {it['cor']}; border: {borda_anel}; box-shadow: {sombra_anel}; display: flex; align-items: center; justify-content: center; font-size: 1.55rem; margin: 0 auto 6px auto;">
                            {it['icone']}
                        </div>
                        <div style="font-size: 0.80rem; font-weight: 700; color: {'#FFDE7A' if selecionado else '#F9FAFB'}; line-height: 1.15; min-height: 28px; display: flex; align-items: center; justify-content: center;">
                            {it['nome']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(
                        "✅ Selecionado" if selecionado else f"Escolher",
                        key=f"btn_pick_cx_{cat_503020_alvo}_{it['id']}",
                        use_container_width=True,
                        type="primary" if selecionado else "secondary"
                    ):
                        st.session_state["cx_selecionada_503020"] = cat_503020_alvo
                        st.session_state["cx_subcat_selecionada"] = it["sub"]
                        st.session_state["cx_rotulo_curto"] = it["nome"]
                        if "tipo_lanc" in it:
                            st.session_state["cx_tipo_renda"] = it["tipo_lanc"]
                        st.rerun()

        if st.session_state["cx_aba_natureza"] == "DESPESAS":
            st.caption("👇 **Toque em qualquer ícone dentro das 3 Caixinhas (50% • 30% • 20%)** para selecionar a categoria e lançar sua despesa:")
            col_cx1, col_cx2, col_cx3 = st.columns(3)

            # --- CAIXINHA 1 (50%): O ESSENCIAL ---
            with col_cx1:
                thumb_cx1 = f'<img src="data:image/jpeg;base64,{img_cx1_b64}" style="width: 58px; height: 58px; border-radius: 12px; object-fit: cover; border: 2px solid #10B981; flex-shrink: 0;" />' if img_cx1_b64 else '<div style="font-size:2rem;">📦</div>'
                st.markdown(f"""
                <div class="notranslate" translate="no" style="background: linear-gradient(145deg, rgba(16, 185, 129, 0.18) 0%, rgba(10, 42, 38, 0.85) 100%); border: 2px solid #10B981; border-radius: 16px; padding: 14px 16px; margin-bottom: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.3);">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        {thumb_cx1}
                        <div>
                            <span style="background: #10B981; color: #041418; font-weight: 800; font-size: 0.74rem; padding: 2px 9px; border-radius: 12px; text-transform: uppercase;">Caixinha 1 • 50%</span>
                            <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 3px;">O Essencial</div>
                            <div style="font-size: 0.78rem; color: #D1FAE5; line-height: 1.25;">Paga as contas básicas (aluguel, mercado, luz, saúde).</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                _renderizar_grade_icones_caixinha(CAIXINHA_1_ITENS, "Necessidade (50%)", cols_por_linha=2)

            # --- CAIXINHA 2 (30%): ESTILO DE VIDA ---
            with col_cx2:
                thumb_cx2 = f'<img src="data:image/jpeg;base64,{img_cx2_b64}" style="width: 58px; height: 58px; border-radius: 12px; object-fit: cover; border: 2px solid #F97316; flex-shrink: 0;" />' if img_cx2_b64 else '<div style="font-size:2rem;">🎉</div>'
                st.markdown(f"""
                <div class="notranslate" translate="no" style="background: linear-gradient(145deg, rgba(249, 115, 22, 0.18) 0%, rgba(48, 26, 16, 0.85) 100%); border: 2px solid #F97316; border-radius: 16px; padding: 14px 16px; margin-bottom: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.3);">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        {thumb_cx2}
                        <div>
                            <span style="background: #F97316; color: #041418; font-weight: 800; font-size: 0.74rem; padding: 2px 9px; border-radius: 12px; text-transform: uppercase;">Caixinha 2 • 30%</span>
                            <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 3px;">Estilo de Vida</div>
                            <div style="font-size: 0.78rem; color: #FFEDD5; line-height: 1.25;">Para viver o hoje! Hobbies, lazer, café. Gaste sem culpa.</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                _renderizar_grade_icones_caixinha(CAIXINHA_2_ITENS, "Desejo (30%)", cols_por_linha=2)

            # --- CAIXINHA 3 (20%): O FUTURO ---
            with col_cx3:
                thumb_cx3 = f'<img src="data:image/jpeg;base64,{img_cx3_b64}" style="width: 58px; height: 58px; border-radius: 12px; object-fit: cover; border: 2px solid #06B6D4; flex-shrink: 0;" />' if img_cx3_b64 else '<div style="font-size:2rem;">🛡️</div>'
                st.markdown(f"""
                <div class="notranslate" translate="no" style="background: linear-gradient(145deg, rgba(6, 182, 212, 0.18) 0%, rgba(15, 35, 50, 0.85) 100%); border: 2px solid #06B6D4; border-radius: 16px; padding: 14px 16px; margin-bottom: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.3);">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        {thumb_cx3}
                        <div>
                            <span style="background: #06B6D4; color: #041418; font-weight: 800; font-size: 0.74rem; padding: 2px 9px; border-radius: 12px; text-transform: uppercase;">Caixinha 3 • 20%</span>
                            <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 3px;">O Futuro</div>
                            <div style="font-size: 0.78rem; color: #CFFAFE; line-height: 1.25;">A sua Reserva de Emergência, investimentos e metas.</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                _renderizar_grade_icones_caixinha(CAIXINHA_3_ITENS, "Investimento (20%)", cols_por_linha=2)

            tipo = "Despesa"
            categoria_selecionada_cx = st.session_state.get("cx_selecionada_503020", "Necessidade (50%)")
            subcategoria = st.session_state.get("cx_subcat_selecionada", "🏠 Moradia & Contas")
            if subcategoria not in SUBCATEGORIAS_DESPESAS:
                subcategoria = SUBCATEGORIAS_DESPESAS[0]
        else:
            st.caption("👇 **Toque no ícone da sua fonte de Renda / Entrada** para preencher o lançamento:")
            st.markdown("""
            <div class="notranslate" translate="no" style="background: linear-gradient(145deg, rgba(212, 175, 55, 0.18) 0%, rgba(14, 54, 70, 0.85) 100%); border: 2px solid #C2A35C; border-radius: 16px; padding: 14px 18px; margin-bottom: 14px;">
                <span style="background: #C2A35C; color: #041418; font-weight: 800; font-size: 0.75rem; padding: 2px 10px; border-radius: 12px; text-transform: uppercase;">Fontes de Renda & Entradas</span>
                <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">📥 Receitas, Benefícios, Rendimentos & Resgates</div>
            </div>
            """, unsafe_allow_html=True)
            _renderizar_grade_icones_caixinha(RENDA_ITENS, "Renda (Não se aplica)", cols_por_linha=4)
            tipo = st.session_state.get("cx_tipo_renda", "Receita")
            categoria_selecionada_cx = "Renda (Não se aplica)" if tipo != "Resgate de Investimento" else "Investimento (20%)"
            subcategoria = st.session_state.get("cx_subcat_selecionada", "💼 Salário / Pró-Labore")
            if subcategoria not in SUBCATEGORIAS_RECEITAS:
                subcategoria = SUBCATEGORIAS_RECEITAS[0]

        st.markdown("---")
        rotulo_escolhido = st.session_state.get("cx_rotulo_curto", subcategoria)
        cor_badge_sel = "#10B981" if "50%" in categoria_selecionada_cx else ("#F97316" if "30%" in categoria_selecionada_cx else ("#06B6D4" if "20%" in categoria_selecionada_cx else "#C2A35C"))
        st.markdown(f"""
        <div class="notranslate" translate="no" style="background: rgba(14, 54, 70, 0.75); border: 1.5px solid {cor_badge_sel}; border-left: 6px solid {cor_badge_sel}; border-radius: 12px; padding: 12px 18px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div>
                <span style="font-size: 0.78rem; color: #B5D5DC; text-transform: uppercase; font-weight: 700;">✍️ Registrando Lançamento na Caixinha:</span>
                <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-top: 2px;">
                    {subcategoria} <span style="color: #FFDE7A; font-size: 0.95rem;">({rotulo_escolhido})</span>
                </div>
            </div>
            <div style="background: {cor_badge_sel}; color: #041418; font-weight: 800; padding: 6px 14px; border-radius: 20px; font-size: 0.85rem;">
                📦 {categoria_selecionada_cx}
            </div>
        </div>
        """, unsafe_allow_html=True)

        opcoes_503020 = ["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"]
        idx_503020 = opcoes_503020.index(categoria_selecionada_cx) if categoria_selecionada_cx in opcoes_503020 else 0

        sonho_id_form = None
        if tipo == "Despesa" and ("Patrimônio" in subcategoria or categoria_selecionada_cx == "Investimento (20%)"):
            df_sonhos_form = database.listar_sonhos(user_id)
            if not df_sonhos_form.empty:
                opcoes_sonhos_f = {"Não vincular a nenhuma Caixinha": None}
                for _, rs in df_sonhos_form.iterrows():
                    pct_f = max(100.0 - (float(rs['valor_atual']) / max(float(rs['valor_alvo']), 0.01) * 100.0), 0.0)
                    opcoes_sonhos_f[f"🎯 {rs['titulo']} (Acumulado: R$ {float(rs['valor_atual']):,.2f} | Falta {pct_f:.1f}%)"] = int(rs['id'])
                escolha_sonho_f = st.selectbox(
                    "🎯 Aplicar este investimento em qual Caixinha / Sonho Planejado?",
                    list(opcoes_sonhos_f.keys()),
                    key="man_sonho_sel"
                )
                sonho_id_form = opcoes_sonhos_f[escolha_sonho_f]

        with st.form(key='form_lancamento'):
            col1, col2 = st.columns(2)
            with col1:
                descricao = st.text_input("Descrição (Ex: Conta de Luz, Supermercado, Uber)", placeholder=f"Ex: {rotulo_escolhido}...")
                valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
                banco = st.text_input("Conta/Banco (Ex: Itaú, Santander)", value="Itaú")
            with col2:
                data_vencimento = st.date_input("Data (Compra/Ocorrência)")
                data_pagamento = st.date_input("Data de Pagamento (Orçamento)", value=data_vencimento)
                categoria = st.selectbox("Regra 50/30/20 (Vinculada automaticamente ao ícone)", opcoes_503020, index=idx_503020)
                status = st.selectbox("Status", ["Pago", "Pendente"], index=0)
                
            st.markdown("---")
            tributavel = False
            dedutivel = False
            if tipo in ["Receita", "Outras Receitas", "Resgate de Investimento", "Informativo"]:
                tributavel = st.checkbox("Rendimento Tributável? (Usado para somar receita na aba de IRPF)")
            elif tipo == "Despesa":
                ded_padrao = subcategoria in ["💊 Saúde & Farmácia", "🎓 Educação & Cursos"]
                dedutivel = st.checkbox("Despesa Dedutível? (Saúde, Educação, INSS pago - Usado na aba de IRPF)", value=ded_padrao)
                
            repetir = st.checkbox("Repetir este lançamento para os próximos meses (Em Lote)")
            meses = 1
            if repetir:
                meses = st.slider("Total de meses (incluindo o primeiro):", min_value=2, max_value=24, value=12)
                
            submit = st.form_submit_button(label="💾 Salvar Lançamento(s)", use_container_width=True)
            
            if submit:
                descricao_final = descricao.strip() if descricao.strip() else rotulo_escolhido
                if valor <= 0:
                    st.warning("⚠️ Informe um valor maior que R$ 0,00 para salvar o lançamento.")
                else:
                    df_atual = listar_lancamentos()
                    duplicado = False
                    
                    # Verifica se já existe o exato lançamento (mesma desc, valor e vencimento) no mês principal
                    data_verificacao = data_vencimento.strftime("%Y-%m-%d")
                    if not df_atual.empty:
                        ja_existe = df_atual[
                            (df_atual['descricao'] == descricao_final) & 
                            (df_atual['valor'] == valor) & 
                            (df_atual['data_vencimento'] == data_verificacao)
                        ]
                        if not ja_existe.empty:
                            duplicado = True
                            
                    if duplicado:
                        st.error("Lançamento duplicado! Já existe um item com a mesma descrição, valor e data.")
                    else:
                        
                        protocolo = str(uuid.uuid4())[:8].upper()
                        
                        for i in range(meses):
                            # Calcula a data somando os meses
                            nova_data = data_vencimento + relativedelta(months=i)
                            nova_data_pgto = data_pagamento + relativedelta(months=i)
                            data_str = nova_data.strftime("%Y-%m-%d")
                            data_pgto_str = nova_data_pgto.strftime("%Y-%m-%d")
                            
                            # Se for lançamento futuro, já deixa como Pendente automático
                            status_atual = status if i == 0 else "Pendente"
                            
                            desc_nome = descricao_final if meses == 1 else f"{descricao_final} ({i+1}/{meses})"
                            
                            val_tributavel = 1 if tributavel else 0
                            val_dedutivel = 1 if dedutivel else 0
                            inserir_lancamento(tipo, desc_nome, valor, data_str, categoria, banco, status_atual, protocolo, data_pgto_str, tributavel=val_tributavel, dedutivel=val_dedutivel, subcategoria=subcategoria)
                            
                        if sonho_id_form is not None and valor > 0:
                            info_ap_f = database.aportar_sonho(user_id, sonho_id_form, valor, registrar_lancamento=False, banco=banco, data_aporte=data_vencimento.strftime("%Y-%m-%d"))
                            if info_ap_f:
                                st.session_state["alerta_aporte_sonho"] = info_ap_f
                                st.info(
                                    f"🎯 **Sinalizador de Caixinha ({info_ap_f['titulo']}):** Com este aporte de **R$ {valor:,.2f}**, "
                                    f"sua caixinha atingiu **R$ {info_ap_f['novo_valor']:,.2f}** ({info_ap_f['pct_atingido']:.1f}%)! "
                                    f"⏳ **Falta apenas {info_ap_f['pct_falta']:.1f}% (R$ {info_ap_f['valor_falta']:,.2f}) para realizar este sonho!**"
                                )

                        if repetir:
                            st.success(f"{meses} lançamentos ({subcategoria}) foram gerados com sucesso para o ano todo!")
                        else:
                            st.success(f"Lançamento salvo com sucesso em {subcategoria}!")

    with tab_csv:
        st.write("#### 📂 Importação em Lote via CSV / Extrato Bancário (Entradas e Saídas)")
        st.caption("Carregue seu extrato do Itaú (Entradas, Saídas ou Misto) ou planilha CSV/Excel. O sistema detecta automaticamente se cada linha é **Receita (Entrada)** ou **Despesa (Saída)** e permite revisar o **Tipo** e o **Ícone** antes de salvar!")
        
        modo_natureza_csv = st.radio(
            "📌 O que você está importando neste arquivo?",
            [
                "🔄 Detectar Automaticamente (Sinal +/- e Palavras-Chave de Renda/Despesa)",
                "📥 Extrato de Entradas / Receitas (Classificar tudo como Receita / Outras Receitas / Resgate)",
                "📤 Extrato de Saídas / Despesas (Classificar tudo como Despesa)"
            ],
            horizontal=False,
            key="modo_natureza_csv_lote"
        )

        cfg_col1, cfg_col2, cfg_col3 = st.columns([1.4, 1.2, 1.4])
        with cfg_col1:
            csv_banco = st.text_input("Banco / Conta:", value="Itaú", key="csv_desp_banco")
        with cfg_col2:
            csv_status = st.selectbox("Status dos Lançamentos:", ["Pago", "Pendente"], index=0, key="csv_desp_status")
        with cfg_col3:
            ignorar_dupl = st.checkbox("Ignorar se já existir no extrato", value=True, help="Evita lançamentos duplicados comparando Data, Descrição e Valor com os já salvos no sistema")

        metodo_entrada = st.radio("Forma de envio:", ["📁 Enviar Arquivo (.csv ou .xlsx)", "📋 Colar Texto do CSV"], horizontal=True, key="metodo_envio_desp")
        
        df_csv_raw = None
        
        if metodo_entrada == "📁 Enviar Arquivo (.csv ou .xlsx)":
            arq_upload = st.file_uploader("Selecione o arquivo CSV ou Excel (Entradas ou Saídas):", type=['csv', 'txt', 'xlsx', 'xls'], key="arq_despesas_csv")
            if arq_upload is not None:
                nome_f = arq_upload.name.lower()
                try:
                    if nome_f.endswith(('.xlsx', '.xls')):
                        df_csv_raw = pd.read_excel(arq_upload)
                    else:
                        conteudo_bytes = arq_upload.getvalue()
                        for enc in ['utf-8-sig', 'latin-1', 'cp1252', 'utf-8', 'iso-8859-1']:
                            for sep in [';', ',', '\t']:
                                for sk in [0, 1, 2]:
                                    try:
                                        t_df = pd.read_csv(io.BytesIO(conteudo_bytes), sep=sep, encoding=enc, skiprows=sk)
                                        if len(t_df.columns) >= 2 and len(t_df) > 0:
                                            cols_str = " ".join([str(c).lower() for c in t_df.columns])
                                            if any(k in cols_str for k in ['data', 'lan', 'desc', 'valor', 'r$']):
                                                df_csv_raw = t_df
                                                break
                                    except Exception:
                                        pass
                                if df_csv_raw is not None:
                                    break
                            if df_csv_raw is not None:
                                break
                        if df_csv_raw is None:
                            df_csv_raw = pd.read_csv(arq_upload, sep=None, engine='python', encoding='latin-1')
                except Exception as e:
                    st.error(f"Erro ao ler arquivo: {e}")
        else:
            texto_colado = st.text_area("Cole as linhas do CSV aqui (incluindo o cabeçalho se houver):", height=180, placeholder="data;lançamento;ag./origem;valor (R$)\n05/01/2026;PIX TRANSF NISAEL 03/01;;-122,58\n08/01/2026;ENERGIA_EQUATORIAL ESPLANADA V;;-300,27")
            if texto_colado.strip():
                try:
                    for sep in [';', ',', '\t']:
                        try:
                            t_df = pd.read_csv(io.StringIO(texto_colado), sep=sep)
                            if len(t_df.columns) >= 2 and len(t_df) > 0:
                                cols_str = " ".join([str(c).lower() for c in t_df.columns])
                                if any(k in cols_str for k in ['data', 'lan', 'desc', 'valor', 'r$']):
                                    df_csv_raw = t_df
                                    break
                        except Exception:
                            pass
                    if df_csv_raw is None:
                        df_csv_raw = pd.read_csv(io.StringIO(texto_colado), sep=';')
                except Exception as e:
                    st.error(f"Erro ao interpretar o texto colado: {e}")

        if df_csv_raw is not None and not df_csv_raw.empty:
            col_data = None
            col_desc = None
            col_valor = None
            
            for col in df_csv_raw.columns:
                c_clean = str(col).strip().lower()
                if any(k in c_clean for k in ['data', 'dt']):
                    if col_data is None: col_data = col
                elif any(k in c_clean for k in ['lan', 'desc', 'hist', 'origem/destino']):
                    if col_desc is None: col_desc = col
                elif any(k in c_clean for k in ['valor', 'val', 'r$', 'quantia', 'saída', 'debito', 'entrada', 'credito']):
                    if col_valor is None: col_valor = col
                    
            if not col_data or not col_desc or not col_valor:
                st.warning("Selecione as colunas correspondentes para prosseguir:")
                sc1, sc2, sc3 = st.columns(3)
                col_data = sc1.selectbox("Coluna da Data:", df_csv_raw.columns, index=0 if col_data is None else df_csv_raw.columns.get_loc(col_data))
                col_desc = sc2.selectbox("Coluna da Descrição:", df_csv_raw.columns, index=min(1, len(df_csv_raw.columns)-1) if col_desc is None else df_csv_raw.columns.get_loc(col_desc))
                col_valor = sc3.selectbox("Coluna do Valor:", df_csv_raw.columns, index=len(df_csv_raw.columns)-1 if col_valor is None else df_csv_raw.columns.get_loc(col_valor))
                
            def categorizar_despesa(desc):
                d = str(desc).upper()
                if database.eh_pagamento_fatura_cartao(d):
                    return database.CATEGORIA_SEM_CLASSIFICACAO, 0
                if any(k in d for k in ["INTERNET", "DLS NET", "VERO", "VIVO", "TELEFON", "CELULAR"]):
                    return "Necessidade (50%)", 0
                if any(k in d for k in ["APLICACAO", "APLICAÇÃO", "CDB", "LOTE", "URBANISMO", "G10", "COFRINHO", "TESOURO", "POUPAN"]):
                    return "Investimento (20%)", 0
                if any(k in d for k in ["ESCOLA", "ALANNA", "FACULDADE", "CURSO", "EBPOS", "POS GRADU", "EDITORA BM"]):
                    return "Necessidade (50%)", 1
                if any(k in d for k in ["PSIQUIATRA", "MEDIC", "MÉDIC", "MDIC", "CONSULTA", "EXAME", "HOSPITAL", "CLINICA", "DROGA", "FARMACIA", "FARMÁCIA", "DROGASIL", "RAIA"]):
                    return "Necessidade (50%)", 1
                if any(k in d for k in [
                    "EQUATORIAL", "ENERGIA", "LUZ", "SANEAGO", "AGUA", "ÁGUA", "GUA", "HABITACAO", "HABITAÇÃO", 
                    "CAIXA - HAB", "GCI CAIXA", "IPTU", "IPVA", "DETRAN", "SEFAZ", "DAR", "DAS MEI", 
                    "RECEITA FED", "MULTA", "DNIT", "BANCO GM", "MONTANA", "FINANCIAMENTO", "CRC", "CONSELHO", 
                    "GASOLINA", "ABASTECE", "COMBUSTIVEL", "FAXINA", "DANIELA", "SUPERMERCADO", "ATACAD", 
                    "MERCADO", "COMPRA CARNE", "PADARIA", "PANIF", "CONDOMINIO", "ALUGUEL"
                ]):
                    return "Necessidade (50%)", 0
                if any(k in d for k in [
                    "RENNER", "SHOP", "SHPP", "SHOPEE", "AMAZON", "MERCADO LIVRE", "APPMAX", "KIWIFY", "HOTMART",
                    "RESTAURANTE", "BACIO", "SORVE", "CHURR", "PIZZA", "IFOOD", "BAR", "CAFE", "CAFÉ", "BELEZA",
                    "MODA", "VESTUARIO", "CALCADO", "PARK", "CINEMA", "VIAGEM", "HOTEL", "UBER", "99"
                ]):
                    return "Desejo (30%)", 0
                return "Necessidade (50%)", 0

            def categorizar_entrada(desc):
                du = str(desc).upper()
                if any(k in du for k in ["COR RESGATE TD.", "DI RESGATE CDB", "RESGATE CDB DI", "RESGATE"]):
                    return "Resgate de Investimento", "Investimento (20%)", 0
                if any(k in du for k in ["PGTO INSS", "TED 104.0630.EMANUELA", "SALARIO", "SALÁRIO", "REMUNERACAO", "PROVENTO"]):
                    return "Receita", "Renda (Não se aplica)", (1 if "INSS" in du else 0)
                return "Outras Receitas", "Renda (Não se aplica)", 0

            def _parse_valor_com_sinal(val_raw):
                if pd.isna(val_raw):
                    return None
                if isinstance(val_raw, (int, float)):
                    return float(val_raw)
                v_str = str(val_raw).strip().replace('R$', '').replace(' ', '')
                negativo = ('-' in v_str) or ('(' in v_str and ')' in v_str) or v_str.upper().endswith('D')
                v_clean = v_str.replace('-', '').replace('+', '').replace('(', '').replace(')', '').replace('D', '').replace('C', '').strip()
                if ',' in v_clean and '.' in v_clean:
                    v_clean = v_clean.replace('.', '').replace(',', '.')
                elif ',' in v_clean:
                    v_clean = v_clean.replace(',', '.')
                try:
                    val_f = float(v_clean)
                    return -val_f if negativo else val_f
                except Exception:
                    return None

            sinais_lidos = []
            descricoes_lidas = []
            for _, r_chk in df_csv_raw.iterrows():
                vs = _parse_valor_com_sinal(r_chk.get(col_valor))
                if vs is not None and abs(vs) > 0:
                    sinais_lidos.append(vs)
                    descricoes_lidas.append(str(r_chk.get(col_desc, '')).upper())

            tem_negativos = any(v < 0 for v in sinais_lidos)
            qtd_indicios_entrada = sum(
                1 for d in descricoes_lidas
                if any(k in d for k in ["REND PAGO APLIC", "PGTO INSS", "TED 104.0630.EMANUELA", "COR RESGATE", "RESGATE CDB", "SALARIO", "PIX RECEBIDO"])
            )
            arquivo_parece_entradas = (not tem_negativos) and (qtd_indicios_entrada >= 1)

            df_atual_db = listar_lancamentos()
            linhas_import = []
            
            for _, r in df_csv_raw.iterrows():
                desc_raw = str(r[col_desc]).strip()
                if not desc_raw or desc_raw.lower() == 'nan':
                    continue
                if any(k in desc_raw.upper() for k in ["SALDO", "TOTAL DISPONIVEL", "TOTAL DISPONÍVEL", "LANÇAMENTOS FUTUROS", "LANCAMENTOS FUTUROS"]):
                    continue
                    
                val_signed = _parse_valor_com_sinal(r[col_valor])
                if val_signed is None or abs(val_signed) <= 0:
                    continue
                val_num = abs(val_signed)
                    
                dt_raw = str(r[col_data]).split(' ')[0].strip()
                try:
                    if '/' in dt_raw:
                        p = dt_raw.split('/')
                        dt_iso = f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}" if len(p) == 3 else dt_raw
                    elif '-' in dt_raw:
                        p = dt_raw.split('-')
                        dt_iso = dt_raw if len(p[0]) == 4 else f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}"
                    else:
                        dt_iso = pd.to_datetime(dt_raw).strftime("%Y-%m-%d")
                except Exception:
                    dt_iso = dt_raw

                du = desc_raw.upper()
                eh_palavra_entrada = any(k in du for k in [
                    "REND PAGO APLIC", "PGTO INSS", "TED 104.0630.EMANUELA", "COR RESGATE",
                    "DI RESGATE CDB", "RESGATE CDB DI", "SALARIO", "SALÁRIO", "PIX RECEBIDO", "TED RECEBIDA"
                ])

                if "📥 Extrato de Entradas" in modo_natureza_csv:
                    eh_entrada = True
                elif "📤 Extrato de Saídas" in modo_natureza_csv:
                    eh_entrada = False
                else:
                    if val_signed < 0:
                        eh_entrada = False
                    elif tem_negativos and val_signed > 0:
                        eh_entrada = True
                    elif arquivo_parece_entradas or eh_palavra_entrada:
                        eh_entrada = True
                    else:
                        eh_entrada = False

                if eh_entrada:
                    tipo_sug, cat_sug, trib_sug = categorizar_entrada(desc_raw)
                    ded_sug = 0
                else:
                    tipo_sug = "Despesa"
                    cat_sug, ded_sug = categorizar_despesa(desc_raw)
                    trib_sug = 0

                sub_sug = inferir_subcategoria_icone(desc_raw, tipo_sug, cat_sug)

                duplicado = False
                if not df_atual_db.empty:
                    ja_tem = df_atual_db[
                        (df_atual_db['descricao'] == desc_raw) &
                        (abs(df_atual_db['valor'] - val_num) < 0.01) &
                        (df_atual_db['data_vencimento'] == dt_iso)
                    ]
                    if not ja_tem.empty:
                        duplicado = True
                
                linhas_import.append({
                    "Data": dt_iso,
                    "Tipo": tipo_sug,
                    "Descrição": desc_raw,
                    "Valor (R$)": val_num,
                    "Subcategoria": sub_sug,
                    "Categoria": cat_sug,
                    "Tributável IRPF": bool(trib_sug),
                    "Dedutível IRPF": bool(ded_sug),
                    "Banco": csv_banco,
                    "Duplicado": duplicado
                })
                
            if len(linhas_import) > 0:
                df_imp_final = pd.DataFrame(linhas_import)
                qtd_total = len(df_imp_final)
                qtd_duplicados = int(df_imp_final['Duplicado'].sum())
                
                df_para_salvar = df_imp_final[~df_imp_final['Duplicado']].copy() if ignorar_dupl else df_imp_final.copy()
                df_para_salvar['Data'] = pd.to_datetime(df_para_salvar['Data'], errors='coerce').dt.date.fillna(pd.Timestamp.now().date())
                qtd_novos = len(df_para_salvar)
                total_entradas_csv = df_para_salvar[df_para_salvar['Tipo'] != 'Despesa']['Valor (R$)'].sum()
                total_saidas_csv = df_para_salvar[df_para_salvar['Tipo'] == 'Despesa']['Valor (R$)'].sum()
                
                st.markdown("---")
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("Lançamentos Encontrados", f"{qtd_total} itens")
                mc2.metric("Itens Novos a Importar", f"{qtd_novos} itens", delta=f"-{qtd_duplicados} já existentes" if qtd_duplicados > 0 else "0 duplicados", delta_color="inverse" if qtd_duplicados > 0 else "normal")
                mc3.metric("📥 Total de Entradas (Novas)", f"R$ {total_entradas_csv:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                mc4.metric("📤 Total de Despesas (Novas)", f"R$ {total_saidas_csv:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                
                st.write("##### 📋 Prévia e Ajuste de Tipo e Categorias:")
                st.caption("Confira abaixo! Você pode alterar o **Tipo (Receita / Outras Receitas / Despesa)**, o **Ícone da Categoria** ou a **Regra 50/30/20** antes de confirmar:")
                
                df_editavel = st.data_editor(
                    df_para_salvar,
                    column_config={
                        "Data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
                        "Tipo": st.column_config.SelectboxColumn("Tipo ✏️", options=["Despesa", "Receita", "Outras Receitas", "Resgate de Investimento"], required=True),
                        "Descrição": st.column_config.TextColumn("Descrição", width="large"),
                        "Valor (R$)": st.column_config.NumberColumn("Valor (R$)", format="%.2f", help="Valor em Reais (R$)"),
                        "Subcategoria": st.column_config.SelectboxColumn("Categoria (Ícone) 🏷️", options=database.TODAS_SUBCATEGORIAS),
                        "Categoria": st.column_config.SelectboxColumn("Regra 50/30/20", options=["Necessidade (50%)", "Desejo (30%)", "Investimento (20%)", "Renda (Não se aplica)"]),
                        "Tributável IRPF": st.column_config.CheckboxColumn("Tributável?"),
                        "Dedutível IRPF": st.column_config.CheckboxColumn("Dedutível IRPF?"),
                        "Banco": st.column_config.TextColumn("Banco"),
                        "Duplicado": st.column_config.CheckboxColumn("Já Existe?", disabled=True)
                    },
                    hide_index=True,
                    use_container_width=True,
                    key=f"editor_csv_lote_{modo_natureza_csv[:6]}_{len(df_para_salvar)}"
                )
                
                if qtd_novos == 0:
                    st.info("ℹ️ Todos os lançamentos deste arquivo já constam no banco de dados!")
                else:
                    if st.button(f"💾 Confirmar e Salvar {qtd_novos} Lançamento(s) no Extrato", type="primary", use_container_width=True):
                        pref_prot = "CSV-ENT" if total_entradas_csv > total_saidas_csv else "CSV-LOTE"
                        protocolo_lote = f"{pref_prot}-{str(uuid.uuid4())[:6].upper()}"
                        
                        salvos_cont = 0
                        for _, row_item in df_editavel.iterrows():
                            dt_s = str(row_item['Data'])[:10]
                            tp_item = str(row_item['Tipo']).strip()
                            sub_item = str(row_item.get('Subcategoria') or '📋 Outros').strip()
                            cat_item = str(row_item['Categoria']).strip()
                            if tp_item in ("Receita", "Outras Receitas") and cat_item in ("Necessidade (50%)", "Desejo (30%)"):
                                cat_item = "Renda (Não se aplica)"
                            if tp_item != "Despesa" and sub_item in SUBCATEGORIAS_DESPESAS:
                                sub_item = inferir_subcategoria_icone(str(row_item['Descrição']), tp_item, cat_item)
                            inserir_lancamento(
                                tipo=tp_item,
                                descricao=str(row_item['Descrição']).strip(),
                                valor=float(row_item['Valor (R$)']),
                                data_vencimento=dt_s,
                                categoria_503020=cat_item,
                                banco=str(row_item['Banco']).strip(),
                                status=csv_status,
                                protocolo=protocolo_lote,
                                data_pagamento=dt_s,
                                tributavel=1 if row_item.get('Tributável IRPF') else 0,
                                dedutivel=1 if row_item.get('Dedutível IRPF') else 0,
                                subcategoria=sub_item
                            )
                            salvos_cont += 1
                            
                        st.success(f"🎉 **{salvos_cont} lançamento(s) salvo(s) com sucesso!** Protocolo do lote: `{protocolo_lote}`")
                        st.balloons()
                        st.rerun()
            else:
                st.warning("Nenhum lançamento válido encontrado nos dados enviados.")

