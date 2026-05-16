"""
Vector store for RAG — stores brand naming examples, archetype descriptions,
and cultural sensitivity data.
Uses ChromaDB when available; graceful no-op fallback otherwise.
"""
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.info("chromadb not installed — RAG features disabled (install with pip install chromadb)")


class VectorStore:
    """
    Wraps ChromaDB for semantic search over brand knowledge.
    Falls back to empty results when ChromaDB is not installed.
    """

    COLLECTIONS = ["brand_archetypes", "naming_examples", "cultural_notes"]

    def __init__(self):
        self._client = None
        self._collections: Dict[str, any] = {}

    async def connect(self):
        if not CHROMA_AVAILABLE:
            logger.info("VectorStore: ChromaDB unavailable — using no-op fallback")
            return

        from config.settings import settings
        try:
            self._client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
            ef = embedding_functions.DefaultEmbeddingFunction()
            for name in self.COLLECTIONS:
                self._collections[name] = self._client.get_or_create_collection(
                    name=name,
                    embedding_function=ef,
                )
            logger.info("VectorStore: ChromaDB connected")
        except Exception as e:
            logger.warning(f"VectorStore: ChromaDB connection failed ({e}) — no-op mode")

    async def search(self, collection: str, query: str, n: int = 3) -> List[Dict]:
        """Semantic search — returns top-n relevant documents."""
        col = self._collections.get(collection)
        if col is None:
            return []
        try:
            results = col.query(query_texts=[query], n_results=n)
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            return [{"text": d, "meta": m} for d, m in zip(docs, metas)]
        except Exception as e:
            logger.warning(f"VectorStore search failed: {e}")
            return []

    async def add(self, collection: str, texts: List[str], ids: List[str], metadatas: List[Dict] = None):
        """Add documents to a collection."""
        col = self._collections.get(collection)
        if col is None:
            return
        try:
            col.add(documents=texts, ids=ids, metadatas=metadatas or [{} for _ in texts])
        except Exception as e:
            logger.warning(f"VectorStore add failed: {e}")

    async def seed_defaults(self):
        """Seed the store with built-in brand knowledge."""
        if not self._collections:
            return

        archetypes = [
            ("The Sage — values knowledge, wisdom, truth. Brands: Google, TED, BBC.", "sage"),
            ("The Hero — values courage, achievement, mastery. Brands: Nike, FedEx.", "hero"),
            ("The Creator — values innovation, imagination. Brands: Apple, LEGO, Adobe.", "creator"),
            ("The Caregiver — values empathy, nurturing. Brands: Johnson & Johnson, UNICEF.", "caregiver"),
            ("The Explorer — values freedom, discovery. Brands: Patagonia, Jeep, National Geographic.", "explorer"),
        ]
        await self.add(
            "brand_archetypes",
            texts=[a[0] for a in archetypes],
            ids=[a[1] for a in archetypes],
        )

        examples = [
            ("Invented word: Spotify — combines 'spot' + 'identify', 2 syllables, phonetically clean.", "spotify"),
            ("Metaphor: Amazon — evokes vastness and diversity of nature, globally understood.", "amazon"),
            ("Compound: Facebook — descriptive compound, clear but generic, works at scale.", "facebook"),
            ("Portmanteau: Pinterest — pins + interest, immediately communicates core value.", "pinterest"),
            ("Abstract: Xerox — invented, 2 syllables, easy to pronounce globally.", "xerox"),
        ]
        await self.add(
            "naming_examples",
            texts=[e[0] for e in examples],
            ids=[e[1] for e in examples],
        )
        logger.info("VectorStore: Default knowledge seeded")


# Module-level singleton
vector_store = VectorStore()
