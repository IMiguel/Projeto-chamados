# pages/Painel_Suporte.py
import streamlit as st
import pandas as pd
from database import ver_chamados, atualizar_chamado 
from streamlit_autorefresh import st_autorefresh


# --- CORREÇÃO AQUI ---
# st.set_page_config DEVE SER O PRIMEIRO COMANDO STREAMLIT E EXECUTADO APENAS UMA VEZ
st.set_page_config(layout="wide", page_title="Painel de Suporte")

def show_admin_panel():
    """
    Função para encapsular todo o seu painel de admin.
    """
    st_autorefresh(interval=30000, key="data_refresh")
    
    # A linha set_page_config foi REMOVIDA daqui
    st.title("Painel de Gestão de Chamados 🖥️")
    
    if st.sidebar.button("Sair (Logout)"):
        st.session_state["authenticated"] = False
        st.rerun()

    # --- Carregamento e Limpeza dos Dados ---
    chamados = ver_chamados()
    
    if not chamados:
        st.info("Nenhum chamado encontrado no banco de dados.")
        if 'previous_open_count' in st.session_state:
            st.session_state.previous_open_count = 0
        st.stop()
        
    chamados_list = []
    for c in chamados:
        chamados_list.append({
            'id': c.id,
            'solicitante': c.solicitante,
            'departamento': c.departamento,
            'titulo': c.titulo,
            'descricao': c.descricao,
            'prioridade': c.prioridade,
            'status': c.status,
            'atribuido_a': c.atribuido_a,
            'data_abertura': c.data_abertura.strftime('%d/%m/%Y %H:%M') if c.data_abertura else None,
            'data_fechamento': c.data_fechamento.strftime('%d/%m/%Y %H:%M') if c.data_fechamento else None
        })
    
    df_chamados = pd.DataFrame(chamados_list)
    
    colunas_ordem = [
        'id', 'status', 'atribuido_a', 'prioridade', 'data_abertura', 'solicitante',
        'departamento', 'titulo', 'descricao', 'data_fechamento'
    ]
    colunas_existentes = [col for col in colunas_ordem if col in df_chamados.columns]
    df_chamados = df_chamados[colunas_existentes]

    # --- Métricas ---
    st.subheader("Visão Geral")
    total_abertos = df_chamados[df_chamados['status'] == 'Aberto'].shape[0]
    total_em_andamento = df_chamados[df_chamados['status'] == 'Em Andamento'].shape[0]
    total_chamados = df_chamados.shape[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Chamados Abertos", total_abertos)
    col2.metric("Em Andamento", total_em_andamento)
    col3.metric("Total de Chamados", total_chamados)
    
    # --- INÍCIO DO CÓDIGO DE ALERTA (Simplificado) ---
    
    # 1. Verifica se já temos uma contagem anterior guardada
    if 'previous_open_count' not in st.session_state:
        # Se não, guarda a contagem atual e não faz nada
        st.session_state.previous_open_count = total_abertos
    
    # 2. Se já temos uma contagem, compara com a atual
    elif total_abertos > st.session_state.previous_open_count:
        
        # 3. Mostra a notificação visual do toast (que já funciona)
        st.toast(f"Novo chamado aberto! ({total_abertos} abertos)", icon="🔔")
    
    # 4. Atualiza a contagem no final, para o próximo refresh
    st.session_state.previous_open_count = total_abertos
    
    # --- FIM DO CÓDIGO DE ALERTA ---
    
    st.divider()

    # --- Navbar de Filtros ---
    st.subheader("Fila de Chamados")
    ordem_status = ['Aberto', 'Em Andamento', 'Aguardando Terceiros', 'Fechado']
    status_existentes = df_chamados['status'].unique().tolist()
    abas_para_criar = ['Todos']
    abas_para_criar += [s for s in ordem_status if s in status_existentes]
    abas_para_criar += [s for s in status_existentes if s not in ordem_status]
    tabs = st.tabs(abas_para_criar)
    dfs_filtrados = {}
    for i, tab in enumerate(tabs):
        with tab:
            status_atual = abas_para_criar[i]
            if status_atual == 'Todos':
                df_filtrado = df_chamados
            else:
                df_filtrado = df_chamados[df_chamados['status'] == status_atual]
            dfs_filtrados[status_atual] = df_filtrado
            st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    st.divider()

    # --- Seção para atualizar um chamado ---
    st.header("Atualizar Chamado")
    
    lista_tecnicos = ['Ninguém', 'Admin (Eu)', 'Técnico Fulano', 'Técnico Ciclano']
    lista_status = ["Aberto", "Em Andamento", "Aguardando Terceiros", "Fechado"]
    
    lista_ids_completa = df_chamados['id'].tolist()
    
    if not lista_ids_completa:
        st.warning("Nenhum chamado para atualizar.")
    else:
        chamado_id_para_att = st.selectbox(
            "Selecione o ID do Chamado",
            options=lista_ids_completa
        )
        
        chamado_atual = df_chamados[df_chamados['id'] == chamado_id_para_att].iloc[0]
        try:
            index_status = lista_status.index(chamado_atual['status'])
        except ValueError:
            index_status = 0
        try:
            index_tecnico = lista_tecnicos.index(chamado_atual['atribuido_a'])
        except ValueError:
            if chamado_atual['atribuido_a'] not in lista_tecnicos:
                 lista_tecnicos.append(chamado_atual['atribuido_a'])
            index_tecnico = lista_tecnicos.index(chamado_atual['atribuido_a'])

        novo_status = st.selectbox(
            "Selecione o novo status",
            options=lista_status,
            index=index_status
        )
        
        novo_tecnico = st.selectbox(
            "Atribuir para:",
            options=lista_tecnicos,
            index=index_tecnico
        )

        if st.button("Atualizar Chamado"):
            atualizar_chamado(chamado_id_para_att, novo_status, novo_tecnico)
            st.success(f"Chamado {chamado_id_para_att} atualizado!")
            st.rerun()

# --- LÓGICA DE AUTENTICAÇÃO PRINCIPAL ---

if not st.session_state.get("authenticated", False):
    # Se não está logado, mostra o formulário de login NESTA PÁGINA
    
    # A linha set_page_config foi REMOVIDA daqui
    
    st.title("Login de Administrador 🔒")
    st.warning("Por favor, insira a senha para acessar o painel.")
    
    password = st.text_input("Senha:", type="password", key="admin_password_input_panel")
    
    if st.button("Entrar"):
        if password == st.secrets["ADMIN_PASSWORD"]:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Senha incorreta.")
    
    st.stop() 

else:
    # --- Usuário está logado, mostra o painel ---
    show_admin_panel()