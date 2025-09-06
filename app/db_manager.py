import chromadb
import uuid

_chroma_client = None
_collection = None


def init_db():
    """Initialize the database connection"""
    global _chroma_client, _collection

    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient('vectorstore')
        _collection = _chroma_client.get_or_create_collection(name="portfolio")

    return _collection


def get_collection():
    """Get or create the collection instance"""
    global _collection

    if _collection is None:
        init_db()

    return _collection


def add_document(document_name, content, metadata=None):
    """Add a document to the database"""
    collection = get_collection()

    if metadata is None:
        metadata = {}

    metadata["name"] = document_name

    # Check if the document already exists
    existing = collection.get(where={"name": document_name})

    if existing["ids"]:
        # Update the existing document
        collection.update(
            ids=existing["ids"][0],
            documents=content,
            metadatas=metadata
        )
    else:
        # Add as a new document
        collection.add(
            documents=content,
            metadatas=metadata,
            ids=[str(uuid.uuid4())]
        )

    return True