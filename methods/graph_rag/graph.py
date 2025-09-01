"""
WHINT Graph Construction and Querying

This module handles the construction of a knowledge graph from WHINT API data
and provides methods for querying and traversing the graph.
"""
from __future__ import annotations
from typing import Dict, List, Any, Optional, Set, Tuple
import json
from pathlib import Path
import networkx as nx
from dataclasses import dataclass, asdict
import hashlib

@dataclass
class Node:
    """Represents a node in the WHINT graph."""
    id: str
    type: str
    name: str
    properties: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Node':
        """Create a Node from a dictionary."""
        return cls(
            id=data.get('id', ''),
            type=data.get('type', ''),
            name=data.get('name', ''),
            properties={k: v for k, v in data.items() if k not in ['id', 'type', 'name']}
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary."""
        return {
            'id': self.id,
            'type': self.type,
            'name': self.name,
            **self.properties
        }

class WHINTGraph:
    """
    A graph representation of WHINT data for RAG applications.
    
    This class builds a directed graph from WHINT API responses, where nodes
    represent entities (interfaces, systems, etc.) and edges represent
    relationships between them.
    """
    
    def __init__(self):
        """Initialize an empty WHINT graph."""
        self.graph = nx.DiGraph()
        self._node_cache = {}
        
    def load_data(self, data_path: str | Path) -> None:
        """
        Load data from a JSON file and build the graph.
        
        Args:
            data_path: Path to the JSON file containing WHINT data.
        """
        if isinstance(data_path, str):
            data_path = Path(data_path)
            
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        if isinstance(data, dict) and 'data' in data:
            data = data['data']
            
        self._build_graph(data)
    
    def _build_graph(self, data: List[Dict[str, Any]]) -> None:
        """Build the graph from raw data."""
        for item in data:
            self._process_item(item)
    
    def _process_item(self, item: Dict[str, Any]) -> None:
        """Process a single item and add it to the graph."""
        if 'id' not in item:
            return
            
        node_id = item['id']
        node_type = item.get('type', 'unknown')
        node_name = item.get('name', f'Unnamed {node_type}')
        
        # Create or update node
        if node_id in self._node_cache:
            node = self._node_cache[node_id]
            # Update existing node properties
            node.properties.update({
                k: v for k, v in item.items() 
                if k not in ['id', 'type', 'name']
            })
        else:
            # Create new node
            node = Node(
                id=node_id,
                type=node_type,
                name=node_name,
                properties={
                    k: v for k, v in item.items() 
                    if k not in ['id', 'type', 'name']
                }
            )
            self._node_cache[node_id] = node
            self.graph.add_node(node_id, **asdict(node))
        
        # Process relationships
        self._process_relationships(node_id, item)
    
    def _process_relationships(self, source_id: str, item: Dict[str, Any]) -> None:
        """Process relationships for an item and add edges to the graph."""
        # Handle sender/receiver relationships
        if 'sender_id' in item and item['sender_id']:
            self._add_relationship(
                source_id=item['sender_id'],
                target_id=source_id,
                rel_type='sends_to',
                properties={}
            )
            
        if 'receiver_id' in item and item['receiver_id']:
            self._add_relationship(
                source_id=source_id,
                target_id=item['receiver_id'],
                rel_type='receives_from',
                properties={}
            )
            
        # Handle nested relationships (e.g., items, metadata)
        for rel_type in ['items', 'metadata', 'properties', 'tags']:
            if rel_type in item and isinstance(item[rel_type], list):
                for rel_item in item[rel_type]:
                    if isinstance(rel_item, dict) and 'id' in rel_item:
                        self._process_item(rel_item)
                        self._add_relationship(
                            source_id=source_id,
                            target_id=rel_item['id'],
                            rel_type=rel_type,
                            properties={}
                        )
    
    def _add_relationship(
        self, 
        source_id: str, 
        target_id: str, 
        rel_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add a relationship between two nodes."""
        if source_id not in self._node_cache or target_id not in self._node_cache:
            return
            
        if not self.graph.has_edge(source_id, target_id):
            self.graph.add_edge(
                source_id, 
                target_id, 
                type=rel_type,
                **(properties or {})
            )
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Get a node by ID."""
        return self._node_cache.get(node_id)
    
    def find_nodes(self, query: str, limit: int = 10) -> List[Node]:
        """
        Find nodes matching a query string.
        
        This is a simple keyword-based search. For production use, consider
        using vector embeddings for semantic search.
        """
        query = query.lower()
        results = []
        
        for node in self._node_cache.values():
            # Check node name and type
            if (query in node.name.lower() or 
                query in node.type.lower() or
                any(query in str(v).lower() for v in node.properties.values() if v)):
                results.append(node)
                if len(results) >= limit:
                    break
                    
        return results
    
    def get_neighbors(
        self, 
        node_id: str, 
        depth: int = 1,
        rel_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get neighbors of a node up to a specified depth.
        
        Args:
            node_id: ID of the node to get neighbors for
            depth: Maximum depth to traverse
            rel_types: Optional list of relationship types to include
            
        Returns:
            Dictionary with 'nodes' and 'edges' keys
        """
        if node_id not in self._node_cache:
            return {'nodes': [], 'edges': []}
            
        visited = {node_id}
        nodes = {node_id: self._node_cache[node_id]}
        edges = []
        
        # Use BFS to find all nodes within depth
        queue = [(node_id, 0)]
        
        while queue:
            current_id, current_depth = queue.pop(0)
            
            if current_depth >= depth:
                continue
                
            for neighbor_id, edge_data in self.graph[current_id].items():
                # Skip if we've already visited this node
                if neighbor_id in visited:
                    continue
                    
                # Skip if relationship type is filtered out
                if rel_types and edge_data.get('type') not in rel_types:
                    continue
                    
                visited.add(neighbor_id)
                nodes[neighbor_id] = self._node_cache[neighbor_id]
                edges.append((current_id, neighbor_id, edge_data))
                queue.append((neighbor_id, current_depth + 1))
                
        return {
            'nodes': nodes,
            'edges': edges
        }
    
    def to_networkx(self) -> nx.DiGraph:
        """Convert to a NetworkX DiGraph."""
        return self.graph
    
    def save_graph(self, path: str) -> None:
        """Save the graph to a file."""
        data = {
            'nodes': [asdict(node) for node in self._node_cache.values()],
            'edges': [
                {
                    'source': u,
                    'target': v,
                    **d
                }
                for u, v, d in self.graph.edges(data=True)
            ]
        }
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    @classmethod
    def load_graph(cls, path: str) -> 'WHINTGraph':
        """Load a graph from a file."""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        graph = cls()
        
        # Add nodes
        for node_data in data.get('nodes', []):
            node = Node.from_dict(node_data)
            graph._node_cache[node.id] = node
            graph.graph.add_node(node.id, **asdict(node))
            
        # Add edges
        for edge in data.get('edges', []):
            graph.graph.add_edge(
                edge['source'],
                edge['target'],
                **{k: v for k, v in edge.items() if k not in ['source', 'target']}
            )
            
        return graph
