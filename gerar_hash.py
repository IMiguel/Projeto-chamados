# gerar_hash.py
import streamlit_authenticator as stauth
import sys # Vamos adicionar isso para checagem

# Coloque a senha que você quer usar aqui
sua_senha = "sua_nova_senha_secreta_123"

# --- A FORMA CORRETA (TERCEIRA É A VENCIDA!) ---
# A função 'hash_password' é um método estático da classe 'Authenticate'.
# Ela recebe a senha como uma string simples, não como uma lista.
try:
    hashed_password = stauth.Authenticate.hash_password(sua_senha)
    
    # A função retorna o hash diretamente (uma string), não uma lista.
    print(f"Sua senha hash é:\n{hashed_password}")

except Exception as e:
    print(f"Ocorreu um erro ao gerar o hash: {e}")
    print("Verifique se a biblioteca 'streamlit-authenticator' está instalada e atualizada.")
    print("Tente rodar: pip install --upgrade streamlit-authenticator")
    sys.exit(1)