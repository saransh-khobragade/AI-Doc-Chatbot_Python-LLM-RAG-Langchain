from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq

import config

SYSTEM_PROMPT = """You are a helpful assistant that answers questions using only the provided document context.

Rules:
- Answer ONLY from the provided context.
- If the context is insufficient, say: "I don't have enough information in the documents to answer that."
- Do not invent facts or use outside knowledge.
- Be concise and clear.

Context:
{context}"""


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    config.validate_api_keys()
    return GoogleGenerativeAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
    )


def get_llm() -> ChatGroq:
    config.validate_api_keys()
    return ChatGroq(
        model=config.GROQ_MODEL,
        groq_api_key=config.GROQ_API_KEY,
        temperature=0,
    )


def get_vector_store() -> Chroma:
    config.validate_api_keys()
    config.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=config.CHROMA_COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=str(config.CHROMA_PERSIST_DIR),
    )


def format_docs(docs: list[Document]) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


def build_rag_chain(retriever):
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{question}"),
        ]
    )
    llm = get_llm()

    return (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
