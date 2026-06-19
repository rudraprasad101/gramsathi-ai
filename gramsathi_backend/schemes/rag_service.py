import os
from django.conf import settings
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores.pgvector import PGVector
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate
from tenacity import retry, wait_exponential, stop_after_attempt

# Initialize Ollama Models
OLLAMA_BASE_URL = getattr(settings, 'OLLAMA_BASE_URL', 'http://localhost:11434')

def get_embeddings():
    """Returns the Ollama embeddings model."""
    return OllamaEmbeddings(
        model="qwen3-embedding:0.6b",
        base_url=OLLAMA_BASE_URL
    )

def get_llm():
    """Returns the Ollama Chat model."""
    return Ollama(
        model="ministral-3:14b-cloud",
        base_url=OLLAMA_BASE_URL,
        timeout=300,
        num_predict=512,
        repeat_penalty=1.2,
        temperature=0.3,
        top_p=0.9,
        repeat_last_n=64,
    )

def get_vectorstore():
    """Returns the PGVector vector store connected to our Postgres DB."""
    # Build connection string from Django settings
    db_settings = settings.DATABASES['default']
    connection_string = f"postgresql+psycopg2://{db_settings['USER']}:{db_settings['PASSWORD']}@{db_settings['HOST']}:{db_settings['PORT']}/{db_settings['NAME']}"
    
    return PGVector(
        collection_name="gramsathi_schemes",
        connection_string=connection_string,
        embedding_function=get_embeddings(),
    )

def query_schemes(question: str) -> str:
    """Queries the RAG system for an answer based on ingested schemes."""
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    prompt_template = """
    You are 'GramSathi AI', an intelligent assistant helping rural citizens in India understand government schemes.
    Use the following pieces of retrieved context to answer the question. 
    If you don't know the answer, just say that you don't know, don't try to make up an answer.
    
    IMPORTANT RULES:
    1. Answer in the same language as the question (English, Hindi, or Odia).
    2. If answering in Odia, ensure correct grammar and avoid repeating the same word multiple times.
    3. Keep the answer concise and easy for a villager to understand.
    4. Do NOT hallucinate or repeat yourself.
    
    Context: {context}
    
    Question: {input}
    
    Answer:
    """
    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "input"]
    )
    
    document_chain = create_stuff_documents_chain(get_llm(), PROMPT)
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    
    response = retrieval_chain.invoke({"input": question})
    return response.get('answer', '')

def generate_rejection_explanation(name: str, scheme: str, reason: str, actual: str, limit: str) -> str:
    """Generates a compassionate, multi-language rejection explanation using Ollama."""
    prompt_template = """
    You are 'GramSathi AI', a helpful and empathetic government assistant. 
    An application for a government scheme has been rejected due to eligibility criteria.
    Your goal is to write a compassionate, clear, and official rejection notice.

    Details:
    - Applicant Name: {name}
    - Scheme Name: {scheme}
    - Primary Reason: {reason}
    - Applicant's Actual Value: {actual}
    - Scheme's Limit: {limit}

    Please provide the output in the following format:
    [English] (Detailed, empathetic explanation)
    [ଓଡ଼ିଆ] (Accurate and polite Odia translation)
    [Sambalpuri] (Friendly and clear Sambalpuri translation)
    [Next Steps] (What the applicant should do next, e.g., re-apply later or check other schemes)

    Make sure the tone is helpful, not robotic. Explain WHY the limit exists (e.g., to prioritize the most needy).
    """
    
    prompt = prompt_template.format(
        name=name, scheme=scheme, reason=reason, actual=actual, limit=limit
    )
    
    llm = get_llm()
    # Direct call to LLM for creative generation (no retrieval needed here)
    response = llm.invoke(prompt)
    return response

