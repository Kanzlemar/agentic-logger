"""
Semantic search over saved clipboard events
"""
import numpy as np

from agents.llm_processor import LLMProcessor
from extensions import db
from models_extended import ClipboardEvent

# Holds the embedding model once it is loaded on the first search
embedder = LLMProcessor()


class EmbeddingUnavailable(Exception):
    """The embedding model could not be loaded, so there is nothing to compare with"""


def semantic_search(query: str, limit: int = 20, min_similarity: float = 0.0):
    """Rank every saved clipboard event with an embedding by cosine similarity to the query"""
    query_embedding = embedder.generate_embedding(query)
    if not query_embedding:
        raise EmbeddingUnavailable('The search model is not available. It is downloaded on the first search, '
                                   'so check the internet connection and try again.')
    if limit < 1:
        return []

    # Score all events from id and embedding only, read in chunks; then load the best ones in full
    query_vector = np.array(query_embedding)
    ranked: list = []
    rows = db.session.query(ClipboardEvent.id, ClipboardEvent.embedding).filter(
        ClipboardEvent.embedding.isnot(None)).execution_options(yield_per=1000)
    for event_id, embedding in rows:
        if not embedding:
            continue
        vector = np.array(embedding)
        norms = np.linalg.norm(query_vector) * np.linalg.norm(vector) if vector.shape == query_vector.shape else 0
        if not norms:
            continue
        similarity = float(np.dot(query_vector, vector) / norms)
        if similarity >= min_similarity:
            ranked.append((similarity, event_id))
    ranked.sort(reverse=True)

    # A text or picture copied many times counts once, with its latest copy, or it would fill the whole result
    found: dict = {}
    for start in range(0, len(ranked), 100):
        part = ranked[start:start + 100]
        events = {event.id: event for event in ClipboardEvent.query.filter(
            ClipboardEvent.id.in_([event_id for _, event_id in part]))}
        for similarity, event_id in part:
            # An event deleted between the two queries is left out
            if event_id in events and len(found) < limit:
                event = events[event_id]
                found.setdefault(event.image_path or event.raw_content, (event, similarity))
        if len(found) == limit:
            break
    return [{'event': event.to_dict(), 'similarity': similarity} for event, similarity in found.values()]
