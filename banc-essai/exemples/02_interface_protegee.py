"""La même interface, réservée aux comptes du domaine : connexion par Keycloak."""
import streamlit as st

from agent import repondre

st.title("Assistant de l'atelier")

if not st.user.is_logged_in:
    st.write("Cette page est réservée à l'équipe.")
    st.button("Se connecter", on_click=st.login)
    st.stop()

st.sidebar.write(f"Connecté : {st.user.name}")
st.sidebar.button("Se déconnecter", on_click=st.logout)

if question := st.chat_input("Poser une question sur le stock"):
    st.chat_message("user").write(question)
    st.chat_message("assistant").write(repondre(question))
