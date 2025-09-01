#!/usr/bin/env python3
"""
Q&A Session Analyzer - Helps verify answer accuracy and analyze patterns
"""

import json
from pathlib import Path
from datetime import datetime
import pandas as pd

def analyze_qa_sessions():
    """Analyze Q&A sessions for accuracy verification"""
    
    runs_dir = Path("runs")
    if not runs_dir.exists():
        print("❌ No runs directory found. Run some questions first!")
        return
    
    # Load JSONL data
    jsonl_file = runs_dir / "runs.jsonl"
    if not jsonl_file.exists():
        print("❌ No Q&A sessions found. Ask some questions first!")
        return
    
    sessions = []
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                sessions.append(json.loads(line))
    
    print(f"📊 Found {len(sessions)} Q&A sessions\n")
    
    # Analyze patterns
    print("=== Q&A SESSION ANALYSIS ===\n")
    
    # 1. Session overview
    print("1. SESSION OVERVIEW:")
    for i, session in enumerate(sessions, 1):
        timestamp = session.get('timestamp', 'N/A')
        source = session.get('meta', {}).get('source', 'N/A')
        model = session.get('model', 'N/A')
        question = session.get('question', '')[:50] + "..." if len(session.get('question', '')) > 50 else session.get('question', '')
        
        print(f"   Q&A #{i}: {timestamp} | {source} | {model}")
        print(f"   Q: {question}")
        print()
    
    # 2. Data source analysis
    print("2. DATA SOURCE ANALYSIS:")
    source_counts = {}
    for session in sessions:
        source = session.get('meta', {}).get('source', 'Unknown')
        source_counts[source] = source_counts.get(source, 0) + 1
    
    for source, count in source_counts.items():
        print(f"   {source}: {count} sessions")
    print()
    
    # 3. Model usage analysis
    print("3. MODEL USAGE ANALYSIS:")
    model_counts = {}
    for session in sessions:
        model = session.get('model', 'Unknown')
        model_counts[model] = model_counts.get(model, 0) + 1
    
    for model, count in model_counts.items():
        print(f"   {model}: {count} sessions")
    print()
    
    # 4. Data validation summary
    print("4. DATA VALIDATION SUMMARY:")
    for i, session in enumerate(sessions, 1):
        meta = session.get('meta', {})
        source = meta.get('source', 'N/A')
        
        if source == 'assets':
            total = meta.get('total', 'N/A')
            filtered = meta.get('filtered', 'N/A')
            file = meta.get('file', 'N/A')
            print(f"   Q&A #{i}: {file} | Total: {total} | Filtered: {filtered}")
        
        elif source == 'live_api':
            endpoint = meta.get('endpoint', 'N/A')
            items = meta.get('raw_items', 'N/A')
            print(f"   Q&A #{i}: {endpoint} | Items: {items}")
        
        elif source == 'cache':
            print(f"   Q&A #{i}: Cached response")
    
    print()
    
    # 5. Accuracy verification checklist
    print("5. ACCURACY VERIFICATION CHECKLIST:")
    print("   For each Q&A session, verify:")
    print("   □ Question intent matches the data source")
    print("   □ Filtering logic is appropriate")
    print("   □ Data counts are reasonable")
    print("   □ Sample data looks correct")
    print("   □ Response matches expectations")
    print()

def show_qa_session(session_number):
    """Show details of a specific Q&A session"""
    
    runs_dir = Path("runs")
    jsonl_file = runs_dir / "runs.jsonl"
    
    if not jsonl_file.exists():
        print("❌ No Q&A sessions found!")
        return
    
    sessions = []
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                sessions.append(json.loads(line))
    
    if session_number < 1 or session_number > len(sessions):
        print(f"❌ Invalid session number. Available: 1-{len(sessions)}")
        return
    
    session = sessions[session_number - 1]
    
    print(f"=== Q&A SESSION #{session_number} ===\n")
    print(f"Timestamp: {session.get('timestamp', 'N/A')}")
    print(f"Model: {session.get('model', 'N/A')}")
    print(f"Source: {session.get('meta', {}).get('source', 'N/A')}")
    print()
    
    print("QUESTION:")
    print(session.get('question', 'N/A'))
    print()
    
    print("ANSWER:")
    if 'answer_file' in session:
        answer_file = Path(session['answer_file'])
        if answer_file.exists():
            with open(answer_file, "r", encoding="utf-8") as f:
                print(f.read())
        else:
            print(f"Answer file not found: {answer_file}")
    else:
        print(session.get('answer', 'N/A'))
    print()
    
    print("METADATA:")
    meta = session.get('meta', {})
    for key, value in meta.items():
        print(f"  {key}: {value}")

def validate_data_consistency():
    """Check for data consistency across sessions"""
    
    runs_dir = Path("runs")
    jsonl_file = runs_dir / "runs.jsonl"
    
    if not jsonl_file.exists():
        print("❌ No Q&A sessions found!")
        return
    
    sessions = []
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                sessions.append(json.loads(line))
    
    print("=== DATA CONSISTENCY CHECK ===\n")
    
    # Check for same questions with different answers
    question_answers = {}
    for i, session in enumerate(sessions, 1):
        question = session.get('question', '').lower().strip()
        answer = session.get('answer', '')
        
        if question in question_answers:
            print(f"⚠️  Potential inconsistency detected!")
            print(f"   Q&A #{question_answers[question]}: Same question as Q&A #{i}")
            print(f"   Question: {session.get('question', '')[:100]}...")
            print()
        else:
            question_answers[question] = i
    
    # Check data source consistency
    print("Data source usage:")
    source_counts = {}
    for session in sessions:
        source = session.get('meta', {}).get('source', 'Unknown')
        source_counts[source] = source_counts.get(source, 0) + 1
    
    for source, count in source_counts.items():
        print(f"   {source}: {count} sessions")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "show" and len(sys.argv) > 2:
            try:
                session_num = int(sys.argv[2])
                show_qa_session(session_num)
            except ValueError:
                print("❌ Invalid session number. Use: python qa_analyzer.py show <number>")
        elif sys.argv[1] == "validate":
            validate_data_consistency()
        else:
            print("Usage:")
            print("  python qa_analyzer.py                    # Show analysis")
            print("  python qa_analyzer.py show <number>      # Show specific session")
            print("  python qa_analyzer.py validate           # Check consistency")
    else:
        analyze_qa_sessions()
