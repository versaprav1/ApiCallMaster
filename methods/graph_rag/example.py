"""
Example usage of the WHINT Graph RAG system.

This script demonstrates how to:
1. Load WHINT data into a knowledge graph
2. Query the graph using natural language
3. Get structured responses using RAG
"""
import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import our Graph RAG implementation
from methods.graph_rag import WHINTGraph, WHINTGraphRAG

def load_sample_data() -> List[Dict[str, Any]]:
    """Load sample data from the assets directory."""
    sample_path = Path(__file__).parent.parent.parent / "assets" / "attached_assets" / "all_data_sample.json"
    if not sample_path.exists():
        raise FileNotFoundError(f"Sample data not found at {sample_path}")
    
    with open(sample_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if isinstance(data, dict) and 'data' in data:
        return data['data']
    return data

def initialize_graph_rag(data: List[Dict[str, Any]]) -> WHINTGraphRAG:
    """
    Initialize the Graph RAG system with sample data.
    
    Args:
        data: List of WHINT data records
        
    Returns:
        Initialized WHINTGraphRAG instance
    """
    print("Initializing WHINT Graph...")
    graph = WHINTGraph()
    
    # Process each item in the data
    print(f"Processing {len(data)} records...")
    for item in data:
        graph._process_item(item)
    
    print("Graph created with:")
    print(f"- {len(graph._node_cache)} nodes")
    print(f"- {graph.graph.number_of_edges()} edges")
    
    # Initialize RAG system
    print("\nInitializing RAG system...")
    rag = WHINTGraphRAG(graph)
    
    # Check if LLM is available
    if rag.chain is None:
        print("\nWarning: LLM integration is not available. Install langchain and openai for better responses.")
        print("Falling back to simple keyword matching.")
    
    return rag

def interactive_query(rag: WHINTGraphRAG) -> None:
    """Run an interactive query loop."""
    print("\n" + "="*60)
    print("WHINT Graph RAG System")
    print("Type 'exit' to quit")
    print("="*60 + "\n")
    
    while True:
        try:
            # Get user input
            query = input("\nYour question about the WHINT data: ").strip()
            
            # Check for exit command
            if query.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
                
            if not query:
                continue
                
            # Process the query
            print("\n" + "-"*60)
            print(f"Query: {query}")
            print("-"*60)
            
            # Get response
            response = rag.query(query)
            
            # Print response
            print("\nResponse:")
            print("-"*60)
            print(response)
            print("-"*60)
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
            continue

def main():
    """Main function to run the example."""
    try:
        # Load sample data
        print("Loading sample data...")
        data = load_sample_data()
        print(f"Loaded {len(data)} records")
        
        # Initialize the Graph RAG system
        rag = initialize_graph_rag(data)
        
        # Save the graph for future use
        save_dir = Path("graph_rag_data")
        save_dir.mkdir(exist_ok=True)
        rag.save(save_dir)
        print(f"\nSaved graph to {save_dir}/")
        
        # Run interactive query loop
        interactive_query(rag)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
