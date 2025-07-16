import streamlit as st
import os
import requests
import json
from typing import Dict, Any, Optional
from openai import OpenAI
import base64
from pathlib import Path
from src.llm_helper import get_available_providers, get_best_available_model, generate_llm_response, should_use_chunking
from src.knowledge_store import KnowledgeStore
from src.llm_providers import LLMProviderManager
from dotenv import load_dotenv
import re
load_dotenv()
# Page config
st.set_page_config(
    page_title="WHINT API AI Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def load_credentials_from_sources():
    """Load credentials from multiple sources in priority order"""
    credentials = {}
    
    # Priority 1: Environment variables
    if os.getenv('WHINT_API_BASE_URL'):
        credentials = {
            'api_url': os.getenv('WHINT_API_BASE_URL'),
            'api_key': os.getenv('WHINT_API_X_API_KEY'),
            'username': os.getenv('WHINT_USERNAME'),
            'password': os.getenv('WHINT_PASSWORD'),
            'openai_key': os.getenv('OPENAI_API_KEY')
        }
    
    # Priority 2: Streamlit secrets
    try:
        if hasattr(st, 'secrets') and 'whint_api' in st.secrets:
            secrets_creds = {
                'api_url': st.secrets.get('whint_api', {}).get('base_url'),
                'api_key': st.secrets.get('whint_api', {}).get('x_api_key'),
                'username': st.secrets.get('whint_api', {}).get('username'),
                'password': st.secrets.get('whint_api', {}).get('password'),
                'openai_key': st.secrets.get('openai', {}).get('api_key')
            }
            if all(secrets_creds.values()):
                credentials = secrets_creds
    except Exception:
        pass
    
    # Priority 3: Local .env file (via python-dotenv)
    try:
        from dotenv import load_dotenv
        load_dotenv()
        if os.getenv('WHINT_API_BASE_URL'):
            credentials = {
                'api_url': os.getenv('WHINT_API_BASE_URL'),
                'api_key': os.getenv('WHINT_API_X_API_KEY'),
                'username': os.getenv('WHINT_USERNAME'),
                'password': os.getenv('WHINT_PASSWORD'),
                'openai_key': os.getenv('OPENAI_API_KEY')
            }
    except ImportError:
        pass
    
    return credentials

def save_credentials_to_local_file(credentials: Dict[str, Any]):
    """Save credentials to local .env file for persistence"""
    try:
        env_content = f"""# WHINT API Credentials - Auto-saved
WHINT_API_BASE_URL={credentials.get('api_url', '')}
WHINT_API_X_API_KEY={credentials.get('api_key', '')}
WHINT_USERNAME={credentials.get('username', '')}
WHINT_PASSWORD={credentials.get('password', '')}
OPENAI_API_KEY={credentials.get('openai_key', '')}
GEMINI_API_KEY={credentials.get('gemini_key', '')}
ANTHROPIC_API_KEY={credentials.get('anthropic_key', '')}
GROQ_API_KEY={credentials.get('groq_key', '')}
OPENROUTER_API_KEY={credentials.get('openrouter_key', '')}
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        return True
    except Exception:
        return False

def initialize_session_state():
    """Initialize session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'credentials' not in st.session_state:
        # Try to load from persistent sources
        stored_credentials = load_credentials_from_sources()
        if stored_credentials and all(stored_credentials.values()):
            st.session_state.credentials = stored_credentials
            st.session_state.authenticated = True
        else:
            st.session_state.credentials = {}
    if 'credential_source' not in st.session_state:
        st.session_state.credential_source = None
    if 'selected_model' not in st.session_state:
        st.session_state.selected_model = None
    if 'knowledge_store' not in st.session_state:
        st.session_state.knowledge_store = KnowledgeStore()
    if 'llm_manager' not in st.session_state:
        st.session_state.llm_manager = LLMProviderManager()

def validate_credentials(api_url: Optional[str], api_key: Optional[str], username: Optional[str], password: Optional[str]) -> tuple[bool, str]:
    """Test API credentials with detailed error reporting"""
    if not all([api_url, api_key, username, password]):
        return False, "Missing required credentials"
    
    # Cast to strings for type safety
    api_url_str = str(api_url)
    api_key_str = str(api_key)
    username_str = str(username)
    password_str = str(password)
    
    try:
        # Test 1: Check if API URL is reachable
        try:
            base_response = requests.get(api_url_str, timeout=5)
        except requests.exceptions.ConnectionError:
            return False, "❌ API URL unreachable - Check your network connection or API base URL"
        except requests.exceptions.Timeout:
            return False, "❌ API URL timeout - Server not responding"
        except Exception as e:
            return False, f"❌ API URL error: {str(e)}"
        
        # Test 2: Try with correct WHINT API structure
        headers = {
            'x-api-key': api_key_str,
            'Content-Type': 'application/json'
        }
        
        test_query = {
            "query": {
                "entity": "inventory",
                "fields": ["id"],
                "limit": 1
            }
        }
        
        response = requests.post(
            f"{api_url_str}/interfaces",
            headers=headers,
            auth=(username_str, password_str),
            json=test_query,
            timeout=10
        )
        
        # Analyze response status codes
        if response.status_code == 401:
            if 'x-api-key' in response.text.lower() or 'api key' in response.text.lower():
                return False, "❌ X-API-Key is invalid - Check your API key"
            else:
                return False, "❌ Username/Password authentication failed - Check credentials"
        elif response.status_code == 403:
            return False, "❌ Access forbidden - Your account may not have API access permissions"
        elif response.status_code == 404:
            return False, "❌ API endpoint not found - Check your API base URL"
        elif response.status_code == 500:
            return False, "❌ Server error - WHINT API is experiencing issues"
        elif response.status_code in [200, 201]:
            return True, "✅ All credentials valid - Connection successful"
        else:
            return False, f"❌ Unexpected response (Status {response.status_code}): {response.text[:200]}"
            
    except requests.exceptions.Timeout:
        return False, "❌ Request timeout - API server not responding"
    except requests.exceptions.ConnectionError:
        return False, "❌ Connection failed - Check network or API URL"
    except Exception as e:
        return False, f"❌ Connection test failed: {str(e)}"

def create_api_query(user_question: str, selected_model: Optional[str] = None) -> Dict[str, Any]:
    """Use selected LLM provider to translate user question to WHINT API query"""
    try:
        # Get LLM manager and update environment variables
        llm_manager = st.session_state.llm_manager
        credentials = st.session_state.get('credentials', {})
        
        # Set environment variables for LLM providers
        if credentials.get('openai_key'):
            os.environ['OPENAI_API_KEY'] = credentials['openai_key']
        if credentials.get('gemini_key'):
            os.environ['GEMINI_API_KEY'] = credentials['gemini_key']
        if credentials.get('anthropic_key'):
            os.environ['ANTHROPIC_API_KEY'] = credentials['anthropic_key']
        if credentials.get('groq_key'):
            os.environ['GROQ_API_KEY'] = credentials['groq_key']
        if credentials.get('openrouter_key'):
            os.environ['OPENROUTER_API_KEY'] = credentials['openrouter_key']
        
        # Reinitialize clients with new environment variables
        llm_manager.initialize_clients()
        
        # Determine which model to use
        if selected_model == "Auto-select best model" or not selected_model:
            # Auto-select based on available models
            available_models = llm_manager.get_available_models()
            if not available_models:
                raise Exception("No LLM providers available. Please add API keys in credentials.")
            
            # Prefer high-context models for query translation
            high_context = llm_manager.get_high_context_models(min_context=100000)
            if high_context:
                model_name = next(iter(high_context.keys()))
            else:
                model_name = next(iter(available_models.keys()))
        else:
            model_name = selected_model
        
        system_prompt = """You are an expert at creating WHINT Integration Cockpit API queries. 

        CRITICAL: Always create TARGETED queries with type filtering for better performance and correct endpoint routing.

        INVENTORY TYPES (ID: Name):
        SAP Types: 14(SAP_ODATA), 15(SAP_SOAP), 16(SAP_EVENTMESH), 17(SAP_IDOC), 18(SAP_IS_APIM), 19(SAP_IS_CI), 20(SAP_PO)
        MULE Types: 0(MULE_API), 1(MULE_APP)
        AZURE Types: 3(AZURE_APIM), 4(AZURE_EVENTGRID), 5(AZURE_LA_CON), 6(AZURE_LA_STD), 7(AZURE_SB_QUEUE), 8(AZURE_SB_TOPIC)
        OTHER Types: 2(APIM), 9(BACKEND), 10(BROKER), 11(ESB), 12(OTHER), 13(PLANNED), 21(EAM)

        IMPORTANT QUERY RULES:
        1. ALWAYS add type filtering when user mentions specific technologies (SAP, MULE, AZURE, APIM)
        2. Use "in" operator with arrays for multiple types: "in": ["14", "15", "16", "17", "18", "19", "20"]
        3. Use "eq" operator for single type: "eq": "14"
        4. This enables correct endpoint routing (/sap, /mule, /azure, /apim endpoints)
        5. For mixed/general queries, use default /interfaces endpoint
        6. Always include relevant fields: name, sender_name, receiver_name, description, type

        QUERY EXAMPLES:

        For "Show me SAP interfaces":
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "option": 1,
              "conditions": [
                {
                  "field": {
                    "name": "type",
                    "in": ["14", "15", "16", "17", "18", "19", "20"]
                  }
                }
              ]
            }],
            "limit": 300
          }
        }

        For "Find MULE applications":
        {
          "query": {
            "entity": "inventory", 
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "option": 1,
              "conditions": [
                {
                  "field": {
                    "name": "type",
                    "in": ["0", "1"]
                  }
                }
              ]
            }],
            "limit": 300
          }
        }

        For "Show me Azure interfaces":
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "option": 1,
              "conditions": [
                {
                  "field": {
                    "name": "type",
                    "in": ["3", "4", "5", "6", "7", "8"]
                  }
                }
              ]
            }],
            "limit": 300
          }
        }

        For "Find APIM interfaces":
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "option": 1,
              "conditions": [
                {
                  "field": {
                    "name": "type",
                    "eq": "2"
                  }
                }
              ]
            }],
            "limit": 300
          }
        }

        2. Search by name containing text:
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "option": 1,
              "conditions": [
                {
                  "field": {
                    "name": "name",
                    "like": "Connect"
                  }
                }
              ]
            }],
            "limit": 300,
            "offset": 0
          }
        }

        3. Get inventory with additional data (properties, metadata, tags):
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "with": [
              {
                "entity": "metadata",
                "fields": ["name", "value"]
              },
              {
                "entity": "properties",
                "fields": ["type_id", "value"]
              },
              {
                "entity": "tags"
              }
            ]
          }
        }

        4. Complex entity filtering (sender/receiver by datasource):
        {
          "query": {
            "entity": "inventory",
            "fields": ["name", "sender_name", "receiver_name", "description", "type"],
            "where": [{
              "conditions": [
                {
                  "entity": {
                    "name": "sender",
                    "predicates": [{
                      "conditions": [{
                        "field": {
                          "name": "data_source_id",
                          "like": "specific_id"
                        }
                      }]
                    }]
                  }
                }
              ]
            }]
          }
        }

        5. Get all log entries:
        {
          "query": {
            "entity": "logEntry"
          }
        }

        6. Get tasks with failed runs:
        {
          "query": {
            "entity": "task",
            "fields": [],
            "with": [
              {
                "entity": "runs",
                "where": [{
                  "option": 1,
                  "conditions": [
                    {
                      "field": {
                        "name": "successful",
                        "eq": "false"
                      }
                    }
                  ]
                }]
              }
            ]
          }
        }

        IMPORTANT RULES:
        - Always use "query" as the root key
        - Use "fields" not "select" 
        - Use "where" with "conditions" and "field" objects for filtering
        - Use "with" for including related entities
        - Field operators: "eq", "like", "ne", "gt", "lt", "gte", "lte"
        - For type filtering, use the numeric ID (e.g., 14 for SAP_ODATA)
        - Be specific - don't fetch all data if user asks for specific types

        QUERY GENERATION GUIDELINES:
        - If user asks about SAP: Use SAP types [14,15,16,17,18,19,20] → routes to /sap endpoint
        - If user asks about MULE: Use MULE types [0,1] → routes to /mule endpoint  
        - If user asks about AZURE: Use AZURE types [3,4,5,6,7,8] → routes to /azure endpoint
        - If user asks about APIM: Use APIM type [2] → routes to /apim endpoint
        - If user asks about BACKEND/OTHER: Use types [9,10,11,12,13,21] → default /interfaces endpoint
        - If user asks about mixed/general: No type filter → routes to /interfaces endpoint
        - Always use proper field names and WHINT API structure
        
        USER REQUEST: "{user_question}"
        
        Create a targeted JSON query following WHINT API structure. Include type filtering when appropriate.
        Return ONLY the JSON query, no explanations.

        Respond with ONLY the JSON query, no explanations."""
        
        response_text = llm_manager.generate_response(
            selected_model,
            system_prompt,
            user_question,
            temperature=0.1,
            max_tokens=2048
        )
        if response_text:
            result = parse_llm_response(response_text)
            if isinstance(result, dict) and not result.get("error"):
                return result
            else:
                st.error(f"Failed to parse LLM response as JSON. Raw response: {response_text}")
                print(f"Failed to parse LLM response as JSON. Raw response: {response_text}")
                return {}
        return {}
    except Exception as e:
        st.error(f"Failed to create API query: {str(e)}")
        return {}

def execute_api_query(query: Dict[str, Any], credentials: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """Execute query against WHINT API with type-specific endpoints"""
    try:
        headers = {
            'x-api-key': credentials['api_key'],
            'Content-Type': 'application/json'
        }
        
        # Determine endpoint based on query type
        endpoint = determine_api_endpoint(query, credentials['api_url'])
        
        # Display the actual endpoint being used
        st.info(f"🔗 API Endpoint: {endpoint}")
        
        response = requests.post(
            endpoint,
            headers=headers,
            auth=(credentials['username'], credentials['password']),
            json=query,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API request failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"API request error: {str(e)}")
        return None

def determine_api_endpoint(query: Dict[str, Any], base_url: str) -> str:
    """Determine the correct API endpoint based on query type"""
    # Type-specific endpoint mapping
    type_endpoints = {
        'sap': '/sap',
        'mule': '/mule', 
        'azure': '/azure',
        'apim': '/apim'
    }
    
    st.write("Debug - Query structure:", query)
    
    # Check if query is asking for specific types
    if 'query' in query and 'where' in query['query']:
        conditions = query['query']['where']
        st.write("Debug - Found where conditions:", conditions)
        
        for condition_group in conditions:
            st.write("Debug - Checking condition group:", condition_group)
            if 'conditions' in condition_group:
                for condition in condition_group['conditions']:
                    st.write("Debug - Checking condition:", condition)
                    if 'field' in condition and condition['field'].get('name') == 'type':
                        field_data = condition['field']
                        
                        # Handle "eq" operator (single type)
                        if 'eq' in field_data:
                            type_value = field_data['eq']
                            type_ids = [int(type_value)]
                            st.write(f"Debug - Found 'eq' type condition: {type_ids}")
                        
                        # Handle "in" operator (multiple types)
                        elif 'in' in field_data:
                            type_values = field_data['in']
                            type_ids = [int(t) for t in type_values]
                            st.write(f"Debug - Found 'in' type condition: {type_ids}")
                        
                        else:
                            continue
                        
                        # Determine endpoint based on type IDs
                        for type_id in type_ids:
                            # SAP types: 14-20
                            if 14 <= type_id <= 20:
                                endpoint = f"{base_url}/interfaces{type_endpoints['sap']}"
                                st.write(f"Debug - Type {type_id} is SAP, returning endpoint: {endpoint}")
                                return endpoint
                            # MULE types: 0-1
                            elif 0 <= type_id <= 1:
                                endpoint = f"{base_url}/interfaces{type_endpoints['mule']}"
                                st.write(f"Debug - Type {type_id} is MULE, returning endpoint: {endpoint}")
                                return endpoint
                            # AZURE types: 3-8  
                            elif 3 <= type_id <= 8:
                                endpoint = f"{base_url}/interfaces{type_endpoints['azure']}"
                                st.write(f"Debug - Type {type_id} is AZURE, returning endpoint: {endpoint}")
                                return endpoint
                            # APIM type: 2
                            elif type_id == 2:
                                endpoint = f"{base_url}/interfaces{type_endpoints['apim']}"
                                st.write(f"Debug - Type {type_id} is APIM, returning endpoint: {endpoint}")
                                return endpoint
    else:
        st.write("Debug - No 'where' conditions found in query")
    
    # Default endpoint for general queries
    default_endpoint = f"{base_url}/interfaces"
    st.write(f"Debug - Returning default endpoint: {default_endpoint}")
    return default_endpoint

def analyze_response(user_question: str, api_response: Dict[str, Any], openai_api_key: str) -> str:
    """Use LLMProviderManager to analyze API response and provide structured answer with chunking for large responses"""
    try:
        llm_manager = st.session_state.llm_manager
        selected_model = st.session_state.selected_model
        # Convert response to string for token estimation
        response_text = json.dumps(api_response, indent=2)
        # Calculate estimated tokens (rough estimate: 1 token ≈ 4 characters)
        estimated_tokens = len(response_text) // 4
        # If response is too large, process in chunks
        if estimated_tokens > 25000:  # Leave buffer for prompt and response
            return analyze_response_chunked(user_question, api_response, openai_api_key)
        system_prompt = """You are an expert at analyzing WHINT Integration Cockpit data.
        
        Analyze the API response and provide a clear, structured answer to the user's question.
        Focus on the key insights and present the information in an easy-to-understand format.
        
        If the data contains multiple items, summarize the key patterns and highlight important details.
        Use bullet points and clear sections to organize your response."""
        user_prompt = f"""
        User Question: {user_question}
        
        API Response: {response_text}
        
        Please analyze this data and provide a structured response to the user's question.
        """
        response_text = llm_manager.generate_response(
            selected_model,
            system_prompt,
            user_prompt,
            temperature=0.1,
            max_tokens=2048
        )
        return response_text or "No analysis available"
    except Exception as e:
        return f"Failed to analyze response: {str(e)}"


def analyze_response_chunked(user_question: str, api_response: Dict[str, Any], openai_api_key: str) -> str:
    """Process large API responses in chunks to avoid token limits"""
    try:
        llm_manager = st.session_state.llm_manager
        selected_model = st.session_state.selected_model
        # Debug print to confirm which LLM is used
        print(f"[DEBUG] Using LLM for chunking: {selected_model}")
        st.info(f"[DEBUG] Using LLM for chunking: {selected_model}")
        # Extract the data array from the response
        data_items = []
        if isinstance(api_response, dict):
            if 'data' in api_response and isinstance(api_response['data'], list):
                data_items = list(api_response['data'])
        elif isinstance(api_response, list):
            data_items = list(api_response)
        if not data_items:
            return "No data items found in the API response to analyze."
        # Calculate chunk size (aim for ~20k tokens per chunk)
        total_items = len(data_items)
        chunk_size = max(10, min(100, total_items // 10))  # Between 10-100 items per chunk
        chunk_summaries = []
        # Show progress indicator
        st.info(f"Processing large response in chunks... Found {total_items} items to analyze.")
        progress_bar = st.progress(0.0)
        # Process each chunk
        for i in range(0, total_items, chunk_size):
            chunk = data_items[i:i + chunk_size]
            chunk_text = json.dumps(chunk, indent=2)
            # Update progress
            progress = min(1.0, (i + chunk_size) / total_items)
            progress_bar.progress(progress)
            st.write(f"Processing chunk {len(chunk_summaries)+1}: items {i+1}-{min(i+chunk_size, total_items)}")
            chunk_prompt = f"""
            Analyze this chunk of WHINT API data (items {i+1}-{min(i+chunk_size, total_items)} of {total_items}).
            
            USER QUESTION: {user_question}
            
            CHUNK DATA:
            {chunk_text}
            
            Provide a brief summary of this chunk including:
            - Key items that match the user's question
            - Important patterns or characteristics
            - Notable data points
            
            Keep the summary concise but informative.
            """
            try:
                chunk_summary = llm_manager.generate_response(
                    selected_model,
                    "You are analyzing a chunk of API data. Be concise but thorough.",
                    chunk_prompt,
                    temperature=0.1,
                    max_tokens=2048
                )
                chunk_summaries.append(f"**Chunk {len(chunk_summaries)+1} (Items {i+1}-{min(i+chunk_size, total_items)}):**\n{chunk_summary}")
            except Exception as e:
                chunk_summaries.append(f"**Chunk {len(chunk_summaries)+1}:** Error processing chunk: {str(e)}")
        # Complete progress
        progress_bar.progress(1.0)
        st.success(f"✅ Processed all {total_items} items in {len(chunk_summaries)} chunks. Creating final summary...")
        # Now create final summary from all chunks
        final_prompt = f"""
        Based on these chunk summaries from a WHINT API response, provide a comprehensive answer to the user's question.
        
        USER QUESTION: {user_question}
        
        CHUNK SUMMARIES:
        {chr(10).join(chunk_summaries)}
        
        TOTAL ITEMS PROCESSED: {total_items}
        
        Please provide:
        1. A direct answer to the user's question
        2. Overall statistics and key insights
        3. Summary of important patterns across all chunks
        4. Recommendations or notable findings
        
        Format your response clearly and mention that this analysis was performed on {total_items} items.
        """
        final_summary = llm_manager.generate_response(
            selected_model,
            "You are providing a final comprehensive analysis based on chunk summaries.",
            final_prompt,
            temperature=0.1,
            max_tokens=2048
        )
        return final_summary or "No analysis available"
    except Exception as e:
        return f"Failed to analyze response in chunks: {str(e)}"

def parse_llm_response(raw_response):
    """Robustly extract and parse JSON from LLM responses."""
    # Strategy 1: Try direct parsing
    try:
        return json.loads(raw_response)
    except Exception:
        pass
    # Strategy 2: Remove markdown code blocks and trailing undefined/null
    cleaned = raw_response.strip()
    cleaned = re.sub(r'```[a-zA-Z]*', '', cleaned)  # Remove code block markers like ```json
    cleaned = cleaned.replace('```', '')
    cleaned = re.sub(r'(undefined|null)\s*$', '', cleaned)
    cleaned = cleaned.strip()
    # Strategy 3: Extract only the JSON part
    json_start = cleaned.find('{')
    json_end = cleaned.rfind('}')
    if json_start != -1 and json_end != -1 and json_end > json_start:
        cleaned = cleaned[json_start:json_end + 1]
        try:
            return json.loads(cleaned)
        except Exception:
            pass
    # Strategy 4: Regex fallback
    match = re.search(r'({[\s\S]*})', cleaned)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
    # Strategy 5: Return error structure
    return {
        "error": "Failed to parse JSON",
        "raw_response": raw_response,
        "parsed": False
    }

def credentials_page():
    """Display credentials input page"""
    st.title("🔍 WHINT API AI Assistant")
    st.markdown("---")
    
    # Check if credentials are already saved
    saved_creds = st.session_state.get('credentials', {})
    
    if saved_creds:
        st.markdown("### Saved Credentials")
        st.info("Your credentials are saved for this session. You can update them below or disconnect.")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Continue with Saved Credentials", type="primary"):
                st.session_state.authenticated = True
                st.rerun()
        
        with col2:
            if st.button("Clear Saved Credentials", type="secondary"):
                st.session_state.credentials = {}
                st.session_state.authenticated = False
                st.session_state.chat_history = []
                st.success("Credentials cleared!")
                st.rerun()
        
        st.markdown("---")
    
    # Show credential storage options
    st.markdown("### Credential Storage Options")
    st.info("""
    **Available credential storage methods:**
    - **Session Storage** (current): Credentials saved until you close the app
    - **Environment Variables**: Store in .env file for permanent local storage
    - **Streamlit Secrets**: For production deployments with secrets.toml
    - **System Environment**: Set globally on your system
    
    Choose your preferred method below.
    """)
    
    storage_method = st.selectbox(
        "Credential Storage Method",
        ["Session Only", "Save to .env File", "Use Streamlit Secrets", "Manual Entry"],
        help="Choose how to store your credentials for future sessions"
    )
    
    st.markdown("### Enter Your API Credentials")
    st.markdown("Please provide your WHINT Integration Cockpit API credentials to get started.")
    
    with st.form("credentials_form"):
        api_url = st.text_input(
            "API Base URL",
            value=saved_creds.get('api_url', "https://whint.prod.apimanagement.eu10.hana.ondemand.com:443/wic"),
            help="WHINT API base URL"
        )
        api_key = st.text_input(
            "X-API-Key",
            value=saved_creds.get('api_key', ""),
            type="password",
            help="Your WHINT API key"
        )
        username = st.text_input(
            "Username",
            value=saved_creds.get('username', ""),
            help="Your WHINT username"
        )
        password = st.text_input(
            "Password",
            value=saved_creds.get('password', ""),
            type="password",
            help="Your WHINT password"
        )
            openai_key = st.text_input(
                "OpenAI API Key",
                value=saved_creds.get('openai_key', ""),
            type="password",
            help="Your OpenAI API key"
            )
            gemini_key = st.text_input(
            "Gemini API Key",
                value=saved_creds.get('gemini_key', ""),
            type="password",
            help="Your Gemini API key"
            )
            anthropic_key = st.text_input(
                "Anthropic API Key",
                value=saved_creds.get('anthropic_key', ""),
            type="password",
            help="Your Anthropic API key"
            )
            groq_key = st.text_input(
                "Groq API Key",
                value=saved_creds.get('groq_key', ""),
            type="password",
            help="Your Groq API key"
            )
            openrouter_key = st.text_input(
                "OpenRouter API Key",
                value=saved_creds.get('openrouter_key', ""),
            type="password",
            help="Your OpenRouter API key"
        )
        col1, col2 = st.columns(2)
        with col1:
            save_and_test = st.form_submit_button("Save & Test", type="primary")
        with col2:
            session_and_test = st.form_submit_button("Use for This Session Only & Test", type="secondary")

    if save_and_test or session_and_test:
                        credentials = {
                            'api_url': api_url,
                            'api_key': api_key,
                            'username': username,
                            'password': password,
                            'openai_key': openai_key,
                            'gemini_key': gemini_key,
                            'anthropic_key': anthropic_key,
                            'groq_key': groq_key,
            'openrouter_key': openrouter_key
        }
        # Test connection before saving
        if all([api_url, api_key, username, password]):
            with st.spinner("Testing WHINT API connection..."):
                is_valid, message = validate_credentials(api_url, api_key, username, password)
                if is_valid:
                    st.success(message)
                    st.session_state.credentials = credentials
                    st.session_state.authenticated = True
                    # Update environment variables for all LLM providers
                    for key, env_var in [
                        ('openai_key', 'OPENAI_API_KEY'),
                        ('gemini_key', 'GEMINI_API_KEY'),
                        ('anthropic_key', 'ANTHROPIC_API_KEY'),
                        ('groq_key', 'GROQ_API_KEY'),
                        ('openrouter_key', 'OPENROUTER_API_KEY'),
                    ]:
                        if key in credentials and credentials[key]:
                            os.environ[env_var] = credentials[key]
                    st.session_state.llm_manager.initialize_clients()
                    if save_and_test:
                            if save_credentials_to_local_file(credentials):
                                st.success("✅ Credentials saved to .env file for future sessions")
                            else:
                                st.warning("⚠️ Could not save to .env file, using session storage only")
                    else:
                        st.info("Credentials will be used for this session only and will not be saved to .env file.")
                        st.rerun()
                    else:
                        st.error(message)
            else:
            st.error("Please fill in API URL, X-API-Key, Username, and Password to test connection.")
    
    # Show setup instructions for different storage methods
    if storage_method == "Use Streamlit Secrets":
        st.markdown("### Streamlit Secrets Setup")
        st.code("""
# Create .streamlit/secrets.toml file with:
[whint_api]
base_url = "https://whint.prod.apimanagement.eu10.hana.ondemand.com:443/wic"
x_api_key = "your_api_key_here"
username = "your_username_here"
password = "your_password_here"

[openai]
api_key = "your_openai_key_here"
        """, language="toml")
    
    elif storage_method == "Save to .env File":
        st.markdown("### Environment File Setup")
        st.info("Your credentials will be automatically saved to a .env file when you connect. This file will be used for future sessions.")
        
    elif storage_method == "Manual Entry":
        st.markdown("### System Environment Variables")
        st.code("""
# Set these environment variables on your system:
export WHINT_API_BASE_URL="https://whint.prod.apimanagement.eu10.hana.ondemand.com:443/wic"
export WHINT_API_X_API_KEY="your_api_key_here"
export WHINT_USERNAME="your_username_here"
export WHINT_PASSWORD="your_password_here"
export OPENAI_API_KEY="your_openai_key_here"
        """, language="bash")

def chat_page():
    """Display main chat interface"""
    st.title("🔍 WHINT API AI Assistant")
    
    # Sidebar with connection info
    with st.sidebar:
        st.markdown("### Connection Status")
        st.success("✅ Connected")
        
        # Show current connection details
        creds = st.session_state.get('credentials', {})
        storage_source = st.session_state.get('credential_source', 'Session Only')
        
        if creds:
            st.markdown("**Current Connection:**")
            st.text(f"API: {creds.get('api_url', 'N/A')}")
            st.text(f"User: {creds.get('username', 'N/A')}")
            # Show selected provider and API key status
            if 'selected_model' in st.session_state and st.session_state.selected_model:
                selected_model = st.session_state.selected_model
                available_models = st.session_state.llm_manager.get_available_models(show_all=True)
                model_info = available_models[selected_model]
                provider = model_info.provider.value
                key_env = model_info.api_key_env
                key_present = bool(os.getenv(key_env)) or bool(creds.get(f"{provider.lower()}_key"))
                st.text(f"{provider.capitalize()}: {'✓' if key_present else '✗'}")
            else:
                st.text("No model selected")
            st.text(f"Storage: {storage_source}")
        
        st.markdown("---")
        
        # Credential management options
        st.markdown("**Credential Management:**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Update", key="update_creds"):
                st.session_state.authenticated = False
                st.rerun()
        with col2:
            if st.button("Disconnect", key="disconnect"):
                st.session_state.authenticated = False
                st.session_state.credentials = {}
                st.session_state.chat_history = []
                st.rerun()
        
        st.markdown("---")
        # LLM Model Selection
        available_models = st.session_state.llm_manager.get_available_models(show_all=True)
        model_names = list(available_models.keys())
        if model_names:
            selected_model = st.selectbox(
                "Select LLM Model",
                model_names,
                index=model_names.index(st.session_state.selected_model) if st.session_state.selected_model in model_names else 0,
                key="llm_model_select"
            )
            st.session_state.selected_model = selected_model
            # Show model info
            model_info = available_models[selected_model]
            st.markdown(f"**Model:** {model_info.name}")
            st.markdown(f"**Provider:** {model_info.provider.value}")
            st.markdown(f"**Context Length:** {model_info.context_length}")
            # Show API key status
            has_key = st.session_state.llm_manager.check_api_key_for_model(selected_model)
            if has_key:
                st.success("API key found for this model.")
            else:
                st.warning(f"No API key found for {model_info.provider.value}. You will need to add it before using this model.")
        else:
            st.warning("No LLM models available. Please check your API keys.")
    
    st.markdown("---")
    
    # Chat history
    if st.session_state.chat_history:
        st.markdown("### Previous Questions")
        for i, chat in enumerate(st.session_state.chat_history):
            with st.expander(f"Q: {chat['question'][:50]}...", expanded=False):
                st.markdown(f"**Question:** {chat['question']}")
                st.markdown(f"**Answer:** {chat['answer']}")
    
    # Main question input
    st.markdown("### Ask Your Question")
    user_question = st.text_area(
        "What would you like to know about your integration landscape?",
        placeholder="Example: Show me all MULE APIs that are currently active...",
        height=100
    )
    
    if st.button("Ask AI Assistant", type="primary"):
        if user_question.strip():
            # Check for API key before proceeding
            selected_model = st.session_state.selected_model
            has_key = st.session_state.llm_manager.check_api_key_for_model(selected_model)
            if not has_key:
                st.error(f"No API key found for the selected model's provider. Please add the API key in your credentials to use this model.")
                return
            with st.spinner("Processing your question..."):
                # Step 1: Create API query
                st.info("🔍 Analyzing your question and creating API query...")
                api_query = create_api_query(user_question, st.session_state.selected_model)
                
                if api_query:
                    # Show the generated query
                    with st.expander("Generated API Query", expanded=False):
                        st.json(api_query)
                    
                    # Step 2: Determine endpoint
                    api_endpoint = determine_api_endpoint(api_query, st.session_state.credentials['api_url'])
                    # --- KnowledgeStore cache check ---
                    cache = st.session_state.knowledge_store.get_cached_response(api_query, api_endpoint)
                    if cache:
                        st.info("⚡ Using cached knowledge for this query!")
                        analysis = cache['processed_summary']
                        chunk_summaries = cache.get('chunk_summaries', [])
                        # Display results
                        st.markdown("### Answer")
                        st.markdown(analysis)
                        # Add to chat history
                        st.session_state.chat_history.append({
                            'question': user_question,
                            'answer': analysis,
                            'query': api_query,
                            'response': None,
                            'cached': True
                        })
                        # Show technical details in expander
                        with st.expander("Technical Details"):
                            st.markdown("**Generated API Query:**")
                            st.json(api_query)
                            st.markdown("**API Response:** (from cache)")
                            st.json(cache.get('raw_response_summary', {}))
                        return  # Skip API call/LLM
                    # --- End cache check ---
                    # Step 3: Execute API query
                    st.info("📡 Fetching data from WHINT API...")
                    api_response = execute_api_query(api_query, st.session_state.credentials)
                    if api_response:
                        # Step 4: Analyze response
                        st.info("🤖 Analyzing results and preparing response...")
                        analysis = analyze_response(user_question, api_response, st.session_state.credentials['openai_key'])
                        # Optionally, get chunk_summaries if your analyze_response returns them
                        chunk_summaries = []
                        # Display results
                        st.markdown("### Answer")
                        st.markdown(analysis)
                        # Add to chat history
                        st.session_state.chat_history.append({
                            'question': user_question,
                            'answer': analysis,
                            'query': api_query,
                            'response': api_response,
                            'cached': False
                        })
                        # --- Save to KnowledgeStore ---
                        st.session_state.knowledge_store.store_response(
                            query=api_query,
                            endpoint=api_endpoint,
                            raw_response=api_response,
                            processed_summary=analysis,
                            chunk_summaries=chunk_summaries
                        )
                        # --- End save to cache ---
                        # Show technical details in expander
                        with st.expander("Technical Details"):
                            st.markdown("**Generated API Query:**")
                            st.json(api_query)
                            st.markdown("**API Response:**")
                            st.json(api_response)
                    else:
                        st.error("Failed to fetch data from API.")
                else:
                    st.error("Failed to create API query from your question.")
        else:
            st.warning("Please enter a question.")

def main():
    """Main application"""
    initialize_session_state()
    
    if not st.session_state.authenticated:
        credentials_page()
    else:
        chat_page()

if __name__ == "__main__":
    main()