
import os
import streamlit as st

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from langchain_classic.chains import RetrievalQA
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
DB_FAISS_PATH = "vectorstore/db_faiss"
# Cache the vector store to avoid reloading it on every Streamlit rerun.
@st.cache_resource
def get_vectorstore():
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = FAISS.load_local(DB_FAISS_PATH,embedding_model,allow_dangerous_deserialization=True)
    return db

# Create a custom prompt using retrieved context and the user's question.
def set_custom_prompt(custom_prompt_template):
    prompt = PromptTemplate(template=custom_prompt_template,input_variables=["context", "question"])
    return prompt

# Initialize and configure the Groq language model
def load_llm(model_id):
    llm = ChatGroq(
        model=model_id,
        temperature=0,
        max_tokens=2048,
        api_key=GROQ_API_KEY
    )

    return llm


def main():
    st.title("Ask Chatbot")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        st.chat_message(message["role"]).markdown(message["content"])

    prompt = st.chat_input("Pass your prompt here")

    if prompt:
        st.chat_message('user').markdown(prompt)
        st.session_state.messages.append({"role":"user", "content": prompt})

        CUSTOM_PROMPT_TEMPLATE = """
              Use the pieces of information provided in the context to answer user's question.
              If you dont know the answer, just say that you dont know, dont try to make up an answer.
              Dont provide anything out of the given context.

              Context: {context}
              Question: {question}

              Start the answer directly. No small talk please.
              """
        MODEL_ID = "openai/gpt-oss-120b"

        try:
            vectorstore=get_vectorstore()
            if vectorstore is None:
                st.error("Failed to load the vector store")
            
            # Configure the RetrievalQA chain with the LLM, custom prompt, and top 3 relevant documents
            qa_chain = RetrievalQA.from_chain_type(
            llm = load_llm(model_id=MODEL_ID),
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={'k': 3}),
            return_source_documents=True,
            chain_type_kwargs={'prompt': set_custom_prompt(CUSTOM_PROMPT_TEMPLATE)}
            )    

            # Invoke the QA chain to generate a response from the retrieved context
            response=qa_chain.invoke({"query": prompt})
            result = response["result"]
            source_documents = response["source_documents"]

            # Combine the answer with source documents for display
            result_to_show = result +"\nSource Docs:\n"+str(source_documents)
            st.chat_message("assistant").markdown(result_to_show)
            st.session_state.messages.append({
                "role": "assistant",
                "content": result_to_show
            })
        except Exception as e:
            st.error(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
