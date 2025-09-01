# WHINT API Assistant

A Streamlit-based AI assistant for the WHINT Integration Cockpit API that enables natural language querying of integration interface data using multiple LLM providers.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- WHINT API credentials
- At least one LLM provider API key (OpenAI, Gemini, Anthropic, Groq, or Ollama)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd API_vector_Archive_open&close

# Install dependencies
pip install -e .
# or with uv
uv pip install -e .

# Run the application
streamlit run app.py
```

### Configuration
1. Set up your API keys in `.streamlit/secrets.toml` or environment variables
2. Configure WHINT API credentials
3. Choose your preferred LLM provider

## 📁 Project Structure

```
API_vector_Archive_open&close/
├── app.py                          # Main Streamlit application
├── main.py                         # Application entry point
├── README.md                       # This file
├── pyproject.toml                  # Python dependencies
├── cleanup_codebase.py             # Codebase organization script
│
├── docs/                           # 📚 Documentation
│   ├── README.md                   # Documentation index
│   ├── user-guide/                 # User-facing guides
│   ├── developer-guide/            # Developer documentation
│   ├── validation/                 # Validation and testing guides
│   ├── fixes/                      # Fix documentation
│   ├── deployment/                 # Deployment guides
│   └── legacy/                     # Archived documentation
│
├── scripts/                        # 🔧 Utility Scripts
│   ├── analysis/                   # Data analysis scripts
│   │   ├── sap_calculation_analysis.py
│   │   ├── interface_validation_analyzer.py
│   │   └── qa_analyzer.py
│   ├── testing/                    # Test scripts
│   │   ├── test_filtering.py
│   │   ├── test_pagination.py
│   │   └── test_models.py
│   └── utilities/                  # Utility scripts
│       ├── demo_chunking.py
│       └── example_usage.py
│
├── src/                            # 🏗️ Core Application
│   ├── auth_manager.py             # Authentication management
│   ├── whint_api.py                # WHINT API client
│   ├── query_builder.py            # Query construction
│   ├── nlp_processor.py            # Natural language processing
│   ├── llm_helper.py               # LLM integration
│   ├── llm_providers.py            # Multi-provider LLM support
│   ├── knowledge_store.py          # Knowledge caching
│   └── inventory_types.py          # Inventory type mapping
│
├── methods/                        # 🔬 Advanced Methods
│   ├── db_lookup.py                # Database lookup methods
│   ├── llm_synthesis.py            # LLM synthesis methods
│   ├── vector_rag.py               # Vector RAG implementation
│   ├── graph_rag/                  # Graph-based RAG
│   └── zep_memory.py               # Zep memory integration
│
├── assets/                         # 📦 Assets and Data
│   └── attached_assets/            # Sample data and API docs
│
├── deployment/                     # 🚀 Deployment Configurations
│   ├── Dockerfile                  # Docker configuration
│   ├── docker-compose.yml          # Docker Compose setup
│   ├── kubernetes.yaml             # Kubernetes deployment
│   └── deploy.sh                   # Deployment script
│
├── knowledge_cache/                # 💾 Knowledge caching
├── knowledge_summaries/            # 📋 Knowledge summaries
├── runs/                           # 📝 Q&A session logs
├── dist/                           # 📦 Distribution package
└── .streamlit/                     # ⚙️ Streamlit configuration
```

## 🎯 Key Features

### 🔍 Smart Interface Filtering
- **SAP Interfaces**: 120 interfaces with SAP, ERP, HANA integration
- **MuleSoft/API**: 34 interfaces with API and integration services
- **Active/Inactive**: Status-based filtering (when data available)
- **Intelligent Search**: Question-based filtering with keyword detection

### 📊 Data Validation & Accuracy
- **Real-time Validation**: Check answer accuracy with sample data
- **Source Verification**: Verify data sources and filtering logic
- **Q&A History**: Persistent logging of all interactions
- **Validation Tools**: Comprehensive analysis scripts

### 🔧 Multi-LLM Support
- **OpenAI**: GPT-4, GPT-3.5-turbo
- **Google Gemini**: Gemini Pro, Gemini Flash
- **Anthropic**: Claude 3.5 Sonnet
- **Groq**: Fast inference models
- **Ollama**: Local model support
- **Auto-selection**: Smart model selection based on availability

### 📚 Knowledge Management
- **Caching**: Intelligent response caching
- **Summarization**: Long-text chunking and synthesis
- **Persistence**: Q&A session logging
- **Validation**: Answer accuracy verification

## 🛠️ Usage Examples

### Basic Interface Queries
```python
# Ask about SAP interfaces
"Show me SAP interfaces"

# Query MuleSoft APIs
"List MuleSoft APIs"

# Check active interfaces
"Show active interfaces"
```

### Advanced Analysis
```python
# Use validation scripts
python scripts/analysis/interface_validation_analyzer.py

# Analyze SAP calculations
python scripts/analysis/sap_calculation_analysis.py

# Review Q&A history
python scripts/analysis/qa_analyzer.py
```

## 📖 Documentation

### For Users
- **[API Key Setup](docs/user-guide/API_KEY_SETUP_GUIDE.md)** - Configure your credentials
- **[Endpoint Routing](docs/user-guide/ENDPOINT_ROUTING_EXAMPLES.md)** - Learn API usage
- **[QA Validation](docs/validation/QA_VALIDATION_GUIDE.md)** - Verify answer accuracy

### For Developers
- **[Knowledge Storage](docs/developer-guide/KNOWLEDGE_STORAGE_APPROACH.md)** - Understanding caching
- **[Git and Credentials](docs/developer-guide/UNDERSTANDING_GIT_AND_CREDENTIAL_STORAGE.md)** - Security practices
- **[Applied Fixes](docs/fixes/FIXES_APPLIED.md)** - Recent improvements

### For Deployment
- **[Production Guide](docs/deployment/PRODUCTION_DEPLOYMENT_GUIDE.md)** - Deploy to production
- **[Dist Folder](docs/deployment/HOW_TO_USE_DIST_FOLDER.md)** - Distribution package

## 🔄 Recent Updates

### Latest Fixes Applied
- ✅ **Pagination System** - Fixed page size changes and navigation
- ✅ **Intelligent Filtering** - Enhanced question-based filtering
- ✅ **Data Source Priority** - Now uses flattened interfaces by default
- ✅ **Run Logging** - Persistent Q&A session storage
- ✅ **Validation Features** - Comprehensive answer accuracy verification
- ✅ **Codebase Organization** - Clean, hierarchical documentation structure

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Docker Deployment
```bash
cd deployment
docker-compose up -d
```

### Production Deployment
```bash
cd dist/whint-ai-assistant
./deploy.sh docker
```

## 🧹 Codebase Maintenance

### Organization
The codebase is organized into logical directories:
- **`docs/`** - All documentation with clear categorization
- **`scripts/`** - Utility and analysis scripts
- **`src/`** - Core application code
- **`methods/`** - Advanced RAG and memory methods
- **`assets/`** - Sample data and resources
- **`deployment/`** - Deployment configurations

### Cleanup Script
Use the cleanup script to maintain organization:
```bash
python cleanup_codebase.py
```

## 📞 Support

For issues or questions:
1. Check **[Fixes Applied](docs/fixes/FIXES_APPLIED.md)** for known solutions
2. Review **[Validation Guides](docs/validation/)** for accuracy verification
3. Consult **[User Guide](docs/user-guide/)** for usage instructions

## 📄 License

This project is provided as-is for educational and integration analytics purposes.

---

*Last updated: August 20, 2025*

