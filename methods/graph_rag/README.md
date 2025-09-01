# WHINT Graph RAG

A graph-based Retrieval-Augmented Generation (RAG) system for WHINT data. This module allows you to:

- Build a knowledge graph from WHINT API responses
- Query the graph using natural language
- Get intelligent responses using LLM augmentation

## Features

- **Graph Construction**: Automatically builds a knowledge graph from WHINT data
- **Semantic Search**: Find relevant nodes using natural language queries
- **Relationship Exploration**: Traverse relationships between entities
- **LLM Integration**: Generate human-readable responses using OpenAI's models
- **Persistence**: Save and load graph state

## Installation

1. Install the required packages:

```bash
pip install networkx langchain openai
```

2. Set your OpenAI API key:

```bash
export OPENAI_API_KEY='your-api-key-here'
```

## Quick Start

```python
from methods.graph_rag import WHINTGraph, WHINTGraphRAG
import json

# Load your WHINT data
with open('path/to/whint_data.json', 'r') as f:
    data = json.load(f)

# Initialize the graph and RAG system
graph = WHINTGraph()
for item in data:
    graph._process_item(item)

rag = WHINTGraphRAG(graph)

# Query the system
response = rag.query("List all interfaces related to SAP")
print(response)
```

## Running the Example

1. Make sure you have the sample data in `assets/attached_assets/all_data_sample.json`
2. Run the example script:

```bash
python -m methods.graph_rag.example
```

This will start an interactive session where you can ask questions about the data.

## Advanced Usage

### Saving and Loading

```python
# Save the graph and RAG state
rag.save('graph_rag_data')

# Later, load it back
from methods.graph_rag import WHINTGraphRAG
rag = WHINTGraphRAG.load('graph_rag_data')
```

### Customizing the LLM

```python
from langchain.chat_models import ChatOpenAI

# Create a custom LLM instance
llm = ChatOpenAI(
    model_name="gpt-4",
    temperature=0.2,
    max_tokens=2000
)

# Use it with the RAG system
rag = WHINTGraphRAG(graph, llm=llm)
```

## API Reference

### WHINTGraph

The main graph class for storing and querying WHINT data.

**Methods:**
- `load_data(data_path)`: Load data from a JSON file
- `find_nodes(query, limit=10)`: Find nodes matching a query
- `get_neighbors(node_id, depth=1)`: Get neighbors of a node
- `save_graph(path)`: Save the graph to a file
- `load_graph(path)`: Load a graph from a file (class method)

### WHINTGraphRAG

The RAG system for querying the graph.

**Methods:**
- `query(question, use_llm=True)`: Query the system
- `retrieve_context(query, max_nodes=5)`: Get relevant context for a query
- `save(directory)`: Save the RAG system
- `load(directory)`: Load a saved RAG system (class method)

## License

This project is licensed under the terms of the MIT license.
