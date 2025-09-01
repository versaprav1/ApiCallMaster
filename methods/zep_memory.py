"""
Zep/Episodic memory method.
Recalls most recent or most frequent items (simulated).
"""

def run(query, data, mode="recent", top_k=3, **kwargs):
    """
    Zep/Episodic memory: recall most recent or most frequent items.
    Args:
        query: The user query or prompt.
        data: The list of data items (with timestamps or counts).
        mode: 'recent' for most recent, 'frequent' for most frequent.
        top_k: Number of items to recall.
    Returns:
        summary: The recalled items as a string.
        meta: Metadata about the recall process.
    """
    # Simulate memory recall
    if mode == "recent":
        recalled = data[-top_k:]
    else:
        recalled = data[:top_k]  # Simulate most frequent as first items
    summary = f"Zep memory ({mode}) recall for query '{query}':\n" + "\n".join([str(item) for item in recalled])
    meta = {"method": "zep_memory", "mode": mode, "recalled": len(recalled)}
    return summary, meta 