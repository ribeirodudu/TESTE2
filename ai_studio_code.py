import streamlit as st
import pandas as pd
import datetime
import random

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Sistema Capoeira Pro", layout="wide")

# --- BANCO DE DADOS FICTÍCIO (Sessão) ---
if 'db' not in st.session_state:
    st.session_state.db = {
        "franqueados": [
            {"id": "fran_joao", "nome": "João Silva", "tipo": "Integral", "status": "Ativo"},
            {"id": "fran_maria", "nome": "Maria Santos", "tipo": "Híbrido", "status": "Ativo"},
            {"id": "fran_pedro", "nome": "Pedro Rocha", "tipo": "Integral", "status": "Ativo"},
            {"id": "fran_ana", "nome": "Ana Costa", "tipo": "Híbrido", "status": "Pausado"},
        ],
        "unidades": [
            {"id": 1, "nome": "Capoeira Centro", "tipo": "Direta", "fran_id": None, "escola": "Colégio São Bento", "status": "Ativa", "cidade": "SP"},
            {"id": 2, "nome": "Ginga Norte", "tipo": "Franqueada Integral", "fran_id": "fran_joao", "escola": "Academia Fit", "status": "Ativa", "cidade": "RJ"},
            {"id": 3, "nome": "Mandinga Sul", "tipo": "Híbrida", "fran_id": "fran_maria", "escola": "Clube Social", "status": "Ativa", "cidade": "Curitiba"},
            {"id": 4, "nome": "Aruanda Leste", "tipo": "Franqueada Integral", "fran_id": "fran_joao", "escola": "Escola Educar", "status": "Ativa", "cidade": "RJ"},
        ],
        "alunos": [],
        "presenca": [],
        "faixas": ["Crua", "Amarela", "Laranja", "Azul", "Verde", "Roxa", "Marrom", "Preta"]
    }

    # Gerar 40 alunos fictícios
    for i in range(1, 41):
        unidade = random.choice(st.session_state.db["unidades"])
        st.session_state.db["alunos"].append({
            "id": i,
            "nome": f"Aluno Teste {i}",
            "unidade_id": unidade["id"],
            "faixa": random.choice(st.session_state.db["faixas"]),
            "nivel": random.randint(1, 3),
            "status": "Ativo",
            "responsavel": f"Responsável {i}",
            "tel": "(11) 99999-0000"
        })

# --- CONTROLE DE ACESSO VIA URL ---
query_params = st.query_params
token = query_params.get("token", "publico")

def get_user_context():
    if token == "admin_master":
        return {"role": "admin", "fran_id": None}
    for f in st.session_state.db["franqueados"]:
        if token == f["id"]:
            return {"role": "franqueado", "fran_id": f["id"]}
    return {"role": "negado", "fran_id": None}

context = get_user_context()

# --- CSS CUSTOMIZADO ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .card { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background: white; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- LÓGICA DE NAVEGAÇÃO ---
if context["role"] == "negado":
    st.error("🚫 Acesso Restrito. Utilize seu link individual privado.")
    st.stop()

# --- SIDEBAR (Menu) ---
st.sidebar.title("🥋 Capoeira System")
if context["role"] == "admin":
    st.sidebar.info("Acesso: ADMINISTRADOR GERAL")
    menu = st.sidebar.radio("Navegação", ["Painel Geral", "Unidades", "Franqueados", "Padrões da Rede", "Relatórios Gerais", "Auditoria"])
else:
    st.sidebar.info(f"Acesso: FRANQUEADO")
    menu = st.sidebar.radio("Navegação", ["Minhas Unidades", "Meus Relatórios", "Configurações"])

# --- FILTRAGEM DE DADOS POR PERMISSÃO ---
unidades_visiveis = st.session_state.db["unidades"]
if context["role"] == "franqueado":
    unidades_visiveis = [u for u in unidades_visiveis if u["fran_id"] == context["fran_id"]]

# --- PÁGINAS DO ADMINISTRADOR ---

