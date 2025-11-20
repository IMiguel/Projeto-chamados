import streamlit as st
from database import adicionar_chamado # Verifique se essa importação está correta


def hide_admin_pages():
    """Injeta CSS para esconder a página do painel de suporte se não estiver logado."""
    st.markdown("""
        <style>
            a[href*="Painel_Suporte"] {
                display: none; /* Esconde o elemento */
            }
        </style>
        """, unsafe_allow_html=True)

# Lógica de Ocultar: Se o usuário não estiver autenticado, esconde o link.
if not st.session_state.get("authenticated", False):
    hide_admin_pages()



st.set_page_config(layout="centered", page_title="Abrir Chamado")
st.title("Formulário de Abertura de Chamado 📄")

# --- Estrutura de Departamentos, Setores e Salas ---
# (Esta estrutura de dados não precisa mudar)
departamentos_simples = [
    "RH", "TI", "Financeiro", "Secretaria", "Lojinha", "Marketing", "Livros", 
    "Sefor", "Patrimônio", "Lanchonete", "NAP", "Infantil", "SIE", "Recepção", 
    "Biblioteca", "Gráfica"
]
departamentos_com_setores = {
    "Direção": {
        "Direção Financeira": None, 
        "Direção Pedagogica": None,
        "Direção Geral": None
    },
    "Fundamental 1": {
        "Coordenação": None,
        "Sala de Aula": ["37", "38", "40", "39", "45", "46", "47", "24"] 
    },
    "Fundamental 2": {
        "Coordenação": None,
        "Sala de Aula": ["36", "15", "43", "42", "14", "16"]
    },
    "Médio": {
        "Coordenação": None,
        "Sala de Aula": ["26", "27", "28", "29", "21"]
    }
}
lista_departamentos = ["-- Selecione --"] + sorted(departamentos_simples + list(departamentos_com_setores.keys()))

# =========================================================================
# PASSO 1: Seleção de Local (FORA DO FORMULÁRIO)
# =========================================================================
st.subheader("1. Selecione o Local do Chamado")

departamento_final = None # Variável que guardará o destino final

# --- NÍVEL 1: DEPARTAMENTO ---
departamento_escolhido = st.selectbox(
    "Departamento", 
    options=lista_departamentos,
    index=0 
)

if departamento_escolhido and departamento_escolhido != "-- Selecione --":
    
    if departamento_escolhido in departamentos_simples:
        # Se for um departamento simples, ele é o destino final.
        departamento_final = departamento_escolhido
        
    elif departamento_escolhido in departamentos_com_setores:
        # --- NÍVEL 2: SETOR ---
        lista_setores = ["-- Selecione o Setor --"] + sorted(list(departamentos_com_setores[departamento_escolhido].keys()))
        
        setor_escolhido = st.selectbox(
            "Setor Específico",
            options=lista_setores,
            index=0
        )
        
        if setor_escolhido and setor_escolhido != "-- Selecione o Setor --":
            # Verifica se este setor tem salas
            salas = departamentos_com_setores[departamento_escolhido][setor_escolhido]
            
            if salas: # Se 'salas' for uma lista (e não 'None')
                # --- NÍVEL 3: SALA ---
                
                # ADICIONAMOS "Outro" AQUI
                lista_salas = ["-- Selecione a Sala --"] + sorted(salas) + ["Outro"]
                
                sala_escolhida = st.selectbox(
                    "Número da Sala",
                    options=lista_salas,
                    index=0
                )
                
                if sala_escolhida and sala_escolhida != "-- Selecione a Sala --":
                    
                    if sala_escolhida == "Outro":
                        # --- NÍVEL 3.5: LOCAL PERSONALIZADO ---
                        local_outro = st.text_input(
                            "Especifique o local:", 
                            placeholder="Ex:Auditório"
                        )
                        
                        # Define o destino final SÓ SE o usuário digitar algo
                        if local_outro: # Verifica se não está vazio
                            # .strip() remove espaços em branco do início e fim
                            departamento_final = f"{departamento_escolhido} - {setor_escolhido} - {local_outro.strip()}"
                    
                    else: # Se for um número de sala normal
                        # Destino final com 3 níveis (Sala Específica)
                        departamento_final = f"{departamento_escolhido} - {setor_escolhido} - {sala_escolhida}"
                        
            else: # Se 'salas' for 'None' (ex: "Direção - Coordenação")
                # Destino final com 2 níveis
                departamento_final = f"{departamento_escolhido} - {setor_escolhido}"

st.divider()

# =========================================================================
# PASSO 2: Detalhes do Chamado (DENTRO DO FORMULÁRIO)
# =========================================================================
st.subheader("2. Descreva o Problema")

# O formulário só aparece DEPOIS que um local válido foi selecionado
if not departamento_final:
    st.warning("⬅️ Por favor, selecione um Local (Departamento, Setor e/ou Sala) acima para continuar.")
else:
    # Mostra para o usuário o que ele selecionou
    st.info(f"Você está abrindo um chamado para: **{departamento_final}**")
    
    with st.form("detalhes_chamado_form", clear_on_submit=True):
        solicitante = st.text_input("Seu nome*", placeholder="Ex: João Silva")
        titulo = st.text_input("Título do problema*", placeholder="Ex: Computador não liga")
        descricao = st.text_area("Descreva o problema em detalhes (opcional)")
        prioridade = st.select_slider("Nível de Urgência", ["Baixa", "Média", "Alta", "Crítica"])
        
        # Botão de envio
        submitted = st.form_submit_button("Abrir Chamado")

        if submitted:
            # --- Validação (como solicitado) ---
            if not solicitante or not titulo:
                st.warning("❌ Por favor, preencha os campos obrigatórios (Seu nome*, Título do problema*).")
            else:
                # Tudo certo, envia para o banco
                adicionar_chamado(
                    solicitante=solicitante,
                    departamento=departamento_final, # Usa a variável definida FORA do form
                    titulo=titulo,
                    descricao=descricao,
                    prioridade=prioridade
                )
                st.success(f"Chamado para '{departamento_final}' aberto com sucesso! ✅")
                st.balloons()