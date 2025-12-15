# Test Suite Refinement

A Python application that matches JIRA stories with relevant test cases using LangChain embeddings and OpenRouter API.

## Setup

### Prerequisites
- Python 3.11+
- Windows (uses PowerShell)

### Installation

1. **Create virtual environment:**
   ```powershell
   python -m venv .venv
   ```

2. **Install dependencies:**
   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. **Configure environment variables** (`.env` file):
   ```env
   OPEN_ROUTER_KEY=your_openrouter_api_key
   OPENAI_API_KEY=your_openai_api_key
   ```

## Running the Application

### Method 1: Direct venv Python (Recommended - no PowerShell activation needed)
```powershell
.venv\Scripts\python.exe -u main.py
```

### Method 2: Activate venv then run (requires PowerShell execution policy change)
```powershell
# First, enable scripts for current user (one-time setup)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate and run
.venv\Scripts\Activate.ps1
python main.py
```

### Method 3: Using Command Prompt (cmd.exe)
```cmd
.venv\Scripts\activate.bat
python main.py
```

## How It Works

1. **Load Test Cases**: Reads test cases from `test_cases.xlsx` Excel file (or creates it with sample data if not found)
2. **Embeddings**: Converts JIRA stories and test cases into vector embeddings using OpenAI's text-embedding-3-small model via OpenRouter
3. **Vector Store**: Creates a FAISS vector database for fast similarity search
4. **Matching**: For each story, finds semantically similar test cases using the retriever
5. **LLM Analysis**: Uses GPT-3.5-turbo to identify and explain which test cases are relevant for each story

## Output

The application produces formatted output showing:
- Which test cases are relevant for each story
- Explanations for why each test case is relevant

Example:
```
Story STORY-101 -> Relevant Tests:
Relevant test case:
- TC-001: Verify discount code field validation in checkout

Explanation: This test case is relevant because it specifically focuses on the 
functionality of the discount code field in the checkout page...
```

## Files

- `main.py` - Main application with story-to-test-case matching
- `debug_test.py` - Diagnostic script to test individual components
- `test_cases.xlsx` - Excel file with test cases (auto-created with sample data on first run)
- `requirements.txt` - Python package dependencies
- `.env` - Environment variables (API keys) - keep this private!

## Excel File Format

The `test_cases.xlsx` file should have two columns:

| id | description |
|---|---|
| TC-001 | Verify discount code field validation in checkout |
| TC-002 | Test PayPal payment gateway integration |
| TC-003 | Check checkout page layout |

You can edit this file directly in Excel, Google Sheets, or any spreadsheet application. The script will automatically detect changes on the next run.

## Security Notes

⚠️ **Important**: Never commit `.env` files or API keys to version control!

### API Keys
- `OPEN_ROUTER_KEY`: OpenRouter API key for accessing OpenAI models
- `OPENAI_API_KEY`: Direct OpenAI API key (used as fallback)

## Troubleshooting

### "PowerShell execution policy" error
Use **Method 1** (direct venv Python) or set execution policy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Script hangs at "Initializing embeddings..."
- Check internet connection (embeddings require API calls)
- Verify API keys in `.env` file are correct
- Check that OpenRouter is accessible

### "ModuleNotFoundError"
Ensure all dependencies are installed:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt --upgrade
```

## Requirements

See `requirements.txt` for full dependency list. Main packages:
- `langchain` - LLM framework
- `langchain-openai` - OpenAI integration
- `langchain_community` - FAISS vectorstore
- `python-dotenv` - Environment variable management
- `faiss-cpu` - Vector similarity search
- `pandas`, `scikit-learn` - Data processing
