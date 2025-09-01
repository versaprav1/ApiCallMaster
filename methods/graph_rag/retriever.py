"""
WHINT Graph RAG Retriever

This module provides a retrieval-augmented generation (RAG) interface
for querying the WHINT knowledge graph.
"""
from __future__ import annotations
from typing import Dict, List, Any, Optional, Union, Tuple
import json
from pathlib import Path
import hashlib

# Try to import optional dependencies
try:
    from langchain.chat_models import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    from langchain.schema.output_parser import StrOutputParser
    from langchain.schema.runnable import RunnablePassthrough
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

from .graph import WHINTGraph, Node

class WHINTGraphRAG:
    """
    A retrieval-augmented generation system for WHINT data.
    
    This class provides a simple interface for querying the WHINT knowledge graph
    using natural language and getting back structured responses.
    """
    
    def __init__(
        self, 
        graph: WHINTGraph,
        model_name: str = "gpt-3.5-turbo",
        temperature: float = 0.3,
        max_tokens: int = 1000
    ):
        """
        Initialize the WHINT Graph RAG system.
        
        Args:
            graph: An initialized WHINTGraph instance
            model_name: Name of the LLM model to use (for LangChain)
            temperature: Temperature for LLM generation
            max_tokens: Maximum number of tokens to generate
        """
        self.graph = graph
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Initialize LLM if available
        self.llm = None
        self.chain = None
        
        if LANGCHAIN_AVAILABLE:
            self._setup_llm_chain()
    
    def _setup_llm_chain(self) -> None:
        """Set up the LangChain LLM chain."""
        if not LANGCHAIN_AVAILABLE:
            return
            
        self.llm = ChatOpenAI(
            model_name=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        # Define the prompt template
        template = """You are a helpful assistant that answers questions about the WHINT integration landscape.
        
        Use the following context to answer the question. If you don't know the answer, say you don't know.
        
        Context:
        {context}
        
        Question: {question}
        
        Answer in a clear, concise way. If listing items, use bullet points."""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        # Set up the chain
        self.chain = (
            {"context": self.retrieve_context, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
    
    def retrieve_context(self, query: str, max_nodes: int = 5) -> str:
        """
        Retrieve relevant context from the graph for a given query.
        
        Args:
            query: The natural language query
            max_nodes: Maximum number of relevant nodes to include
            
        Returns:
            A formatted string with relevant context
        """
        # Simple keyword-based search - could be enhanced with embeddings
        nodes = self.graph.find_nodes(query, limit=max_nodes)
        
        if not nodes:
            return "No relevant information found in the knowledge base."
        
        context_parts = []
        
        for node in nodes:
            # Add node info
            node_info = [
                f"Node: {node.name} ({node.type})",
                f"ID: {node.id}",
            ]
            
            # Add important properties
            for key, value in node.properties.items():
                if value and key not in ['id', 'name', 'type']:
                    if isinstance(value, (str, int, float, bool)):
                        node_info.append(f"- {key}: {value}")
            
            # Add relationships
            neighbors = self.graph.get_neighbors(node.id, depth=1)
            if neighbors['edges']:
                node_info.append("\nRelationships:")
                for src, tgt, data in neighbors['edges']:
                    rel_type = data.get('type', 'related_to')
                    target_node = self.graph.get_node(tgt)
                    if target_node:
                        node_info.append(f"- {rel_type}: {target_node.name} ({target_node.type})")
            
            context_parts.append("\n".join(node_info))
        
        return "\n\n".join(context_parts)
    
    def query(self, question: str, use_llm: bool = True) -> Union[str, Dict[str, Any]]:
        """
        Query the RAG system with a natural language question.
        
        Args:
            question: The question to ask
            use_llm: Whether to use the LLM to generate a response (True)
                    or return the raw context (False)
                    
        Returns:
            A string response (if use_llm=True) or a dictionary with context (if use_llm=False)
        """
        if use_llm and self.chain is not None:
            return self.chain.invoke(question)
        else:
            context = self.retrieve_context(question)
            if LANGCHAIN_AVAILABLE and use_llm:
                return "LLM integration is not available. Install langchain and openai to enable LLM responses."
            return {
                'context': context,
                'suggestion': 'Install langchain and openai for better responses.'
            }
    
    def get_graph_summary(self) -> Dict[str, Any]:
        """Get summary statistics about the graph."""
        return {
            'nodes': len(self.graph._node_cache),
            'edges': self.graph.graph.number_of_edges(),
            'node_types': {
                node.type for node in self.graph._node_cache.values()
            }
        }
    
    def save(self, directory: str) -> None:
        """
        Save the RAG system to disk.
        
        This saves the graph and configuration, but not the LLM weights.
        """
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        
        # Save graph
        self.graph.save_graph(directory / 'graph.json')
        
        # Save config
        config = {
            'model_name': self.model_name,
            'temperature': self.temperature,
            'max_tokens': self.max_tokens
        }
        
        with open(directory / 'config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
    
    @classmethod
    def load(cls, directory: str) -> 'WHINTGraphRAG':
        """
        Load a saved RAG system from disk.
        
        Args:
            directory: Directory containing the saved RAG system
            
        Returns:
            An initialized WHINTGraphRAG instance
        """
        directory = Path(directory)
        
        # Load graph
        graph = WHINTGraph.load_graph(directory / 'graph.json')
        
        # Load config
        with open(directory / 'config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Create and return instance
        return cls(
            graph=graph,
            model_name=config.get('model_name', 'gpt-3.5-turbo'),
            temperature=config.get('temperature', 0.3),
            max_tokens=config.get('max_tokens', 1000)
        )
