import streamlit as st
from langchain_community.utilities import SQLDatabase
from langchain_ollama import ChatOllama
from langchain_community.agent_toolkits import create_sql_agent

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="CupidDB AI Assistant", page_icon="💘")
st.title("💘 CupidDB AI Assistant")
st.markdown("Haz preguntas sobre usuarios, matches y suscripciones en lenguaje natural.")

# --- CONEXIÓN A LA BASE DE DATOS ---
# Reemplaza 'usuario', 'password' y 'localhost' con tus credenciales reales
USER = "root"
PASSWORD = "root"
HOST = "localhost"
PORT = "3306"
DB_NAME = "cupiddb"

db_uri = f"mysql+mysqlconnector://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}"
db = SQLDatabase.from_uri(db_uri)

# --- CONFIGURACIÓN DEL MODELO IA (OLLAMA) ---
llm = ChatOllama(model="llama3", temperature=0)

# --- CREACIÓN DEL AGENTE SQL ---
# El agente es capaz de ver el esquema, escribir SQL y corregirse si falla
agent_executor = create_sql_agent(
    llm, 
    db=db, 
    verbose=True, 
    agent_type="zero-shot-react-description",
    handle_parsing_errors=True  # Esto ayuda si la IA se equivoca en el formato
)

# --- INTERFAZ DE CHAT ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Mostrar historial de mensajes
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input del usuario
if prompt := st.chat_input("Ej: ¿Cuántos usuarios tienen más de 25 años?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Consultando la base de datos..."):
            try:
                # El agente procesa la pregunta
                response = agent_executor.invoke({"input": prompt})
                full_response = response["output"]
                st.markdown(full_response)
            except Exception as e:
                full_response = f"Ups! Ocurrió un error: {str(e)}"
                st.error(full_response)
        
    st.session_state.messages.append({"role": "assistant", "content": full_response})