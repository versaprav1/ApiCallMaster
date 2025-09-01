#!/usr/bin/env python3
"""
SAP Interface Calculation Analysis
Shows exactly how the system calculates "120 SAP interfaces"
"""

import json
from pathlib import Path

def analyze_sap_calculation():
    """Analyze exactly how SAP interfaces are calculated"""
    
    # Load the flattened interfaces data
    assets_dir = Path("assets/attached_assets")
    flattened_file = assets_dir / "flattened_interfaces_20250820_112523.json"
    
    if not flattened_file.exists():
        print("❌ Flattened interfaces file not found!")
        return
    
    with open(flattened_file, "r", encoding="utf-8") as f:
        records = json.load(f)
    
    print(f"📊 Total interfaces in source: {len(records)}")
    print("=" * 60)
    
    # SAP filtering logic (exactly as in app.py)
    sap_terms = ["sap", "erp", "hana"]
    sap_interfaces = []
    
    print("🔍 SAP Filtering Logic:")
    print("Looking for interfaces where ANY of these terms appear in:")
    print("  - interface_name")
    print("  - flow_description") 
    print("  - sender_name")
    print("  - receiver_name")
    print("  - flow_name")
    print(f"Search terms: {sap_terms}")
    print()
    
    # Analyze each record
    for i, record in enumerate(records):
        interface_name = str(record.get("interface_name", record.get("name", ""))).lower()
        flow_description = str(record.get("flow_description", record.get("description", ""))).lower()
        sender_name = str(record.get("sender_name", "")).lower()
        receiver_name = str(record.get("receiver_name", "")).lower()
        flow_name = str(record.get("flow_name", "")).lower()
        
        # Check if any SAP term is found
        is_sap = False
        matched_fields = []
        matched_terms = []
        
        for sap_term in sap_terms:
            if sap_term in interface_name:
                is_sap = True
                matched_fields.append("interface_name")
                matched_terms.append(sap_term)
            if sap_term in flow_description:
                is_sap = True
                matched_fields.append("flow_description")
                matched_terms.append(sap_term)
            if sap_term in sender_name:
                is_sap = True
                matched_fields.append("sender_name")
                matched_terms.append(sap_term)
            if sap_term in receiver_name:
                is_sap = True
                matched_fields.append("receiver_name")
                matched_terms.append(sap_term)
            if sap_term in flow_name:
                is_sap = True
                matched_fields.append("flow_name")
                matched_terms.append(sap_term)
        
        if is_sap:
            sap_interfaces.append({
                'index': i,
                'interface_name': record.get("interface_name", record.get("name", "")),
                'matched_fields': list(set(matched_fields)),
                'matched_terms': list(set(matched_terms)),
                'sender_name': record.get("sender_name", ""),
                'receiver_name': record.get("receiver_name", ""),
                'flow_name': record.get("flow_name", "")
            })
    
    print(f"✅ SAP interfaces found: {len(sap_interfaces)}")
    print()
    
    # Show detailed breakdown
    print("📋 DETAILED BREAKDOWN:")
    print("-" * 60)
    
    # Count by matched terms
    term_counts = {}
    field_counts = {}
    
    for interface in sap_interfaces:
        for term in interface['matched_terms']:
            term_counts[term] = term_counts.get(term, 0) + 1
        for field in interface['matched_fields']:
            field_counts[field] = field_counts.get(field, 0) + 1
    
    print("Matches by search term:")
    for term, count in sorted(term_counts.items()):
        print(f"  '{term}': {count} interfaces")
    print()
    
    print("Matches by field:")
    for field, count in sorted(field_counts.items()):
        print(f"  {field}: {count} interfaces")
    print()
    
    # Show first 10 SAP interfaces with details
    print("🔍 FIRST 10 SAP INTERFACES (with matching details):")
    print("-" * 60)
    
    for i, interface in enumerate(sap_interfaces[:10], 1):
        print(f"{i:2d}. {interface['interface_name']}")
        print(f"     Matched terms: {', '.join(interface['matched_terms'])}")
        print(f"     Matched fields: {', '.join(interface['matched_fields'])}")
        print(f"     Sender: {interface['sender_name']}")
        print(f"     Receiver: {interface['receiver_name']}")
        print()
    
    if len(sap_interfaces) > 10:
        print(f"... and {len(sap_interfaces) - 10} more SAP interfaces")
    
    print("=" * 60)
    print("🎯 CALCULATION SUMMARY:")
    print(f"• Total interfaces in source: {len(records)}")
    print(f"• SAP interfaces found: {len(sap_interfaces)}")
    print(f"• Percentage: {(len(sap_interfaces)/len(records)*100):.1f}%")
    print()
    print("The system calculates '120 SAP interfaces' by:")
    print("1. Loading 194 total interfaces from flattened_interfaces_20250820_112523.json")
    print("2. Searching for 'sap', 'erp', or 'hana' in interface fields")
    print("3. Counting interfaces that match ANY of these terms")
    print("4. Result: 120 interfaces contain SAP-related terms")

def show_sample_sap_interfaces():
    """Show a sample of actual SAP interfaces"""
    
    assets_dir = Path("assets/attached_assets")
    flattened_file = assets_dir / "flattened_interfaces_20250820_112523.json"
    
    with open(flattened_file, "r", encoding="utf-8") as f:
        records = json.load(f)
    
    sap_terms = ["sap", "erp", "hana"]
    sap_interfaces = []
    
    for record in records:
        interface_name = str(record.get("interface_name", record.get("name", ""))).lower()
        flow_description = str(record.get("flow_description", record.get("description", ""))).lower()
        sender_name = str(record.get("sender_name", "")).lower()
        receiver_name = str(record.get("receiver_name", "")).lower()
        flow_name = str(record.get("flow_name", "")).lower()
        
        is_sap = any(sap_term in interface_name or sap_term in flow_description or 
                    sap_term in sender_name or sap_term in receiver_name or 
                    sap_term in flow_name for sap_term in sap_terms)
        
        if is_sap:
            sap_interfaces.append(record)
    
    print(f"📋 SAMPLE OF {len(sap_interfaces)} SAP INTERFACES:")
    print("=" * 80)
    
    for i, interface in enumerate(sap_interfaces[:20], 1):
        print(f"{i:2d}. {interface.get('interface_name', interface.get('name', 'N/A'))}")
        print(f"     Type: {interface.get('type_label', interface.get('type', 'N/A'))}")
        print(f"     Sender: {interface.get('sender_name', 'N/A')}")
        print(f"     Receiver: {interface.get('receiver_name', 'N/A')}")
        desc = interface.get('flow_description', interface.get('description', 'N/A'))
        if desc and desc != 'N/A':
            print(f"     Description: {desc[:100]}...")
        else:
            print(f"     Description: N/A")
        print()

if __name__ == "__main__":
    print("🔍 SAP INTERFACE CALCULATION ANALYSIS")
    print("=" * 60)
    print()
    
    analyze_sap_calculation()
    print()
    show_sample_sap_interfaces()
