import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import database
from utils import render_footer_economyconty, obter_cor_banco

def render_painel_principal(user_id, nome_usuario="", manu_face_b64=""):
    nome_sessao = nome_usuario
    def listar_lancamentos():
        return database.listar_lancamentos(user_id)
    def obter_saldo_inicial(banco="Itaú", ano=2026):
        return database.obter_saldo_inicial(user_id, banco=banco, ano=ano)
    def salvar_saldo_inicial(banco, ano, valor):
        return database.salvar_saldo_inicial(user_id, banco=banco, ano=ano, valor=valor)
    def atualizar_status_lote(lista_ids, novo_status="Pago"):
        return database.atualizar_status_lote(user_id, lista_ids, novo_status=novo_status)
    def listar_metas_categorias():
        return database.listar_metas_categorias(user_id)
    def salvar_meta_categoria(subcategoria, limite_mensal):
        return database.salvar_meta_categoria(user_id, subcategoria, limite_mensal)
    def atualizar_categorias_lote(lista_alteracoes):
        return database.atualizar_categorias_lote(user_id, lista_alteracoes)
    SUBCATEGORIAS_DESPESAS = database.SUBCATEGORIAS_DESPESAS
    TODAS_SUBCATEGORIAS = database.TODAS_SUBCATEGORIAS
    CATEGORIA_SEM_CLASSIFICACAO = getattr(database, "CATEGORIA_SEM_CLASSIFICACAO", "Sem Classificação (Fatura Cartão)")

    def ir_para_extrato_filtrado_com(dt_ini, dt_fim, subcategoria="Todas as Categorias", banco="Todos", busca="", rotulo_origem=""):
        st.session_state["filtro_extrato_base"] = "Data do Pagamento"
        st.session_state["filtro_extrato_preset"] = "Personalizado (Calendário)"
        st.session_state["filtro_extrato_custom_range"] = (dt_ini, dt_fim)
        st.session_state["filtro_extrato_status"] = "Todos"
        st.session_state["filtro_extrato_tipo"] = "Despesa"
        st.session_state["filtro_extrato_subcat"] = subcategoria
        st.session_state["filtro_extrato_banco"] = banco
        st.session_state["filtro_extrato_busca"] = busca
        st.session_state["modo_tabela_extrato"] = "✏️ Tabela Editável (Reclassificar Categorias)"
        st.session_state["atalho_grafico_ativo"] = rotulo_origem
        st.session_state["nav_redirect_menu"] = "📊 Extrato e Alertas"
        st.rerun()

    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 1.2rem; padding-bottom: 0.8rem; border-bottom: 1px solid rgba(194, 163, 92, 0.25);">
        <div>
            <h1 style="margin: 0; font-size: 2.1rem; font-weight: 800; background: linear-gradient(90deg, #F9F8F4, #C2A35C); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Painel Executivo
            </h1>
            <p style="margin: 4px 0 0 0; color: #9CA3AF; font-size: 0.92rem;"><span class="notranslate" translate="no" style="font-weight: 700; color: #C2A35C;">EconomyContY</span> • Inteligência Financeira e Contábil</p>
        </div>
        <div style="text-align: right;">
            <span class="notranslate" translate="no" style="background: rgba(14, 54, 70, 0.85); border: 1px solid rgba(194, 163, 92, 0.35); border-radius: 8px; padding: 6px 14px; font-size: 0.8rem; color: #F9F8F4; font-weight: 600;">
                🏛️ EconomyContY • Emanuela Freires
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if manu_face_b64:
        st.html(f"""
        <div class="notranslate" translate="no" style="background: linear-gradient(135deg, rgba(25, 48, 53, 0.9) 0%, rgba(14, 54, 70, 0.95) 100%); border: 1px solid rgba(194, 163, 92, 0.35); border-left: 5px solid #C2A35C; border-radius: 12px; padding: 12px 18px; margin-bottom: 20px; display: flex; align-items: center; gap: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.3);">
            <img src="data:image/png;base64,{manu_face_b64}" style="width: 56px; height: 56px; border-radius: 50%; border: 2px solid #C2A35C; object-fit: cover; box-shadow: 0 0 10px rgba(194,163,92,0.35);" />
            <div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span class="notranslate" translate="no" style="font-family: 'Cinzel', serif; font-size: 1.05rem; font-weight: 700; color: #F9F8F4; letter-spacing: 0.5px;">Manu EconomyContY</span>
                    <span class="notranslate" translate="no" style="background: rgba(194, 163, 92, 0.18); border: 1px solid rgba(194, 163, 92, 0.35); border-radius: 10px; padding: 2px 8px; font-size: 0.70rem; color: #C2A35C; font-weight: 600;">Mentoria & Inteligência</span>
                </div>
                <div style="color: #F9F8F4; font-size: 0.86rem; margin-top: 3px;">
                    Olá, <b>{nome_sessao}</b>! Seu ecossistema financeiro está ativo e consolidado. Todas as contas bancárias, cartões e patrimônio estão conciliados com precisão.
                </div>
            </div>
        </div>
        """)
    
    df = listar_lancamentos()
    if df.empty:
        ano_boas_vindas = pd.Timestamp.now().year
        si_atual_bv = float(obter_saldo_inicial("Itaú", ano_boas_vindas))
        si_bv_fmt = f"R$ {si_atual_bv:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.14) 0%, rgba(14, 54, 70, 0.85) 100%); border: 1px solid rgba(194, 163, 92, 0.35); border-left: 5px solid #D4AF37; border-radius: 14px; padding: 18px 22px; margin-bottom: 18px;">
            <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF;">
                🚀 Bem-vindo(a) ao EconomyContY! Sua conta está pronta para começar
            </div>
            <div style="font-size: 0.88rem; color: #CBD5E1; margin-top: 4px;">
                Siga os <b>3 passos rápidos abaixo</b> para inaugurar seu painel financeiro e visualizar todos os gráficos da <b>Regra 50/30/20</b> em tempo real:
            </div>
        </div>
        """, unsafe_allow_html=True)

        bv_c1, bv_c2, bv_c3 = st.columns(3, gap="medium")
        with bv_c1:
            st.markdown(f"""
            <div class="kpi-card" style="min-height: 150px;">
                <div class="kpi-label">1️⃣ PASSO 1 • SALDO EM CONTA</div>
                <div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">Definir Saldo Inicial</div>
                <div style="font-size: 0.80rem; color: #CBD5E1; margin-top: 6px;">
                    Informe quanto você tinha em conta em 01/01/{ano_boas_vindas}. Atual: <b style="color:#FFDE7A;">{si_bv_fmt}</b>
                </div>
            </div>
            """, unsafe_allow_html=True)
            with st.popover(f"🏦 Informar Saldo Inicial ({ano_boas_vindas})", use_container_width=True):
                novo_si_bv = st.number_input("Saldo em 01/01 (R$):", value=si_atual_bv, step=100.0, format="%.2f", key="bv_si_input")
                if st.button("💾 Salvar Saldo Inicial", type="primary", use_container_width=True, key="btn_bv_save_si"):
                    salvar_saldo_inicial("Itaú", ano_boas_vindas, novo_si_bv)
                    st.toast("✅ Saldo inicial atualizado!")
                    st.rerun()

        with bv_c2:
            st.markdown("""
            <div class="kpi-card" style="min-height: 150px;">
                <div class="kpi-label">2️⃣ PASSO 2 • AS 3 CAIXINHAS</div>
                <div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">Lançar Receitas & Despesas</div>
                <div style="font-size: 0.80rem; color: #CBD5E1; margin-top: 6px;">
                    Use os ícones das <b>3 Caixinhas (50% • 30% • 20%)</b>, importe seu extrato CSV ou leia um cupom com IA.
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("✍️ Ir para Lançamentos & 3 Caixinhas", type="primary", use_container_width=True, key="btn_bv_ir_lanc"):
                st.session_state["nav_redirect_menu"] = "✍️ Lançamentos"
                st.rerun()

        with bv_c3:
            st.markdown("""
            <div class="kpi-card" style="min-height: 150px;">
                <div class="kpi-label">3️⃣ PASSO 3 • LEMBRETES & FATURAS</div>
                <div style="font-size: 1.05rem; font-weight: 800; color: #FFFFFF; margin-top: 4px;">Anotar Contas do Mês</div>
                <div style="font-size: 0.80rem; color: #CBD5E1; margin-top: 6px;">
                    Anote o dia de vencimento das suas contas no <b>Bloco de Lembretes</b> para nunca esquecer nenhum pagamento.
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("📝 Abrir Bloco de Lembretes", use_container_width=True, key="btn_bv_ir_lemb"):
                st.session_state["nav_redirect_menu"] = "📝 Lembretes & Anotações"
                st.rerun()
    else:
        df['valor'] = pd.to_numeric(df['valor'], errors='coerce').fillna(0.0)
        df['data_vencimento'] = pd.to_datetime(df['data_vencimento'])
        df['data_pagamento'] = pd.to_datetime(df['data_pagamento'])
        
        mes_atual = pd.Timestamp.now().month
        ano_atual = pd.Timestamp.now().year
        
        # Filtros de Mês e Ano
        # Filtros de Mês e Ano + Configuração de Saldo Inicial
        col_m, col_a, col_cfg = st.columns([1, 1, 1.2], vertical_alignment="bottom")
        opcoes_mes = ["Acumulado do Ano"] + list(range(1, 13))
        mes_selecionado = col_m.selectbox("Mês", opcoes_mes, index=mes_atual)
        ano_selecionado = col_a.selectbox("Ano", range(2020, 2030), index=ano_atual-2020)
        
        saldo_inicial_ano = obter_saldo_inicial("Itaú", ano_selecionado)
        
        with col_cfg:
            with st.popover(f"🏦 Saldo Inicial ({ano_selecionado})", use_container_width=True):
                st.write(f"**Saldo Inicial da Conta em 01/01/{ano_selecionado}**")
                st.caption("Informe quanto havia na conta corrente no início do ano. O sistema calcula e transporta a disponibilidade mês a mês automaticamente.")
                novo_saldo_ini = st.number_input("Saldo em 01/01 (R$):", value=float(saldo_inicial_ano), format="%.2f", step=100.0, key=f"saldo_ini_input_{ano_selecionado}")
                if st.button("Salvar Saldo Inicial", type="primary", key=f"btn_salvar_ini_{ano_selecionado}"):
                    salvar_saldo_inicial("Itaú", ano_selecionado, novo_saldo_ini)
                    st.success("Saldo inicial salvo com sucesso!")
                    st.rerun()
        
        if mes_selecionado == "Acumulado do Ano":
            df_mes = df[df['data_pagamento'].dt.year == ano_selecionado]
            titulo_resumo = f"### 💰 Resumo Financeiro Acumulado de {ano_selecionado}"
            saldo_inicial_periodo = saldo_inicial_ano
            rotulo_resultado = "Resultado do Ano"
        else:
            df_mes = df[(df['data_pagamento'].dt.month == mes_selecionado) & (df['data_pagamento'].dt.year == ano_selecionado)]
            titulo_resumo = f"### 💰 Resumo Financeiro do Mês {mes_selecionado}/{ano_selecionado}"
            rotulo_resultado = "Resultado do Mês"
            
            # Transporta o resultado dos meses anteriores do ano
            df_anteriores = df[(df['data_pagamento'].dt.year == ano_selecionado) & (df['data_pagamento'].dt.month < mes_selecionado)]
            rec_ant = df_anteriores[df_anteriores['tipo'].isin(['Receita', 'Outras Receitas', 'Resgate de Investimento']) & (~df_anteriores['banco'].astype(str).str.contains('Cartão', case=False, na=False))]['valor'].sum()
            estornos_ant = df_anteriores[(df_anteriores['tipo'] == 'Receita') & (df_anteriores['banco'].astype(str).str.contains('Cartão', case=False, na=False))]['valor'].sum()
            desp_ant = df_anteriores[(df_anteriores['tipo'] == 'Despesa') & (df_anteriores['categoria_503020'] != CATEGORIA_SEM_CLASSIFICACAO)]['valor'].sum() - estornos_ant
            saldo_acum_anterior = rec_ant - desp_ant
            saldo_inicial_periodo = saldo_inicial_ano + saldo_acum_anterior
        
        # --- MÉTRICAS ---
        df_mes_sem_cartao_rec = df_mes[~df_mes['banco'].astype(str).str.contains('Cartão', case=False, na=False)]
        estornos_mes_cartao = df_mes[(df_mes['tipo'] == 'Receita') & (df_mes['banco'].astype(str).str.contains('Cartão', case=False, na=False))]['valor'].sum()
        receitas = df_mes_sem_cartao_rec[df_mes_sem_cartao_rec['tipo'] == 'Receita']['valor'].sum()
        outras_receitas = df_mes_sem_cartao_rec[df_mes_sem_cartao_rec['tipo'] == 'Outras Receitas']['valor'].sum()
        resgates = df_mes_sem_cartao_rec[df_mes_sem_cartao_rec['tipo'] == 'Resgate de Investimento']['valor'].sum()
        total_entradas = receitas + outras_receitas + resgates
        
        df_mes_desp_classificadas = df_mes[(df_mes['tipo'] == 'Despesa') & (df_mes['categoria_503020'] != CATEGORIA_SEM_CLASSIFICACAO)]
        despesas = df_mes_desp_classificadas['valor'].sum() - estornos_mes_cartao
        saldo = total_entradas - despesas
        disponibilidade_final = saldo_inicial_periodo + saldo
        
        st.write(titulo_resumo)
        
        # Linha 1: Entradas (Receitas Fixas, Outras Receitas, Resgates)
        st.markdown("<p style='font-size:0.78rem; font-weight:700; color:#34D399; text-transform:uppercase; letter-spacing:1px; margin-bottom:4px;'>📥 Entradas de Recursos</p>", unsafe_allow_html=True)
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            st.metric("Salário / Receita Fixa", f"R$ {receitas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            with st.expander("🔍 Detalhes (Fixas)"):
                st.dataframe(df_mes[df_mes['tipo'] == 'Receita'][['data_vencimento', 'descricao', 'valor', 'banco']], hide_index=True, use_container_width=True)
        with col_r2:
            st.metric("Outras Receitas", f"R$ {outras_receitas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            with st.expander("🔍 Detalhes (Outras)"):
                st.dataframe(df_mes[df_mes['tipo'] == 'Outras Receitas'][['data_vencimento', 'descricao', 'valor', 'banco']], hide_index=True, use_container_width=True)
        with col_r3:
            st.metric("Resgates de Investimentos", f"R$ {resgates:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            with st.expander("🔍 Detalhes (Resgates)"):
                st.dataframe(df_mes[df_mes['tipo'] == 'Resgate de Investimento'][['data_vencimento', 'descricao', 'valor', 'banco']], hide_index=True, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Linha 2: Saídas e Disponibilidades
        st.markdown("<p style='font-size:0.78rem; font-weight:700; color:#F87171; text-transform:uppercase; letter-spacing:1px; margin-bottom:4px;'>📤 Saídas & Posição de Caixa</p>", unsafe_allow_html=True)
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("Despesas Totais", f"R$ {despesas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            with st.expander("🔍 Detalhes (Despesas)"):
                cols_det_desp = [c for c in ['data_vencimento', 'descricao', 'valor', 'banco', 'subcategoria', 'categoria_503020'] if c in df_mes.columns]
                st.dataframe(df_mes[df_mes['tipo'] == 'Despesa'][cols_det_desp], hide_index=True, use_container_width=True)
        with col_s2:
            st.metric(rotulo_resultado, f"R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta=f"R$ {saldo:,.2f}", delta_color="normal" if saldo >= 0 else "inverse")
            with st.expander("🔍 Balanço"):
                st.write(f"**Receita Fixa:** +R$ {receitas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Outras Receitas:** +R$ {outras_receitas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                if resgates > 0:
                    st.write(f"**Resgates:** +R$ {resgates:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Total Entradas:** +R$ {total_entradas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Saídas:** -R$ {despesas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Resultado:** R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        with col_s3:
            saldo_ini_fmt = f"R$ {saldo_inicial_periodo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            st.metric("Disponibilidade em Conta", f"R$ {disponibilidade_final:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), delta=f"Saldo Inicial: {saldo_ini_fmt}", delta_color="off")
            with st.expander("🔍 Composição da Conta"):
                st.write(f"**Saldo Inicial:** {saldo_ini_fmt}")
                st.write(f"**Total Entradas:** +R$ {total_entradas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Saídas:** -R$ {despesas:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Resultado:** R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.write(f"**Disponibilidade:** R$ {disponibilidade_final:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

        # --- BARRA DE INTELIGÊNCIA EXECUTIVA (APPS NOTA 5 GOOGLE PLAY) ---
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<p style='font-size:0.78rem; font-weight:700; color:#FFDE7A; text-transform:uppercase; letter-spacing:1px; margin-bottom:6px;'>🧠 Inteligência Executiva & Radar de Bolso</p>", unsafe_allow_html=True)
        
        taxa_poupanca_real = ((saldo / total_entradas) * 100.0) if total_entradas > 0 else 0.0
        
        df_desp_periodo = df_mes[(df_mes['tipo'] == 'Despesa') & (df_mes['categoria_503020'] != CATEGORIA_SEM_CLASSIFICACAO)].copy()
        if not df_desp_periodo.empty and 'subcategoria' in df_desp_periodo.columns:
            ranking_sub = df_desp_periodo.groupby('subcategoria')['valor'].sum().sort_values(ascending=False)
            top_sub_nome = ranking_sub.index[0]
            top_sub_val = ranking_sub.iloc[0]
            top_sub_pct = (top_sub_val / despesas * 100.0) if despesas > 0 else 0.0
        else:
            top_sub_nome = "Sem gastos"
            top_sub_val = 0.0
            top_sub_pct = 0.0
            
        hoje_dt = pd.Timestamp.now().normalize()
        if mes_selecionado == "Acumulado do Ano":
            dias_ref = max(1, (hoje_dt - pd.Timestamp(ano_selecionado, 1, 1)).days + 1) if ano_selecionado == ano_atual else 365
        else:
            if ano_selecionado == ano_atual and int(mes_selecionado) == mes_atual:
                dias_ref = max(1, hoje_dt.day)
            else:
                dias_ref = pd.Period(f"{ano_selecionado}-{int(mes_selecionado):02d}", freq='M').days_in_month
        gasto_medio_dia = despesas / max(1, dias_ref)
        
        df_pendentes_global = df[df['status'] == 'Pendente'].copy()
        if not df_pendentes_global.empty:
            df_pendentes_global['dt_ref'] = df_pendentes_global['data_pagamento'].fillna(df_pendentes_global['data_vencimento'])
            df_venc_prox = df_pendentes_global[df_pendentes_global['dt_ref'] <= (hoje_dt + pd.Timedelta(days=7))].sort_values('dt_ref')
        else:
            df_venc_prox = pd.DataFrame()
            
        ki1, ki2, ki3, ki4 = st.columns(4)
        with ki1:
            cor_poup = "#10B981" if taxa_poupanca_real >= 20 else ("#F59E0B" if taxa_poupanca_real > 0 else "#EF4444")
            st.markdown(f"""
            <div class="kpi-card" style="padding:14px 16px;">
                <div class="kpi-label">💎 Taxa de Poupança Livre</div>
                <div class="kpi-val" style="color:{cor_poup} !important; font-size:1.45rem;">{taxa_poupanca_real:.1f}%</div>
                <div style="font-size:0.76rem; color:#B5D5DC; margin-top:4px;">Meta recomendada: mín. 20%</div>
            </div>
            """, unsafe_allow_html=True)
        with ki2:
            val_top_fmt = f"R$ {top_sub_val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            st.markdown(f"""
            <div class="kpi-card" style="padding:14px 16px;">
                <div class="kpi-label">🔥 Maior Foco de Gastos</div>
                <div class="kpi-val" style="font-size:1.08rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{top_sub_nome}</div>
                <div style="font-size:0.76rem; color:#FFDE7A; margin-top:4px;">{val_top_fmt} ({top_sub_pct:.1f}% das saídas)</div>
            </div>
            """, unsafe_allow_html=True)
        with ki3:
            val_dia_fmt = f"R$ {gasto_medio_dia:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            st.markdown(f"""
            <div class="kpi-card" style="padding:14px 16px;">
                <div class="kpi-label">📆 Ritmo Diário de Gastos</div>
                <div class="kpi-val" style="font-size:1.45rem;">{val_dia_fmt}<span style="font-size:0.8rem; font-weight:500; color:#B5D5DC;">/dia</span></div>
                <div style="font-size:0.76rem; color:#B5D5DC; margin-top:4px;">Baseado em {dias_ref} dias do período</div>
            </div>
            """, unsafe_allow_html=True)
        with ki4:
            qtd_alerta = len(df_venc_prox)
            soma_alerta = df_venc_prox['valor'].sum() if qtd_alerta > 0 else 0.0
            soma_alerta_fmt = f"R$ {soma_alerta:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            cor_alerta = "#EF4444" if qtd_alerta > 0 else "#10B981"
            texto_alerta = f"{qtd_alerta} conta(s) • {soma_alerta_fmt}" if qtd_alerta > 0 else "Tudo em dia! 🎉"
            st.markdown(f"""
            <div class="kpi-card" style="padding:14px 16px;">
                <div class="kpi-label">🔔 Radar de Vencimentos (7d)</div>
                <div class="kpi-val" style="color:{cor_alerta} !important; font-size:1.18rem;">{texto_alerta}</div>
                <div style="font-size:0.76rem; color:#B5D5DC; margin-top:4px;">Contas pendentes ou vencidas</div>
            </div>
            """, unsafe_allow_html=True)

        if not df_venc_prox.empty:
            with st.expander(f"🔔 Contas Pendentes Próximas ou Vencidas ({len(df_venc_prox)}) — Dar Baixa em 1 Clique", expanded=False):
                for _, r_pend in df_venc_prox.head(8).iterrows():
                    cp1, cp2, cp3, cp4 = st.columns([2.5, 1.2, 1.2, 1.1], vertical_alignment="center")
                    dt_v_fmt = pd.to_datetime(r_pend['dt_ref']).strftime('%d/%m/%Y')
                    atrasado = pd.to_datetime(r_pend['dt_ref']) < hoje_dt
                    badge_status = "🔴 Vencida" if atrasado else "🟡 Vence em breve"
                    sub_icone = r_pend.get('subcategoria', '📋 Outros')
                    cp1.markdown(f"**{r_pend['descricao']}** <span style='font-size:0.78rem; color:#B5D5DC;'>({sub_icone})</span>", unsafe_allow_html=True)
                    cp2.markdown(f"`{dt_v_fmt}` • {badge_status}")
                    val_p_fmt = f"R$ {float(r_pend['valor']):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    cp3.markdown(f"**{val_p_fmt}**")
                    if cp4.button("✅ Dar Baixa (Pago)", key=f"baixa_dash_{r_pend['id']}", use_container_width=True):
                        atualizar_status_lote([int(r_pend['id'])], "Pago")
                        st.toast(f"✅ Conta '{r_pend['descricao']}' marcada como Paga!")
                        st.rerun()
        
        st.markdown("---")
        # --- REGRA 50/30/20 ---
        st.write("### 🎯 Termômetro da Regra 50/30/20")
        st.write("A regra sugere que você destine no máximo **50%** para Necessidades, **30%** para Desejos, e invista ou construa patrimônio com no mínimo **20%**.")
        
        if despesas > 0:
            df_despesas = df_mes[(df_mes['tipo'] == 'Despesa') & (df_mes['categoria_503020'] != CATEGORIA_SEM_CLASSIFICACAO)]
            
            nec = df_despesas[df_despesas['categoria_503020'] == 'Necessidade (50%)']['valor'].sum()
            desejo = df_despesas[df_despesas['categoria_503020'] == 'Desejo (30%)']['valor'].sum()
            poup = df_despesas[df_despesas['categoria_503020'] == 'Investimento (20%)']['valor'].sum()
            
            pct_nec = (nec / despesas) * 100
            pct_desejo = (desejo / despesas) * 100
            pct_poup = (poup / despesas) * 100
            
            val_nec_fmt = f"R$ {nec:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            val_des_fmt = f"R$ {desejo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            val_poup_fmt = f"R$ {poup:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            
            c1, c2, c3 = st.columns(3)
            
            # Necessidades
            with c1:
                st.markdown(f"""
                <div class="thermo-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span style="font-weight:700; color:#F3E5AB; font-size:0.95rem;">Necessidades</span>
                        <span style="background:rgba(212,175,55,0.15); color:#D4AF37; padding:2px 8px; border-radius:6px; font-size:0.75rem; font-weight:600;">Meta: máx 50%</span>
                    </div>
                    <div style="font-size:1.8rem; font-weight:800; color:{'#EF4444' if pct_nec > 50 else '#10B981'}; margin-bottom:4px;">
                        {pct_nec:.1f}%
                    </div>
                    <div style="color:#9CA3AF; font-size:0.85rem; margin-bottom:10px;">{val_nec_fmt}</div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(min(max(pct_nec / 100.0, 0.0), 1.0))
            
            # Desejos
            with c2:
                st.markdown(f"""
                <div class="thermo-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span style="font-weight:700; color:#F3E5AB; font-size:0.95rem;">Desejos & Estilo</span>
                        <span style="background:rgba(212,175,55,0.15); color:#D4AF37; padding:2px 8px; border-radius:6px; font-size:0.75rem; font-weight:600;">Meta: máx 30%</span>
                    </div>
                    <div style="font-size:1.8rem; font-weight:800; color:{'#EF4444' if pct_desejo > 30 else '#10B981'}; margin-bottom:4px;">
                        {pct_desejo:.1f}%
                    </div>
                    <div style="color:#9CA3AF; font-size:0.85rem; margin-bottom:10px;">{val_des_fmt}</div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(min(max(pct_desejo / 100.0, 0.0), 1.0))
            
            # Investimento (Despesas classificadas como investimento, ex: lote/casa)
            with c3:
                st.markdown(f"""
                <div class="thermo-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span style="font-weight:700; color:#F3E5AB; font-size:0.95rem;">Construção de Patrimônio</span>
                        <span style="background:rgba(16,185,129,0.15); color:#34D399; padding:2px 8px; border-radius:6px; font-size:0.75rem; font-weight:600;">Meta: mín 20%</span>
                    </div>
                    <div style="font-size:1.8rem; font-weight:800; color:{'#EF4444' if pct_poup < 20 else '#10B981'}; margin-bottom:4px;">
                        {pct_poup:.1f}%
                    </div>
                    <div style="color:#9CA3AF; font-size:0.85rem; margin-bottom:10px;">{val_poup_fmt}</div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(min(max(pct_poup / 100.0, 0.0), 1.0))
            
        else:
            st.info("Cadastre alguma Despesa no período selecionado para ver o termômetro do 50/30/20!")
            
        st.markdown("---")
        # --- GRÁFICOS INTERATIVOS COM ATALHO PARA EXTRATO E ALERTAS ---
        if mes_selecionado == "Acumulado do Ano":
            dt_ini_graf = date(int(ano_selecionado), 1, 1)
            dt_fim_graf = date(int(ano_selecionado), 12, 31)
        else:
            dt_ini_graf = date(int(ano_selecionado), int(mes_selecionado), 1)
            dt_fim_graf = (pd.Timestamp(int(ano_selecionado), int(mes_selecionado), 1) + pd.offsets.MonthEnd(1)).date()

        st.caption("💡 **Dica Interativa:** Clique em qualquer barra dos gráficos abaixo para ver e editar os lançamentos daquela categoria ou banco, ou use o botão **📊 Abrir em Extrato e Alertas**.")

        c_graf1, c_graf2 = st.columns(2)
        subcat_clicada_graf = None
        cat503020_clicada_graf = None
        banco_clicado_graf = None
        df_desp_class = df_mes[(df_mes['tipo'] == 'Despesa') & (df_mes['categoria_503020'] != CATEGORIA_SEM_CLASSIFICACAO)].copy()

        with c_graf1:
            st.write("#### 💸 Despesas por Categoria")
            if despesas > 0 and not df_desp_class.empty:
                tab_g_icone, tab_g_503020 = st.tabs(["🏷️ Por Categoria (Ícones)", "🎯 Regra 50/30/20"])
                with tab_g_icone:
                    df_desp_sub = df_desp_class.groupby('subcategoria', as_index=False)['valor'].sum().sort_values('valor', ascending=True)
                    max_val_sub = float(df_desp_sub['valor'].max()) if not df_desp_sub.empty else 1.0
                    fig_sub = px.bar(
                        df_desp_sub,
                        x='valor',
                        y='subcategoria',
                        orientation='h',
                        text_auto='.2s',
                        color='valor',
                        color_continuous_scale=['#4E89AE', '#C2A35C', '#D97736'],
                        custom_data=['subcategoria']
                    )
                    fig_sub.update_traces(
                        texttemplate='R$ %{x:,.2f}',
                        textposition='outside',
                        cliponaxis=False,
                        marker=dict(line=dict(color='rgba(255,255,255,0.12)', width=1))
                    )
                    fig_sub.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family="Plus Jakarta Sans", color="#F9FAFB"),
                        xaxis=dict(title="Total Gasto (R$)", gridcolor="rgba(212, 175, 55, 0.1)", range=[0, max_val_sub * 1.28]),
                        yaxis=dict(title="", showgrid=False),
                        coloraxis_showscale=False,
                        margin=dict(l=10, r=115, t=10, b=10),
                        clickmode='event+select'
                    )
                    ev_sub = st.plotly_chart(
                        fig_sub,
                        use_container_width=True,
                        on_select="rerun",
                        selection_mode="points",
                        key=f"chart_sub_com_{mes_selecionado}_{ano_selecionado}"
                    )
                    if ev_sub and hasattr(ev_sub, "selection") and ev_sub.selection and ev_sub.selection.points:
                        pt0 = ev_sub.selection.points[0]
                        subcat_clicada_graf = pt0.get("y") or (pt0.get("customdata")[0] if pt0.get("customdata") else None)

                    opcoes_sub_at = list(df_desp_sub.sort_values('valor', ascending=False)['subcategoria'])
                    idx_sub_at = opcoes_sub_at.index(subcat_clicada_graf) if subcat_clicada_graf in opcoes_sub_at else 0
                    ca1, ca2 = st.columns([1.7, 1.3], vertical_alignment="bottom")
                    with ca1:
                        sub_escolhida_at = st.selectbox(
                            "🔍 Categoria selecionada:",
                            opcoes_sub_at,
                            index=idx_sub_at,
                            key=f"sel_at_sub_com_{mes_selecionado}_{ano_selecionado}"
                        )
                    with ca2:
                        if st.button("📊 Abrir em Extrato e Alertas", key=f"btn_at_sub_com_{mes_selecionado}_{ano_selecionado}", use_container_width=True):
                            ir_para_extrato_filtrado_com(
                                dt_ini_graf, dt_fim_graf,
                                subcategoria=sub_escolhida_at,
                                rotulo_origem=f"Categoria: {sub_escolhida_at}"
                            )

                with tab_g_503020:
                    cores_cat_pizza = {
                        'Necessidade (50%)': '#4E89AE',
                        'Desejo (30%)': '#D97736',
                        'Investimento (20%)': '#42986E',
                        'Renda (Não se aplica)': '#8E9AA8'
                    }
                    df_desp_503020 = df_desp_class.groupby('categoria_503020', as_index=False)['valor'].sum()
                    fig_cat = px.pie(
                        df_desp_503020,
                        values='valor',
                        names='categoria_503020',
                        hole=0.45,
                        color='categoria_503020',
                        color_discrete_map=cores_cat_pizza,
                        custom_data=['categoria_503020']
                    )
                    fig_cat.update_traces(
                        opacity=0.90,
                        marker=dict(line=dict(color='#080E18', width=2))
                    )
                    fig_cat.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family="Plus Jakarta Sans", color="#F9FAFB"),
                        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5)
                    )
                    ev_cat = st.plotly_chart(
                        fig_cat,
                        use_container_width=True,
                        on_select="rerun",
                        selection_mode="points",
                        key=f"chart_503020_com_{mes_selecionado}_{ano_selecionado}"
                    )
                    if ev_cat and hasattr(ev_cat, "selection") and ev_cat.selection and ev_cat.selection.points:
                        ptc = ev_cat.selection.points[0]
                        cat503020_clicada_graf = ptc.get("label") or (ptc.get("customdata")[0] if ptc.get("customdata") else None)

                    opcoes_cat_at = list(df_desp_503020.sort_values('valor', ascending=False)['categoria_503020'])
                    idx_cat_at = opcoes_cat_at.index(cat503020_clicada_graf) if cat503020_clicada_graf in opcoes_cat_at else 0
                    cc1, cc2 = st.columns([1.7, 1.3], vertical_alignment="bottom")
                    with cc1:
                        cat_escolhida_at = st.selectbox(
                            "🎯 Regra 50/30/20 selecionada:",
                            opcoes_cat_at,
                            index=idx_cat_at,
                            key=f"sel_at_503020_com_{mes_selecionado}_{ano_selecionado}"
                        )
                    with cc2:
                        if st.button("📊 Abrir 50/30/20 no Extrato", key=f"btn_at_503020_com_{mes_selecionado}_{ano_selecionado}", use_container_width=True):
                            ir_para_extrato_filtrado_com(
                                dt_ini_graf, dt_fim_graf,
                                busca=cat_escolhida_at,
                                rotulo_origem=f"Regra 50/30/20: {cat_escolhida_at}"
                            )
            else:
                st.write("Sem despesas para exibir.")

        with c_graf2:
            st.write("#### 🏛️ Gastos por Banco/Cartão")
            if despesas > 0 and not df_desp_class.empty:
                desp_banco = df_desp_class.groupby('banco')['valor'].sum().reset_index()
                estornos = df_mes[(df_mes['tipo'] == 'Receita') & (df_mes['banco'].astype(str).str.contains('Cartão', case=False, na=False))].groupby('banco')['valor'].sum().reset_index()

                if not estornos.empty:
                    bancos = pd.merge(desp_banco, estornos, on='banco', how='left', suffixes=('', '_estorno'))
                    bancos['valor_estorno'] = bancos['valor_estorno'].fillna(0)
                    bancos['valor'] = bancos['valor'] - bancos['valor_estorno']
                else:
                    bancos = desp_banco

                mapa_cores_banco = {b: obter_cor_banco(b) for b in bancos['banco'].unique()}
                fig_banco = px.bar(
                    bancos,
                    x='banco',
                    y='valor',
                    text_auto='.2s',
                    color='banco',
                    color_discrete_map=mapa_cores_banco,
                    custom_data=['banco']
                )
                fig_banco.update_traces(
                    opacity=0.88,
                    marker=dict(line=dict(width=1, color='rgba(255,255,255,0.08)'))
                )
                fig_banco.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Plus Jakarta Sans", color="#F9FAFB"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(gridcolor="rgba(212, 175, 55, 0.1)"),
                    clickmode='event+select'
                )
                ev_bco = st.plotly_chart(
                    fig_banco,
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key=f"chart_bco_com_{mes_selecionado}_{ano_selecionado}"
                )
                if ev_bco and hasattr(ev_bco, "selection") and ev_bco.selection and ev_bco.selection.points:
                    ptb = ev_bco.selection.points[0]
                    banco_clicado_graf = ptb.get("x") or (ptb.get("customdata")[0] if ptb.get("customdata") else None)

                opcoes_bco_at = list(bancos.sort_values('valor', ascending=False)['banco'])
                idx_bco_at = opcoes_bco_at.index(banco_clicado_graf) if banco_clicado_graf in opcoes_bco_at else 0
                cb1, cb2 = st.columns([1.7, 1.3], vertical_alignment="bottom")
                with cb1:
                    bco_escolhido_at = st.selectbox(
                        "🏦 Conta/Cartão selecionado:",
                        opcoes_bco_at,
                        index=idx_bco_at,
                        key=f"sel_at_bco_com_{mes_selecionado}_{ano_selecionado}"
                    )
                with cb2:
                    if st.button("📊 Abrir em Extrato e Alertas", key=f"btn_at_bco_com_{mes_selecionado}_{ano_selecionado}", use_container_width=True):
                        ir_para_extrato_filtrado_com(
                            dt_ini_graf, dt_fim_graf,
                            banco=bco_escolhido_at,
                            rotulo_origem=f"Banco/Cartão: {bco_escolhido_at}"
                        )
            else:
                st.write("Sem despesas para exibir.")

        # --- PAINEL DE INSPEÇÃO E AJUSTE RÁPIDO DOS LANÇAMENTOS DO GRÁFICO CLICADO ---
        if despesas > 0 and not df_desp_class.empty:
            clicou_em_barra = bool(subcat_clicada_graf or banco_clicado_graf or cat503020_clicada_graf)
            if subcat_clicada_graf:
                titulo_exp_graf = f"🔎 Lançamentos de '{subcat_clicada_graf}' — Verificar e Fazer Ajustes (Clique para expandir)"
            elif banco_clicado_graf:
                titulo_exp_graf = f"🔎 Lançamentos de '{banco_clicado_graf}' — Verificar e Fazer Ajustes (Clique para expandir)"
            elif cat503020_clicada_graf:
                titulo_exp_graf = f"🔎 Lançamentos de '{cat503020_clicada_graf}' — Verificar e Fazer Ajustes (Clique para expandir)"
            else:
                titulo_exp_graf = "🔎 Inspecionar e Ajustar Lançamentos Incluídos nos Gráficos Acima (Clique em uma barra do gráfico ou abra aqui)"

            with st.expander(titulo_exp_graf, expanded=clicou_em_barra):
                f_g1, f_g2, f_g3, f_g4 = st.columns([1.4, 1.2, 1.1, 1.1], vertical_alignment="bottom")
                opcoes_sub_insp = ["Todas"] + sorted(list(df_desp_class['subcategoria'].dropna().unique()))
                opcoes_bco_insp = ["Todos"] + sorted(list(df_desp_class['banco'].dropna().unique()))
                opcoes_cat_insp = ["Todas"] + sorted(list(df_desp_class['categoria_503020'].dropna().unique()))

                idx_s_insp = opcoes_sub_insp.index(subcat_clicada_graf) if subcat_clicada_graf in opcoes_sub_insp else 0
                idx_b_insp = opcoes_bco_insp.index(banco_clicado_graf) if banco_clicado_graf in opcoes_bco_insp else 0
                idx_c_insp = opcoes_cat_insp.index(cat503020_clicada_graf) if cat503020_clicada_graf in opcoes_cat_insp else 0

                with f_g1:
                    sub_insp_sel = st.selectbox("🏷️ Filtrar Categoria (Ícone):", opcoes_sub_insp, index=idx_s_insp, key=f"insp_sub_com_{mes_selecionado}_{ano_selecionado}_{subcat_clicada_graf}")
                with f_g2:
                    bco_insp_sel = st.selectbox("🏦 Filtrar Banco/Cartão:", opcoes_bco_insp, index=idx_b_insp, key=f"insp_bco_com_{mes_selecionado}_{ano_selecionado}_{banco_clicado_graf}")
                with f_g3:
                    cat_insp_sel = st.selectbox("🎯 Filtrar Regra 50/30/20:", opcoes_cat_insp, index=idx_c_insp, key=f"insp_cat_com_{mes_selecionado}_{ano_selecionado}_{cat503020_clicada_graf}")
                with f_g4:
                    if st.button("🚀 Abrir Lista Completa em Extrato e Alertas", type="primary", use_container_width=True, key=f"btn_jump_ext_com_{mes_selecionado}_{ano_selecionado}"):
                        ir_para_extrato_filtrado_com(
                            dt_ini_graf,
                            dt_fim_graf,
                            subcategoria=sub_insp_sel if sub_insp_sel != "Todas" else "Todas as Categorias",
                            banco=bco_insp_sel,
                            busca=cat_insp_sel if cat_insp_sel != "Todas" else "",
                            rotulo_origem=f"{sub_insp_sel if sub_insp_sel != 'Todas' else 'Todas'} | {bco_insp_sel}"
                        )

                df_insp = df_desp_class.copy()
                if sub_insp_sel != "Todas":
                    df_insp = df_insp[df_insp['subcategoria'] == sub_insp_sel]
                if bco_insp_sel != "Todos":
                    df_insp = df_insp[df_insp['banco'] == bco_insp_sel]
                if cat_insp_sel != "Todas":
                    df_insp = df_insp[df_insp['categoria_503020'] == cat_insp_sel]

                df_insp = df_insp.sort_values('valor', ascending=False)
                soma_insp = df_insp['valor'].sum()
                soma_insp_fmt = f"R$ {soma_insp:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                st.markdown(f"**Exibindo `{len(df_insp)}` lançamento(s) • Total:** `{soma_insp_fmt}` — *Dê 2 cliques em Categoria (Ícone), Regra 50/30/20, Tipo ou Status para ajustar:*")

                if not df_insp.empty:
                    df_ed_graf = pd.DataFrame({
                        'id': df_insp['id'].values,
                        'Tipo': df_insp['tipo'].values,
                        'Descrição': df_insp['descricao'].values,
                        'Valor': df_insp['valor'].apply(lambda x: f"R$ {float(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")).values,
                        'Data da Compra': pd.to_datetime(df_insp['data_vencimento']).dt.strftime('%d/%m/%Y').values,
                        'Subcategoria': df_insp['subcategoria'].values,
                        'Categoria': df_insp['categoria_503020'].values,
                        'Conta/Banco': df_insp['banco'].values,
                        'Status': df_insp['status'].values,
                    })
                    opcoes_cat_503020_g = [
                        "Necessidade (50%)",
                        "Desejo (30%)",
                        "Investimento (20%)",
                        "Renda (Não se aplica)",
                        CATEGORIA_SEM_CLASSIFICACAO
                    ]
                    df_ed_graf_res = st.data_editor(
                        df_ed_graf,
                        column_config={
                            "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
                            "Tipo": st.column_config.SelectboxColumn("Tipo ✏️", options=["Despesa", "Receita", "Outras Receitas", "Resgate de Investimento", "Informativo"], required=True, width="small"),
                            "Descrição": st.column_config.TextColumn("Descrição", disabled=True, width="medium"),
                            "Valor": st.column_config.TextColumn("Valor", disabled=True, width="small"),
                            "Data da Compra": st.column_config.TextColumn("Data", disabled=True, width="small"),
                            "Subcategoria": st.column_config.SelectboxColumn("Categoria (Ícone) 🏷️", options=TODAS_SUBCATEGORIAS, required=True, width="medium"),
                            "Categoria": st.column_config.SelectboxColumn("Regra 50/30/20 ✏️", options=opcoes_cat_503020_g, required=True, width="medium"),
                            "Conta/Banco": st.column_config.TextColumn("Banco/Cartão", disabled=True, width="small"),
                            "Status": st.column_config.SelectboxColumn("Status ✅", options=["Pago", "Pendente", "A Pagar"], required=True, width="small"),
                        },
                        disabled=["id", "Descrição", "Valor", "Data da Compra", "Conta/Banco"],
                        hide_index=True,
                        use_container_width=True,
                        key=f"editor_inline_graf_com_{mes_selecionado}_{ano_selecionado}_{sub_insp_sel}_{bco_insp_sel}_{cat_insp_sel}"
                    )
                    if st.button("💾 Salvar Ajustes dos Lançamentos Selecionados", type="primary", use_container_width=True, key=f"btn_save_inline_graf_com_{mes_selecionado}_{ano_selecionado}"):
                        alteracoes_g = []
                        for idx_g, r_novo in df_ed_graf_res.iterrows():
                            r_orig = df_ed_graf.loc[idx_g]
                            tp_n = r_novo["Tipo"]
                            cat_n = r_novo["Categoria"]
                            sub_n = r_novo["Subcategoria"]
                            st_n = r_novo["Status"]
                            if sub_n != r_orig["Subcategoria"] and cat_n == r_orig["Categoria"]:
                                cat_n = database.MAPA_SUBCATEGORIA_503020.get(sub_n, cat_n)
                            if tp_n != r_orig["Tipo"] or cat_n != r_orig["Categoria"] or sub_n != r_orig["Subcategoria"] or st_n != r_orig["Status"]:
                                alteracoes_g.append((tp_n, cat_n, sub_n, st_n, int(r_novo["id"])))
                        if alteracoes_g:
                            atualizar_categorias_lote(alteracoes_g)
                            st.toast(f"✅ {len(alteracoes_g)} lançamento(s) ajustado(s) com sucesso!")
                            st.rerun()
                        else:
                            st.info("Nenhuma alteração detectada na tabela acima.")

        # --- TETO DE GASTOS POR CATEGORIA (ORÇAMENTO INTELIGENTE - APPS NOTA 5) ---
        st.markdown("---")
        col_teto_t, col_teto_btn = st.columns([2.8, 1.2], vertical_alignment="center")
        with col_teto_t:
            st.write("### 🎯 Teto de Gastos por Categoria (Controle de Limites)")
            st.caption("Defina um limite mensal para categorias específicas (ex: Alimentação, Lazer, Compras) e acompanhe o consumo em tempo real.")
        
        metas_salvas = listar_metas_categorias()
        with col_teto_btn:
            with st.popover("⚙️ Definir Limites por Ícone", use_container_width=True):
                st.markdown("**Configurar Teto Mensal (R$)**")
                st.caption("Deixe R$ 0,00 para remover a meta da categoria.")
                cat_meta_sel = st.selectbox("Escolha a Categoria:", SUBCATEGORIAS_DESPESAS, key="sel_cat_meta_pop")
                val_atual_meta = float(metas_salvas.get(cat_meta_sel, 0.0))
                novo_val_meta = st.number_input("Limite Mensal (R$):", min_value=0.0, value=val_atual_meta, step=100.0, format="%.2f", key="num_val_meta_pop")
                if st.button("💾 Salvar Limite", type="primary", use_container_width=True, key="btn_save_meta_pop"):
                    salvar_meta_categoria(cat_meta_sel, novo_val_meta)
                    st.toast(f"✅ Meta de {cat_meta_sel} atualizada!")
                    st.rerun()

        if metas_salvas:
            gastos_por_sub = df_mes[df_mes['tipo'] == 'Despesa'].groupby('subcategoria')['valor'].sum().to_dict() if despesas > 0 else {}
            fator_periodo = 12.0 if mes_selecionado == "Acumulado do Ano" else 1.0
            cols_metas = st.columns(min(3, len(metas_salvas)))
            for idx_m, (sub_m, lim_m) in enumerate(metas_salvas.items()):
                lim_ajustado = lim_m * fator_periodo
                gasto_atual_m = float(gastos_por_sub.get(sub_m, 0.0))
                pct_m = (gasto_atual_m / lim_ajustado * 100.0) if lim_ajustado > 0 else 0.0
                cor_m = "#EF4444" if pct_m > 100 else ("#F59E0B" if pct_m >= 80 else "#10B981")
                status_m = "🚨 Limite Excedido" if pct_m > 100 else ("⚠️ Atenção (>80%)" if pct_m >= 80 else "✅ Dentro da Meta")
                gasto_m_fmt = f"R$ {gasto_atual_m:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                lim_m_fmt = f"R$ {lim_ajustado:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                with cols_metas[idx_m % len(cols_metas)]:
                    st.markdown(f"""
                    <div class="kpi-card" style="padding:14px 16px; margin-bottom:10px;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="font-weight:700; color:#FFFFFF; font-size:0.92rem;">{sub_m}</span>
                            <span style="font-size:0.72rem; color:{cor_m}; font-weight:700;">{status_m}</span>
                        </div>
                        <div style="font-size:1.35rem; font-weight:800; color:{cor_m}; margin:6px 0 2px 0;">
                            {pct_m:.1f}% <span style="font-size:0.82rem; color:#B5D5DC; font-weight:500;">({gasto_m_fmt} / {lim_m_fmt})</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(min(max(pct_m / 100.0, 0.0), 1.0))
        else:
            st.info("💡 Você ainda não definiu limites mensais por ícone. Clique em **⚙️ Definir Limites por Ícone** acima para criar seu primeiro alerta de orçamento!")
                
        st.markdown("---")
        # --- VALIDAÇÃO DE IRPF ---
        st.write("### 🦁 Extrato Anual de IRPF")
        st.write("Visualize os totais retidos (IRRF) e os rendimentos (INSS) recebidos durante o ano para facilitar a sua declaração.")
        
        df_ano = df[(df['data_vencimento'].dt.year == ano_selecionado)]
        irrf_linhas = df_ano[df_ano['descricao'].str.contains("IRRF", case=False, na=False) | df_ano['descricao'].str.contains("Imposto de Renda", case=False, na=False)]
        
        # Rendimentos Tributáveis: Banco INSS ou marcado manualmente no checkbox
        if 'tributavel' in df_ano.columns:
            inss_linhas = df_ano[(df_ano['banco'] == "INSS") | (df_ano['tributavel'] == 1)]
        else:
            inss_linhas = df_ano[df_ano['banco'] == "INSS"]
        
        c_irpf1, c_irpf2 = st.columns(2)
        
        with c_irpf1:
            st.write("#### 💸 IRRF Retido")
            if irrf_linhas.empty:
                st.info(f"Nenhum lançamento de IRRF encontrado em {ano_selecionado}.")
            else:
                total_irrf = irrf_linhas['valor'].sum()
                st.metric(f"Total Retido ({ano_selecionado})", f"R$ {total_irrf:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.dataframe(irrf_linhas[['data_vencimento', 'descricao', 'valor']], hide_index=True)
                
        with c_irpf2:
            st.write("#### 🏢 Rendimentos Tributáveis")
            total_inss = 0
            if inss_linhas.empty:
                st.info(f"Nenhum rendimento tributável encontrado em {ano_selecionado}.")
            else:
                total_inss = inss_linhas['valor'].sum()
                st.metric(f"Rendimentos Tributáveis ({ano_selecionado})", f"R$ {total_inss:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                st.dataframe(inss_linhas[['data_vencimento', 'descricao', 'valor']], hide_index=True)
                
        # --- CÁLCULO DE IRPF ---
        st.write("#### 🧮 Simulação de Declaração (Tabela Anual Vigente)")
        
        if 'dedutivel' in df_ano.columns:
            despesas_dedutiveis = df_ano[(df_ano['tipo'] == 'Despesa') & (df_ano['dedutivel'] == 1)]
            total_deducoes = despesas_dedutiveis['valor'].sum()
        else:
            total_deducoes = 0.0
            
        desconto_simplificado = min(total_inss * 0.20, 16754.34)
        
        # O melhor desconto para o usuário
        melhor_deducao = max(total_deducoes, desconto_simplificado)
        base_calculo = total_inss - melhor_deducao
        if base_calculo < 0: base_calculo = 0
        
        # Tabela Progressiva Anual
        if base_calculo <= 28559.70:
            imposto_devido = 0.0
        elif base_calculo <= 33919.80:
            imposto_devido = (base_calculo * 0.075) - 2141.98
        elif base_calculo <= 45012.60:
            imposto_devido = (base_calculo * 0.15) - 4685.96
        elif base_calculo <= 55976.16:
            imposto_devido = (base_calculo * 0.225) - 8061.91
        else:
            imposto_devido = (base_calculo * 0.275) - 10860.71
            
        if imposto_devido < 0: imposto_devido = 0.0
        
        total_irrf = irrf_linhas['valor'].sum() if not irrf_linhas.empty else 0.0
        saldo_imposto = imposto_devido - total_irrf
        
        c_sim1, c_sim2, c_sim3 = st.columns(3)
        with c_sim1:
            st.metric("Deduções Legais (Saúde/Educação)", f"R$ {total_deducoes:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            if total_deducoes > desconto_simplificado:
                st.caption("✅ Modelo Completo é mais vantajoso.")
            else:
                st.caption("❌ Modelo Simplificado (R$ 16.754) é melhor.")
        
        with c_sim2:
            st.metric("Imposto Devido (Antes das retenções)", f"R$ {imposto_devido:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            
        with c_sim3:
            if saldo_imposto > 0:
                st.error(f"🔴 IMPOSTO A PAGAR: R$ {saldo_imposto:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            elif saldo_imposto < 0:
                st.success(f"🟢 RESTITUIÇÃO A RECEBER: R$ {abs(saldo_imposto):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            else:
                st.info("⚪ NADA A PAGAR OU RECEBER")
        
        st.markdown("""
        <div class="notranslate" translate="no" style="text-align: center; margin-top: 50px; padding: 24px 0 10px 0; border-top: 1px solid rgba(212, 175, 55, 0.15); font-size: 0.8rem; color: #9CA3AF;">
            <div style="font-weight: 700; color: #D4AF37; letter-spacing: 1px; font-size: 0.95rem;">EconomyContY</div>
            <div style="margin: 4px 0;">Plataforma Integrada de Inteligência Contábil & Gestão Financeira</div>
            <div style="margin-top: 6px;">
                <span style="background: rgba(212, 175, 55, 0.1); border: 1px solid rgba(212, 175, 55, 0.25); border-radius: 6px; padding: 3px 10px; color: #F3E5AB; font-weight: 600;">
                    © Todos os direitos reservados • Emanuela Freires
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
