"""Interface Streamlit sans protection : quiconque connaît l'adresse lit le stock."""
import streamlit as st

from agent import repondre

st.title("Assistant de l'atelier")
if question := st.chat_input("Poser une question sur le stock"):
    st.chat_message("user").write(question)
    st.chat_message("assistant").write(repondre(question))
