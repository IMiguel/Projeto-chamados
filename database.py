# database.py
import sqlalchemy as db
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import datetime
import streamlit as st # <-- ADICIONADO: Para ler o st.secrets
import smtplib # <-- ADICIONADO
from email.mime.text import MIMEText # <-- ADICIONADO

# ... (Conexão do SQLAlchemy, Base, Session... tudo igual) ...
engine = db.create_engine('sqlite:///chamados.db')
Base = declarative_base()

# ... (Sua classe 'Chamado' continua igual) ...
class Chamado(Base):
    __tablename__ = 'chamados'
    id = db.Column(db.Integer, primary_key=True)
    solicitante = db.Column(db.String)
    departamento = db.Column(db.String)
    titulo = db.Column(db.String)
    descricao = db.Column(db.Text)
    prioridade = db.Column(db.String)
    status = db.Column(db.String, default='Aberto')
    atribuido_a = db.Column(db.String, default='Ninguém')
    data_abertura = db.Column(db.DateTime, default=datetime.datetime.now)
    data_fechamento = db.Column(db.DateTime, nullable=True)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# --- NOVA FUNÇÃO DE ENVIO DE E-MAIL ---
def enviar_email_novo_chamado(chamado):
    try:
        # Pega as configurações do secrets.toml
        config = st.secrets["email_config"]
        sender = config["sender_email"]
        password = config["sender_password"]
        recipient = config["recipient_email"]

        # Formata a mensagem do e-mail
        corpo_email = f"""
        Um novo chamado foi aberto no sistema:

        Solicitante: {chamado.solicitante}
        Departamento: {chamado.departamento}
        Prioridade: {chamado.prioridade}
        Título: {chamado.titulo}
        
        Descrição:
        {chamado.descricao}

        Acesse o painel para atribuir e gerenciar.
        """
        
        msg = MIMEText(corpo_email, 'plain')
        msg['Subject'] = f"[Novo Chamado - {chamado.prioridade}] {chamado.titulo}"
        msg['From'] = sender
        msg['To'] = recipient

        # Conecta e envia
        with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
            server.starttls() # Habilita segurança
            server.login(sender, password)
            server.sendmail(sender, [recipient], msg.as_string())
        
        print(f"E-mail de alerta enviado para {recipient}") # Log para o terminal

    except Exception as e:
        # Se falhar, não quebra a aplicação, apenas registra no terminal
        print(f"ERRO AO ENVIAR E-MAIL: {e}")
        print("Verifique as configurações em .streamlit/secrets.toml e a senha de app.")

# --- ATUALIZAÇÃO NAS FUNÇÕES DO BANCO ---

def adicionar_chamado(solicitante, departamento, titulo, descricao, prioridade):
    novo_chamado = Chamado(
        solicitante=solicitante,
        departamento=departamento,
        titulo=titulo,
        descricao=descricao,
        prioridade=prioridade
    )
    session.add(novo_chamado)
    session.commit()
    
    # --- CHAMADA PARA A FUNÇÃO DE E-MAIL ---
    # Envia o e-mail após o chamado ser salvo
    enviar_email_novo_chamado(novo_chamado)

# ... (Sua função 'ver_chamados' e 'atualizar_chamado' continuam iguais) ...
def ver_chamados():
    return session.query(Chamado).all()

def atualizar_chamado(chamado_id, novo_status, novo_tecnico):
    chamado = session.query(Chamado).filter_by(id=chamado_id).first()
    if chamado:
        chamado.status = novo_status
        chamado.atribuido_a = novo_tecnico
        
        if novo_status == 'Fechado' and chamado.data_fechamento is None:
            chamado.data_fechamento = datetime.datetime.now()
        elif novo_status != 'Fechado':
             chamado.data_fechamento = None
        
        session.commit()