
import chromadb

from rag.document_loader import load_pdf
from rag.chunking import create_chunks
from rag.embeddings import EmbeddingModel


class RAGRetriever:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.embedding_model = EmbeddingModel()

        self.collection = None

    def index_pdf(self, pdf_path):
        print("\nReading PDF...")

        pages = load_pdf(pdf_path)

        print("Creating text chunks...")

        chunks = create_chunks(pages)

        if not chunks:
            raise ValueError("No text chunks were created.")

        print(f"Created {len(chunks)} chunks.")

        # Start a fresh collection for this indexing run
        try:
            self.client.delete_collection("study_material")
        except Exception:
            pass

        self.collection = self.client.create_collection(
            name="study_material",
            metadata={"hnsw:space": "cosine"}
        )

        texts = [chunk["text"] for chunk in chunks]

        print("Generating embeddings...")

        embeddings = self.embedding_model.embed_documents(
            texts
        )

        self.collection.add(
            ids=[
                f"chunk_{i}" for i in range(len(chunks))
            ],
            documents=texts,
            embeddings=embeddings,
            metadatas=[
                {
                    "page": chunk["page"],
                    "source": chunk["source"],
                    "chunk_index": chunk["chunk_index"]
                }
                for chunk in chunks
            ]
        )

        print("PDF indexed successfully!")

        return len(chunks)

    def retrieve(self, query, top_k=4):
        if self.collection is None:
            try:
                self.collection = self.client.get_collection(
                    "study_material"
                )
            except Exception:
                raise ValueError(
                    "No indexed PDF found. Index a PDF first."
                )

        query_embedding = self.embedding_model.embed_query(
            query
        )

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(
                top_k,
                self.collection.count()
            )
        )

        passages = []

        for text, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            passages.append({
                "text": text,
                "source": metadata["source"],
                "page": metadata["page"],
                "distance": distance
            })

        return passages
