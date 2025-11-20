# app.py
import streamlit as st

# --- Configuração da Página ---
st.set_page_config(
    page_title="Página Inicial - Sistema de Chamados TI",
    page_icon="👋",
)

# --- Função para Ocultar Página de Admin ---
def hide_admin_pages():
    """Injeta CSS para esconder a página do painel de suporte se não estiver logado."""
    st.markdown("""
        <style>
            /* Acessa o atributo href que contém 'Painel_Suporte' */
            a[href*="Painel_Suporte"] {
                display: none; /* Esconde o elemento */
            }
        </style>
        """, unsafe_allow_html=True)

# --- Lógica Principal da Página ---

# Se o usuário não estiver autenticado, esconde a página de admin
if not st.session_state.get("authenticated", False):
    hide_admin_pages()
else:
    # Se o admin ESTÁ logado e voltou para a home, 
    # mostra um botão de logout na sidebar para consistência.
    if st.sidebar.button("Sair (Logout)"):
        st.session_state["authenticated"] = False
        st.rerun()
        
# --- Conteúdo da Página (sempre visível) ---
st.title("Bem-vindo ao Sistema de Gestão de Chamados de TI 🚀")
st.sidebar.success("Selecione uma das páginas acima.")

st.markdown(
    """
    Este sistema foi desenvolvido para facilitar a abertura e o gerenciamento de chamados
    para a equipe de suporte de TI.
    
    **👈 Selecione 'Abrir Chamado' na barra lateral para registrar uma nova solicitação.**
    """
)