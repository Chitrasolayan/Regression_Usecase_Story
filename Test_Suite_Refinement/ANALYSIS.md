# Code Analysis & Sample Data Summary

## Code Analysis

Your `main.py` application performs the following workflow:

### 1. **Load Test Cases from Excel** (Lines 31-55)
```python
test_cases_file = "test_cases_sample_50.xlsx"
df = pd.read_excel(test_cases_file)  # Key line: Reads Excel file
test_cases_details = df.to_dict('records')  # Converts to list of dicts
```
- **Purpose**: Reads test cases from an Excel file instead of hardcoded data
- **Fallback**: If file doesn't exist, creates a default `test_cases.xlsx` with 3 sample cases
- **Format**: Excel file must have `id` and `description` columns

### 2. **Create Document Objects** (Line 58)
```python
test_docs = [Document(page_content=tc["description"], metadata={"id": tc["id"]}) for tc in test_cases_details]
```
- Converts test case descriptions into LangChain Document objects
- Metadata stores the test case ID for later retrieval

### 3. **Initialize Embeddings** (Lines 61-70)
```python
embeddings = OpenAIEmbeddings(
    api_key=api_key,
    base_url=openrouter_base_url,
    model="openai/text-embedding-3-small",
    timeout=30.0,
    max_retries=2
)
```
- Uses OpenAI's text-embedding-3-small model via OpenRouter
- Converts all test case descriptions into vector embeddings
- Timeouts protect against hanging requests

### 4. **Create Vector Store (FAISS)** (Lines 76-82)
```python
vectorstore = FAISS.from_documents(test_docs, embeddings)
retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 2})
```
- FAISS creates a searchable vector database
- Retriever finds the 2 most similar test cases for each story

### 5. **LLM Analysis** (Lines 99-115)
```python
chain = prompt | llm
result = chain.invoke({"story": story.page_content, "test_cases": test_cases_text})
```
- Chains the prompt template with GPT-3.5-turbo LLM
- Analyzes which test cases are relevant for each JIRA story
- Returns explanation for relevance

---

## Sample Data Generated

### File: `test_cases_sample_50.xlsx`
- **Total Test Cases**: 56 (organized in 8 categories)
- **Format**: Excel file with columns: `id`, `description`, `category`

### Categories & Breakdown:

| Category | Count | Test Cases |
|----------|-------|-----------|
| **Checkout** | 7 | TC-001 to TC-007 |
| **Payment** | 7 | TC-008 to TC-014 |
| **Discounts** | 7 | TC-015 to TC-021 |
| **Shipping** | 7 | TC-022 to TC-028 |
| **User** | 7 | TC-029 to TC-035 |
| **Cart** | 7 | TC-036 to TC-042 |
| **Product** | 7 | TC-043 to TC-049 |
| **UI/UX** | 7 | TC-050 to TC-056 |

---

## Sample Test Cases

### Checkout Category (TC-001 to TC-007)
```
TC-001: Verify checkout page loads successfully
TC-002: Test checkout flow with valid payment info
TC-003: Validate empty cart checkout prevention
TC-004: Test guest checkout option
TC-005: Verify registered user auto-fill in checkout
TC-006: Test checkout timeout handling
TC-007: Validate order summary accuracy in checkout
```

### Payment Category (TC-008 to TC-014)
```
TC-008: Test PayPal payment gateway integration
TC-009: Verify credit card payment processing
TC-010: Test payment error handling for declined cards
TC-011: Validate payment timeout scenarios
TC-012: Test refund processing
TC-013: Verify payment receipt generation
TC-014: Test payment method switching mid-transaction
```

### Discounts Category (TC-015 to TC-021)
```
TC-015: Verify discount code field validation in checkout
TC-016: Test discount code application
TC-017: Validate discount percentage calculation
TC-018: Test expired discount code handling
TC-019: Verify discount code removal
TC-020: Test bulk purchase discounts
TC-021: Validate coupon stacking rules
```

### Additional Categories
- **Shipping**: Address validation, cost calculation, international options, etc.
- **User**: Registration, login, password reset, profile updates, 2FA, etc.
- **Cart**: Add/remove items, quantity updates, persistence, inventory checks, etc.
- **Product**: Page load time, image gallery, reviews, ratings, search, etc.
- **UI/UX**: Layout, responsive design, accessibility, error messages, navigation, etc.

---

## How to Use the Generated Data

### Option 1: Use the generated sample file
```powershell
.venv\Scripts\python.exe main.py
```
- Automatically loads `test_cases_sample_50.xlsx`
- Processes with 56 diverse test cases
- Finds relevant tests for each JIRA story

### Option 2: Create your own Excel file
1. Copy the format from `test_cases_sample_50.xlsx`
2. Add your own test cases with `id` and `description` columns
3. Update the filename in `main.py` if needed
4. Run the script

### Option 3: Regenerate sample data
```powershell
.venv\Scripts\python.exe generate_sample_data.py
```
- Creates/updates `test_cases_sample_50.xlsx`
- Shows summary statistics by category

---

## Key Features of Your Implementation

✅ **Flexible Excel Input**: Reads test cases from Excel, not hardcoded  
✅ **Semantic Matching**: Uses embeddings to find semantically similar test cases  
✅ **LLM Analysis**: Uses AI to explain why tests are relevant  
✅ **Error Handling**: Timeouts and try-catch blocks prevent hanging  
✅ **Progress Feedback**: Displays status at each step  
✅ **Scalable**: Can handle 50+ test cases efficiently  
✅ **Organized Data**: Sample data organized by functional category
