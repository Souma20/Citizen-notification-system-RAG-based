from sentence_transformers import SentenceTransformer
from typing import List, Dict
import faiss
import numpy as np
import hashlib
import os
import pickle

class DocumentProcessor:
    def __init__(self, index_path="./data/embeddings/faiss.index", metadata_path="./data/embeddings/metadata.pkl"):
        # Free local embedding model
        self.embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.index = None
        self.metadata = []

        if os.path.exists(self.index_path):
            self.load_index()
        else:
            # Initialize a new FAISS index
            # Embedding dimension for all-MiniLM-L6-v2 is 384
            self.index = faiss.IndexFlatL2(384)
            
    def chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        """Split text into chunks"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1
            
            if current_size >= chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_size = 0
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks

    def process_and_store_documents(self, services: List[Dict]):
        """Process government services and store in FAISS index"""
        documents = []
        metadatas = []
        
        for service in services:
            # Create full text
            full_text = f"""
            Title: {service['title']}
            Category: {service['category']}
            Description: {service['description']}
            Content: {service.get('content', '')}
            """
            
            # Chunk the text
            chunks = self.chunk_text(full_text)
            
            for idx, chunk in enumerate(chunks):
                documents.append(chunk)
                metadatas.append({
                    'service_id': service['id'],
                    'title': service['title'],
                    'category': service['category'],
                    'chunk_index': idx
                })

        # Generate embeddings
        embeddings = self.embeddings_model.encode(documents, convert_to_tensor=False)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings, dtype=np.float32))
        self.metadata.extend(metadatas)
        
        self.save_index()
        
        print(f"✓ Processed and stored {len(documents)} document chunks")

    def search_relevant_services(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant services"""
        query_embedding = self.embeddings_model.encode([query], convert_to_tensor=False)
        distances, indices = self.index.search(np.array(query_embedding, dtype=np.float32), top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            results.append({
                'content': self.metadata[idx],
                'metadata': self.metadata[idx],
                'distance': distances[0][i]
            })
            
        return results

    def save_index(self):
        """Save the FAISS index and metadata to disk"""
        if not os.path.exists("./data/embeddings"):
            os.makedirs("./data/embeddings")
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)

    def load_index(self):
        """Load the FAISS index and metadata from disk"""
        self.index = faiss.read_index(self.index_path)
        with open(self.metadata_path, 'rb') as f:
            self.metadata = pickle.load(f)
