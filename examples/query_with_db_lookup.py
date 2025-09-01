"""
Example: Query all_data_sample.json with db_lookup

Loads data from assets/attached_assets/all_data_sample.json, normalizes it, and runs db_lookup
with user-provided questions or default examples.

Usage:
  python examples/query_with_db_lookup.py
  python examples/query_with_db_lookup.py --question "List all interfaces related to SAP"
"""
import json
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add project root to path so we can import from src/ and methods/
sys.path.insert(0, str(Path(__file__).parent.parent))

from methods import db_lookup


def load_sample_data() -> List[Dict[str, Any]]:
    """Load and return the sample data from assets/attached_assets/all_data_sample.json"""
    sample_path = Path(__file__).parent.parent / "assets" / "attached_assets" / "all_data_sample.json"
    if not sample_path.exists():
        raise FileNotFoundError(f"Sample data not found at {sample_path}")
    
    with open(sample_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if isinstance(data, dict) and 'data' in data:
        return data['data']
    return data


def normalize_for_db_lookup(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize WHINT records to the schema expected by db_lookup.
    
    Adjust the field mappings based on your actual data structure.
    """
    normalized = []
    for r in records or []:
        # Extract fields based on your actual JSON structure
        # Adjust these based on what's in all_data_sample.json
        item = {
            "interface_name": r.get("name") or r.get("interface_name"),
            "type": r.get("type") or r.get("interface_type"),
            # Try common field names for sender/receiver
            "sender": r.get("sender") or r.get("sender_name") or 
                     (r.get("sender_info", {}) if isinstance(r.get("sender_info"), dict) else {}).get("name"),
            "receiver": r.get("receiver") or r.get("receiver_name") or 
                       (r.get("receiver_info", {}) if isinstance(r.get("receiver_info"), dict) else {}).get("name"),
            # Keep full record for nested lookups
            "inventory": r,
        }
        normalized.append(item)
    return normalized


def main(question: Optional[str] = None):
    # Load and normalize data
    print("Loading sample data...")
    records = load_sample_data()
    print(f"Loaded {len(records)} records")
    
    print("Normalizing for db_lookup...")
    normalized = normalize_for_db_lookup(records)
    
    # Example prompts that work with the field_map in db_lookup.py
    default_questions = [
        "List all interfaces related to SAP.",
        "Extract all interface names, types, senders, and receivers from this data.",
        "List all interfaces where the sender or receiver is SAP.",
    ]
    
    # Use provided question or defaults
    questions = [question] if question else default_questions
    
    print("\nRunning db_lookup...")
    print("-" * 50)
    
    for q in questions:
        print(f"\nQuestion: {q}")
        print("-" * 20)
        
        # Run db_lookup for this question
        summaries, meta = db_lookup.run(
            query=q,
            data=normalized,
            prompt_templates=[q],  # Use the question as the prompt
            save_dir="knowledge_summaries",
        )
        
        # Print the summary for this question
        print(summaries.get(q, "No results found."))
        print("-" * 50)
    
    print(f"\nFull results saved to: {meta.get('summary_file', 'knowledge_summaries/...')}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Query sample data with db_lookup")
    parser.add_argument("--question", "-q", type=str, help="Question to ask about the data")
    args = parser.parse_args()
    
    main(question=args.question)
