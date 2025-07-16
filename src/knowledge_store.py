"""
Knowledge Storage System for WHINT API Responses
Caches processed chunk summaries to avoid reprocessing large datasets
"""

import json
import hashlib
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from pathlib import Path


class KnowledgeStore:
    """Manages cached knowledge from processed API responses"""
    
    def __init__(self, cache_dir: str = "knowledge_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.index_file = self.cache_dir / "index.json"
        self.max_age_days = 7  # Cache expires after 7 days
        
        # Load existing index
        self.index = self._load_index()
    
    def _load_index(self) -> Dict[str, Any]:
        """Load the cache index"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_index(self):
        """Save the cache index"""
        try:
            with open(self.index_file, 'w') as f:
                json.dump(self.index, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save cache index: {e}")
    
    def _generate_cache_key(self, query: Dict[str, Any], endpoint: str) -> str:
        """Generate a unique cache key for a query"""
        # Create a normalized query string for hashing
        query_str = json.dumps(query, sort_keys=True)
        cache_input = f"{endpoint}:{query_str}"
        return hashlib.md5(cache_input.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_entry: Dict[str, Any]) -> bool:
        """Check if a cache entry is still valid"""
        try:
            created_time = datetime.fromisoformat(cache_entry['created_at'])
            age = datetime.now() - created_time
            return age.days < self.max_age_days
        except Exception:
            return False
    
    def get_cached_response(self, query: Dict[str, Any], endpoint: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached response if available and valid"""
        cache_key = self._generate_cache_key(query, endpoint)
        
        if cache_key in self.index:
            cache_entry = self.index[cache_key]
            
            if self._is_cache_valid(cache_entry):
                # Load the cached data
                cache_file = self.cache_dir / f"{cache_key}.json"
                if cache_file.exists():
                    try:
                        with open(cache_file, 'r') as f:
                            cached_data = json.load(f)
                        
                        # Update last accessed time
                        cache_entry['last_accessed'] = datetime.now().isoformat()
                        self._save_index()
                        
                        return cached_data
                    except Exception as e:
                        print(f"Warning: Could not load cached data: {e}")
                        # Remove invalid cache entry
                        self._remove_cache_entry(cache_key)
            else:
                # Remove expired cache entry
                self._remove_cache_entry(cache_key)
        
        return None
    
    def store_response(self, query: Dict[str, Any], endpoint: str, 
                      raw_response: Dict[str, Any], processed_summary: str,
                      chunk_summaries: Optional[List[str]] = None) -> str:
        """Store a processed response in cache"""
        cache_key = self._generate_cache_key(query, endpoint)
        
        # Prepare cache data
        cache_data = {
            "query": query,
            "endpoint": endpoint,
            "raw_response_summary": {
                "total_items": len(raw_response.get('data', [])) if isinstance(raw_response, dict) and isinstance(raw_response.get('data'), list) else (len(raw_response) if isinstance(raw_response, list) else 0),
                "response_size_chars": len(json.dumps(raw_response)),
                "has_full_data": True
            },
            "processed_summary": processed_summary,
            "chunk_summaries": chunk_summaries or [],
            "created_at": datetime.now().isoformat(),
            "model_used": "cached_response"
        }
        
        try:
            # Save cache data
            cache_file = self.cache_dir / f"{cache_key}.json"
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            
            # Update index
            self.index[cache_key] = {
                "query_hash": cache_key,
                "endpoint": endpoint,
                "created_at": cache_data["created_at"],
                "last_accessed": cache_data["created_at"],
                "total_items": cache_data["raw_response_summary"]["total_items"],
                "summary_preview": processed_summary[:200] + "..." if len(processed_summary) > 200 else processed_summary
            }
            
            self._save_index()
            return cache_key
            
        except Exception as e:
            print(f"Warning: Could not cache response: {e}")
            return ""
    
    def _remove_cache_entry(self, cache_key: str):
        """Remove a cache entry"""
        try:
            # Remove from index
            if cache_key in self.index:
                del self.index[cache_key]
                self._save_index()
            
            # Remove cache file
            cache_file = self.cache_dir / f"{cache_key}.json"
            if cache_file.exists():
                cache_file.unlink()
        except Exception as e:
            print(f"Warning: Could not remove cache entry: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_entries = len(self.index)
        valid_entries = 0
        total_items_cached = 0
        
        for entry in self.index.values():
            if self._is_cache_valid(entry):
                valid_entries += 1
                total_items_cached += entry.get('total_items', 0)
        
        cache_size_mb = 0
        try:
            for file in self.cache_dir.glob("*.json"):
                cache_size_mb += file.stat().st_size / (1024 * 1024)
        except Exception:
            pass
        
        return {
            "total_entries": total_entries,
            "valid_entries": valid_entries,
            "expired_entries": total_entries - valid_entries,
            "total_items_cached": total_items_cached,
            "cache_size_mb": round(cache_size_mb, 2),
            "cache_directory": str(self.cache_dir)
        }
    
    def cleanup_expired(self) -> int:
        """Remove expired cache entries"""
        expired_count = 0
        expired_keys = []
        
        for cache_key, entry in self.index.items():
            if not self._is_cache_valid(entry):
                expired_keys.append(cache_key)
        
        for cache_key in expired_keys:
            self._remove_cache_entry(cache_key)
            expired_count += 1
        
        return expired_count
    
    def search_cache(self, search_term: str) -> List[Dict[str, Any]]:
        """Search cached entries by summary content"""
        results = []
        search_term_lower = search_term.lower()
        
        for cache_key, entry in self.index.items():
            if not self._is_cache_valid(entry):
                continue
            
            # Search in summary preview
            if search_term_lower in entry.get('summary_preview', '').lower():
                results.append({
                    "cache_key": cache_key,
                    "endpoint": entry.get('endpoint'),
                    "created_at": entry.get('created_at'),
                    "total_items": entry.get('total_items'),
                    "summary_preview": entry.get('summary_preview')
                })
        
        # Sort by creation date (newest first)
        results.sort(key=lambda x: x['created_at'], reverse=True)
        return results
    
    def get_similar_queries(self, current_query: Dict[str, Any], endpoint: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar cached queries"""
        current_entity = current_query.get('query', {}).get('entity', '')
        current_fields = set(current_query.get('query', {}).get('fields', []))
        
        similar = []
        
        for cache_key, entry in self.index.items():
            if not self._is_cache_valid(entry) or entry.get('endpoint') != endpoint:
                continue
            
            # Load cached query for comparison
            try:
                cache_file = self.cache_dir / f"{cache_key}.json"
                if cache_file.exists():
                    with open(cache_file, 'r') as f:
                        cached_data = json.load(f)
                    
                    cached_query = cached_data.get('query', {})
                    cached_entity = cached_query.get('query', {}).get('entity', '')
                    cached_fields = set(cached_query.get('query', {}).get('fields', []))
                    
                    # Calculate similarity
                    if cached_entity == current_entity:
                        field_overlap = len(current_fields & cached_fields) / max(len(current_fields | cached_fields), 1)
                        
                        similar.append({
                            "cache_key": cache_key,
                            "similarity": field_overlap,
                            "summary_preview": entry.get('summary_preview'),
                            "created_at": entry.get('created_at'),
                            "total_items": entry.get('total_items')
                        })
            except Exception:
                continue
        
        # Sort by similarity and limit results
        similar.sort(key=lambda x: x['similarity'], reverse=True)
        return similar[:limit]