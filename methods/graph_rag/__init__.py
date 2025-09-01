"""
Graph RAG for WHINT Data

This module provides a graph-based retrieval-augmented generation system for WHINT data.
It constructs a knowledge graph from WHINT API responses and enables semantic search
and question-answering over the graph structure.

Example:
    >>> from methods.graph_rag import WHINTGraphRAG
    >>> from methods.graph_rag.graph import WHINTGraph
    >>> 
    >>> # Initialize with your data
    >>> graph = WHINTGraph()
    >>> graph.load_data("path/to/whint_data.json")
    >>> 
    >>> # Create RAG system
    >>> rag = WHINTGraphRAG(graph)
    >>> 
    >>> # Query the system
    >>> response = rag.query("List all interfaces related to SAP")
    >>> print(response)
"""

from .graph import WHINTGraph
from .retriever import WHINTGraphRAG

__all__ = ['WHINTGraph', 'WHINTGraphRAG']