if menu == "Painel Geral":
    st.title("📊 Painel Geral da Rede")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Unidades", len(st.session_state.db["unidades"]))
    col2.metric("Total Alunos", len(st.session_state.db["alunos"]))
    col3.metric("Franqueados", len(st.session_state.db["franqueados"]))
    col4.metric("Presença Média", "87%")
    
    st.subheader("Distribuição por Unidade")
    df_alunos = pd.DataFrame(st.session_state.db["alunos"])
    df_unidades = pd.DataFrame(st.session_state.db["unidades"])
    counts = df_alunos['unidade_id'].value_counts().reset_index()
    counts = counts.merge(df_unidades[['id', 'nome']], left_on='unidade_id', right_on='id')
    st.bar_chart(counts.set_index('nome')['count'])

elif menu == "Unidades" or menu == "Minhas Unidades":
    st.title("🏠 Gestão de Unidades")
    
    col_f1, col_f2 = st.columns(2)
    busca = col_f1.text_input("Buscar unidade...")
    filtro_tipo = col_f2.multiselect("Tipo", ["Direta", "Franqueada Integral", "Híbrida"])

    for u in unidades_visiveis:
        if busca.lower() in u["nome"].lower():
            with st.container():
                st.markdown(f"""
                <div class="card">
                    <h3>{u['nome']}</h3>
                    <p><b>Tipo:</b> {u['tipo']} | <b>Escola:</b> {u['escola']} | <b>Status:</b> {u['status']}</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Abrir Unidade: {u['nome']}", key=f"btn_{u['id']}"):
                    st.session_state.unidade_ativa = u
                    st.session_state.view = "detalhe_unidade"

    # Simulação de Subpágina de Unidade
    if "unidade_ativa" in st.session_state and st.session_state.get("view") == "detalhe_unidade":
        ua = st.session_state.unidade_ativa
        st.divider()
        st.header(f"🏫 Unidade: {ua['nome']}")
        
        tabs = st.tabs(["Alunos", "Turmas", "Presença", "Faixas/Níveis", "Configurações"])
        
        with tabs[0]:
            st.subheader("Lista de Alunos")
            alunos_unidade = [a for a in st.session_state.db["alunos"] if a["unidade_id"] == ua["id"]]
            st.table(pd.DataFrame(alunos_unidade)[["nome", "faixa", "nivel", "responsavel"]])
            
            if st.button("➕ Cadastrar Novo Aluno"):
                st.toast("Funcionalidade de cadastro aberta!")

        with tabs[2]:
            st.subheader("Chamada do Dia")
            data_hoje = st.date_input("Data da Aula", datetime.date.today())
            for a in alunos_unidade:
                col_a, col_b = st.columns([3, 1])
                col_a.write(a["nome"])
                col_b.checkbox("Presente", key=f"pres_{a['id']}_{data_hoje}")
            st.button("Salvar Presença", type="primary")

elif menu == "Franqueados":
    st.title("👥 Gestão de Franqueados")
    df_fran = pd.DataFrame(st.session_state.db["franqueados"])
    st.dataframe(df_fran, use_container_width=True)
    
    st.subheader("Gerar Links de Acesso")
    for f in st.session_state.db["franqueados"]:
        col1, col2 = st.columns([3, 1])
        link = f"https://seusistema.com/?token={f['id']}"
        col1.code(link)
        if col2.button("Revogar Link", key=f"rev_{f['id']}"):
            st.warning("Link revogado. Gere um novo.")

elif menu == "Padrões da Rede":
    st.title("🥋 Padrões e Graduação")
    st.write("Defina as regras que valem para todas as unidades.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Hierarquia de Faixas")
        for i, faixa in enumerate(st.session_state.db["faixas"]):
            st.text(f"{i+1}º - {faixa}")
    with col2:
        st.subheader("Regras de Progressão")
        st.number_input("Presença mínima (%)", value=75)
        st.number_input("Tempo mínimo meses", value=6)

elif menu == "Relatórios Gerais":
    st.title("📈 Relatórios de Performance")
    st.write("Selecione os dados para exportação")
    st.multiselect("Unidades", [u["nome"] for u in st.session_state.db["unidades"]])
    st.button("Exportar CSV")
    st.button("Exportar PDF")

# --- RODAPÉ ---
st.sidebar.markdown("---")
st.sidebar.caption("Capoeira Management System v1.0")
if st.sidebar.button("Sair / Bloquear"):
    st.query_params.clear()
    st.rerun()