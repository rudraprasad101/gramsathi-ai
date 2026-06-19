from django.core.management.base import BaseCommand
from schemes.models import Scheme
from schemes.rag_service import get_vectorstore
from langchain.text_splitter import RecursiveCharacterTextSplitter

class Command(BaseCommand):
    help = 'Ingests existing schemes into the pgvector database for RAG'

    def handle(self, *args, **kwargs):
        self.stdout.write("Fetching schemes from database...")
        schemes = Scheme.objects.all()
        
        if not schemes.exists():
            self.stdout.write(self.style.WARNING("No schemes found in the database. Run load_sample_data first."))
            return

        texts = []
        metadatas = []
        
        for scheme in schemes:
            # Create a comprehensive text representation of the scheme
            content = f"Scheme Name: {scheme.name}\n"
            content += f"Description: {scheme.description}\n"
            content += f"Eligibility Criteria: {scheme.eligibility_criteria}\n"
            content += f"Required Documents: {scheme.required_documents}\n"
            content += f"Benefits: {scheme.benefits}\n"
            
            texts.append(content)
            metadatas.append({
                "scheme_id": scheme.id,
                "scheme_name": scheme.name
            })
            
        self.stdout.write(f"Prepared {len(texts)} schemes for ingestion.")
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " "]
        )
        
        docs = text_splitter.create_documents(texts, metadatas=metadatas)
        self.stdout.write(f"Created {len(docs)} document chunks.")
        
        self.stdout.write("Ingesting into pgvector... (this might take a while if downloading embeddings model)")
        vectorstore = get_vectorstore()
        vectorstore.add_documents(docs)
        
        self.stdout.write(self.style.SUCCESS("Successfully ingested all schemes into the vector store!"))
