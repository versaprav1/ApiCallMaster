#!/usr/bin/env python3
"""
Test script to verify filtering logic
"""

import json
from pathlib import Path

def test_filtering():
    # Load sample data - prioritize flattened interfaces
    project_root = Path(__file__).resolve().parent
    assets_dir = project_root / "assets" / "attached_assets"
    
    # Try flattened interfaces first
    sample_file = assets_dir / "flattened_interfaces_20250820_112523.json"
    if not sample_file.exists():
        # Fallback to all_data_sample
        sample_file = assets_dir / "all_data_sample.json"
    
    if not sample_file.exists():
        print(f"Sample file not found: {sample_file}")
        return
    
    with open(sample_file, "r", encoding="utf-8") as f:
        raw = json.load(f)
    
    # Handle different file structures
    if isinstance(raw, list):
        # Flattened interfaces file - direct array
        records = raw
    elif isinstance(raw, dict) and "data" in raw:
        # All_data file - has data field
        records = raw["data"]
    else:
        # Fallback
        records = raw if isinstance(raw, list) else []
    print(f"Total interfaces loaded: {len(records)}")
    
    # Test different filtering scenarios
    test_questions = [
        "Show me SAP interfaces",
        "List all MuleSoft APIs",
        "Show active interfaces",
        "What interfaces are there?",
        "List all interfaces"
    ]
    
    for question in test_questions:
        print(f"\n--- Testing: '{question}' ---")
        
        question_lower = question.lower()
        filtered_records = records
        
        # Apply the same filtering logic as in the app
        if any(kw in question_lower for kw in ["sap", "sap "]):
            filtered_records = [r for r in records if any(sap_term in str(r.get("interface_name", r.get("name", ""))).lower() or 
                                                        sap_term in str(r.get("flow_description", r.get("description", ""))).lower() or
                                                        sap_term in str(r.get("sender_name", "")).lower() or
                                                        sap_term in str(r.get("receiver_name", "")).lower() or
                                                        sap_term in str(r.get("flow_name", "")).lower()
                                                        for sap_term in ["sap", "erp", "hana"])]
            print(f"🔍 Filtered for SAP-related interfaces: {len(filtered_records)} found")
        
        elif any(kw in question_lower for kw in ["mule", "mulesoft"]):
            filtered_records = [r for r in records if any(mule_term in str(r.get("interface_name", r.get("name", ""))).lower() or 
                                                        mule_term in str(r.get("flow_description", r.get("description", ""))).lower() or
                                                        mule_term in str(r.get("type_label", r.get("type", ""))).lower() or
                                                        mule_term in str(r.get("flow_name", "")).lower()
                                                        for mule_term in ["mule", "mulesoft", "api"])]
            print(f"🔍 Filtered for MuleSoft-related interfaces: {len(filtered_records)} found")
        
        elif any(kw in question_lower for kw in ["active", "running", "enabled"]):
            filtered_records = [r for r in records if str(r.get("status", "")).lower() in ["active", "running", "enabled", "true"]]
            print(f"🔍 Filtered for active interfaces: {len(filtered_records)} found")
        
        elif any(kw in question_lower for kw in ["inactive", "stopped", "disabled"]):
            filtered_records = [r for r in records if str(r.get("status", "")).lower() in ["inactive", "stopped", "disabled", "false"]]
            print(f"🔍 Filtered for inactive interfaces: {len(filtered_records)} found")
        
        # If no specific filters applied and user didn't explicitly ask for "all", limit results
        elif not any(kw in question_lower for kw in ["all interfaces", "every interface", "complete list"]):
            # Default to showing first 100 interfaces unless user specifically asks for all
            filtered_records = records[:100]
            print(f"🔍 Showing first 100 interfaces (use 'all interfaces' to see complete list)")
        
        # Show sample of filtered results
        if filtered_records:
            print("Sample results:")
            for i, record in enumerate(filtered_records[:3]):
                name = record.get('interface_name', record.get('name', 'N/A'))
                type_info = record.get('type_label', record.get('type', 'N/A'))
                print(f"  {i+1}. {name} - {type_info}")
            if len(filtered_records) > 3:
                print(f"  ... and {len(filtered_records) - 3} more")

if __name__ == "__main__":
    test_filtering()
