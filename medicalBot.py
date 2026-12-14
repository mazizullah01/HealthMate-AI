import streamlit as st

def main():
    st.title("Ask Chatbot")

    prompt=st.chat_input("Pass your prompt")

    if prompt:
        st.chat_message('user').markdown(prompt)

        response="Hi, I am MediBot"
        st.chat_message('assistant').markdown(response)

        if__name__ == "__main__"
        main()