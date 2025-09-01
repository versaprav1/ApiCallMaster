"""
Tree-based (hierarchical) summarization method.
Recursively summarizes data in chunks, then summarizes the summaries.
"""

def run(query, data, chunk_size=100, **kwargs):
    """
    Hierarchical summarization: recursively summarize data in chunks, then aggregate.
    Args:
        query: The user query or prompt.
        data: The list of data items to summarize.
        chunk_size: Number of items per chunk.
    Returns:
        summary: The final hierarchical summary string.
        meta: Metadata about the summarization process.
    """
    # Simulate chunking and summarization
    chunks = [data[i:i+chunk_size] for i in range(0, len(data), chunk_size)]
    chunk_summaries = [f"Summary of chunk {i+1}: {len(chunk)} items." for i, chunk in enumerate(chunks)]
    # Simulate recursive aggregation
    final_summary = f"Hierarchical summary for query '{query}':\n" + "\n".join(chunk_summaries)
    meta = {"method": "tree_summarization", "chunks": len(chunks), "chunk_size": chunk_size}
    return final_summary, meta 