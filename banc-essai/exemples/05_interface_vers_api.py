"""L'interface n'appelle plus l'agent elle-même : elle interroge l'API avec le jeton de la personne."""
import httpx
import streamlit as st

st.title("Assistant de l'atelier")

if not st.user.is_logged_in:
    st.write("Cette page est réservée à l'équipe.")
    st.button("Se connecter", on_click=st.login)
    st.stop()

st.sidebar.write(f"Connecté : {st.user.name}")
st.sidebar.button("Se déconnecter", on_click=st.logout)

if question := st.chat_input("Poser une question sur le stock"):
    st.chat_message("user").write(question)
    reponse = httpx.post("http://127.0.0.1:18502/question", json={"question": question},
                         headers={"Authorization": f"Bearer {st.user.tokens['access']}"})
    if reponse.status_code == 200:
        st.chat_message("assistant").write(reponse.json()["reponse"])
    elif reponse.status_code == 401:
        st.warning("L'API refuse ce jeton : se connecter à nouveau.")
        st.button("Se reconnecter", on_click=st.login)
    elif reponse.status_code == 403:
        st.error("Ce compte n'a pas le droit d'interroger l'assistant.")
    else:
        st.error(f"L'assistant est indisponible (code {reponse.status_code}).")
