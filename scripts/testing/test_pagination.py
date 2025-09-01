#!/usr/bin/env python3
"""
Test script to verify pagination logic
"""

import streamlit as st
import pandas as pd

def test_pagination():
    st.title("Pagination Test")
    
    # Create sample data
    sample_data = [{"id": i, "name": f"Interface {i}", "type": f"Type {i % 5}"} for i in range(1, 4851)]
    df = pd.DataFrame(sample_data)
    
    st.info(f"Total records: {len(df)}")
    
    # Initialize session state for pagination if not exists
    if 'pagination_page_size' not in st.session_state:
        st.session_state.pagination_page_size = 100
    if 'pagination_page' not in st.session_state:
        st.session_state.pagination_page = 1
    
    # Page size selector
    page_size = st.selectbox(
        "Page size", 
        [50, 100, 200, 500], 
        index=[50, 100, 200, 500].index(st.session_state.pagination_page_size) if st.session_state.pagination_page_size in [50, 100, 200, 500] else 1,
        key="page_size_selector"
    )
    
    # Update session state if page size changed
    if page_size != st.session_state.pagination_page_size:
        st.session_state.pagination_page_size = page_size
        st.session_state.pagination_page = 1  # Reset to first page when changing page size
    
    total = len(df)
    max_pages = max((total - 1) // page_size + 1, 1)
    
    # Ensure current page is within valid range
    if st.session_state.pagination_page > max_pages:
        st.session_state.pagination_page = 1
    
    # Page number input
    page = st.number_input(
        "Page", 
        min_value=1, 
        max_value=max_pages, 
        value=st.session_state.pagination_page,
        key="page_number_input"
    )
    
    # Update session state with current page
    st.session_state.pagination_page = page
    
    start = (page - 1) * page_size
    end = min(start + page_size, total)
    
    # Display pagination info
    st.info(f"Showing {start + 1}-{end} of {total} interfaces (Page {page} of {max_pages})")
    
    # Navigation buttons
    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
    with col1:
        if st.button("⏮️ First", disabled=page==1):
            st.session_state.pagination_page = 1
            st.rerun()
    with col2:
        if st.button("◀️ Previous", disabled=page==1):
            st.session_state.pagination_page = page - 1
            st.rerun()
    with col3:
        if st.button("Next ▶️", disabled=page==max_pages):
            st.session_state.pagination_page = page + 1
            st.rerun()
    with col4:
        if st.button("⏭️ Last", disabled=page==max_pages):
            st.session_state.pagination_page = max_pages
            st.rerun()
    
    # Display current page data
    st.dataframe(df.iloc[start:end], use_container_width=True)
    
    # Debug info
    with st.expander("Debug Info"):
        st.write(f"Session state page size: {st.session_state.pagination_page_size}")
        st.write(f"Session state page: {st.session_state.pagination_page}")
        st.write(f"Current page size: {page_size}")
        st.write(f"Current page: {page}")
        st.write(f"Max pages: {max_pages}")

if __name__ == "__main__":
    test_pagination()
