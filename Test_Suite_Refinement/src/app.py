import streamlit as st
import pandas as pd
import io
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Page Config
st.set_page_config(
    page_title="Regression Test Finder",
    page_icon="🔍",
    layout="wide"
)

# Title and Description
st.title("🔍 Regression Test Case Finder")
st.markdown("""
This tool helps you identify relevant regression test cases for your Jira stories using NLP (TF-IDF).
1. **Upload** your Test Cases Excel file.
2. **Generate** or **Upload** Jira Stories.
3. **Find** the most relevant tests based on Acceptance Criteria.
""")

# Sidebar
st.sidebar.header("Configuration")
top_k = st.sidebar.slider("Number of matches per story", min_value=1, max_value=10, value=5)

# --- Logic Functions ---

def get_fallback_stories():
    """Returns the hardcoded list of Jira stories."""
    return [
        {
            "Story ID": "STORY-101",
            "Description": "Implement user login with email and password",
            "Acceptance Criteria": "- User can enter email and password\n- Valid credentials redirect to homepage\n- Invalid credentials show error message",
            "Functionality label": "Authentication",
            "comments": "High priority, dependency for all other features"
        },
        {
            "Story ID": "STORY-102",
            "Description": "Implement user registration flow",
            "Acceptance Criteria": "- User can sign up with email/mobile\n- OTP verification required\n- User created in DB upon success",
            "Functionality label": "Authentication",
            "comments": "Ensure GDPR compliance"
        },
        {
            "Story ID": "STORY-103",
            "Description": "Create homepage banner carousel",
            "Acceptance Criteria": "- Banners auto-scroll every 3 seconds\n- Clicking banner redirects to PLP\n- Admin can update banners",
            "Functionality label": "Home Page",
            "comments": "Optimize images for load speed"
        },
        {
            "Story ID": "STORY-104",
            "Description": "Implement product search functionality",
            "Acceptance Criteria": "- Search bar visible on header\n- Supports keyword search\n- Shows relevant results",
            "Functionality label": "Search",
            "comments": "Integrate with ElasticSearch"
        },
        {
            "Story ID": "STORY-105",
            "Description": "Add filters to Product Listing Page",
            "Acceptance Criteria": "- Filter by Price, Brand, Rating\n- Multiple filters can be applied\n- Results update dynamically",
            "Functionality label": "Product Listing Page (PLP)",
            "comments": "Ensure performance with large datasets"
        },
        {
            "Story ID": "STORY-106",
            "Description": "Implement Product Detail Page UI",
            "Acceptance Criteria": "- Show product image, price, description\n- 'Add to Cart' and 'Buy Now' buttons visible\n- Show delivery availability check",
            "Functionality label": "Product Detail Page (PDP)",
            "comments": "Follow design mockups strictly"
        },
        {
            "Story ID": "STORY-107",
            "Description": "Enable 'Add to Cart' functionality",
            "Acceptance Criteria": "- Item added to cart successfully\n- Cart badge count updates\n- User stays on same page or sees confirmation",
            "Functionality label": "Cart",
            "comments": "Handle out of stock scenarios"
        },
        {
            "Story ID": "STORY-108",
            "Description": "Implement Shopping Cart page",
            "Acceptance Criteria": "- List all added items\n- Allow quantity update\n- Show total price breakdown",
            "Functionality label": "Cart",
            "comments": "Persist cart for logged-in users"
        },
        {
            "Story ID": "STORY-109",
            "Description": "Create Checkout address selection step",
            "Acceptance Criteria": "- User can select saved address\n- User can add new address\n- Address validation enabled",
            "Functionality label": "Checkout",
            "comments": "Integrate Google Maps API for pin code"
        },
        {
            "Story ID": "STORY-110",
            "Description": "Integrate Payment Gateway (Credit/Debit Card)",
            "Acceptance Criteria": "- Support major card networks\n- CVV validation\n- Secure transaction processing",
            "Functionality label": "Payment",
            "comments": "PCI-DSS compliance required"
        },
        {
            "Story ID": "STORY-111",
            "Description": "Implement UPI Payment option",
            "Acceptance Criteria": "- Support VPA entry\n- Trigger payment request to app\n- Handle success/failure callbacks",
            "Functionality label": "Payment",
            "comments": "Test with major UPI apps"
        },
        {
            "Story ID": "STORY-112",
            "Description": "Enable Order History view",
            "Acceptance Criteria": "- List past orders sorted by date\n- Show order status (Delivered, Shipped)\n- Allow re-order",
            "Functionality label": "My Orders",
            "comments": "Pagination required for many orders"
        },
        {
            "Story ID": "STORY-113",
            "Description": "Implement Wishlist functionality",
            "Acceptance Criteria": "- Add item to wishlist\n- Remove item from wishlist\n- Move from wishlist to cart",
            "Functionality label": "Wishlist",
            "comments": "Sync across devices"
        },
        {
            "Story ID": "STORY-114",
            "Description": "Create User Profile management",
            "Acceptance Criteria": "- Update personal details\n- Change password\n- Manage saved cards",
            "Functionality label": "Profile",
            "comments": "Secure sensitive data"
        },
        {
            "Story ID": "STORY-115",
            "Description": "Implement Customer Support Chatbot",
            "Acceptance Criteria": "- Chat widget on bottom right\n- Answer FAQs\n- Escalate to human agent",
            "Functionality label": "Customer Support",
            "comments": "Use existing chatbot framework"
        },
        {
            "Story ID": "STORY-116",
            "Description": "Enable Push Notifications",
            "Acceptance Criteria": "- Ask for permission\n- Send order updates\n- Send promotional offers",
            "Functionality label": "Notifications",
            "comments": "Handle opt-out preference"
        },
        {
            "Story ID": "STORY-117",
            "Description": "Implement Voice Search",
            "Acceptance Criteria": "- Microphone icon in search bar\n- Capture audio and convert to text\n- Execute search",
            "Functionality label": "Search",
            "comments": "Browser compatibility check needed"
        },
        {
            "Story ID": "STORY-118",
            "Description": "Add 'Compare Products' feature",
            "Acceptance Criteria": "- Select up to 4 products\n- Show side-by-side comparison\n- Highlight differences",
            "Functionality label": "Product Listing Page (PLP)",
            "comments": "Mobile responsive view is tricky"
        },
        {
            "Story ID": "STORY-119",
            "Description": "Implement 'Save for Later' in Cart",
            "Acceptance Criteria": "- Move item from cart to saved list\n- Move back to cart\n- Does not reserve inventory",
            "Functionality label": "Cart",
            "comments": "UX decision: show below cart items"
        },
        {
            "Story ID": "STORY-120",
            "Description": "Implement Cash on Delivery (COD) check",
            "Acceptance Criteria": "- Check pincode serviceability\n- Limit max order value for COD\n- Extra charge for COD if applicable",
            "Functionality label": "Payment",
            "comments": "Configurable limits from backend"
        }
    ]

def process_data(df_stories, df_tests, top_k):
    # Prepare Test Cases
    test_case_texts = []
    test_case_ids = []
    test_case_descriptions = []
    test_case_expected = []
    
    for idx, row in df_tests.iterrows():
        desc = str(row.get('Description', ''))
        exp = str(row.get('Expected Result', ''))
        module = str(row.get('Module', ''))
        
        # Text for TF-IDF
        text = f"{module} {desc} {exp}"
        test_case_texts.append(text)
        
        test_case_ids.append(row.get('Test ID', f"TC-{idx}"))
        test_case_descriptions.append(desc)
        test_case_expected.append(exp)

    # Vectorize
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(test_case_texts)
    
    final_results = []
    
    # Process Stories
    stories_list = df_stories.to_dict('records')
    
    for story in stories_list:
        story_id = story.get("Story ID")
        story_desc = story.get("Description")
        acceptance_criteria = story.get("Acceptance Criteria")
        func_label = story.get("Functionality label", "")
        
        # Query Construction (Boost Acceptance Criteria)
        query_text = f"{func_label} {story_desc} {acceptance_criteria} {acceptance_criteria} {acceptance_criteria}"
        query_vec = vectorizer.transform([query_text])
        
        # Similarity
        cosine_similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
        
        # Top K
        related_docs_indices = cosine_similarities.argsort()[:-top_k-1:-1]
        
        for idx in related_docs_indices:
            if cosine_similarities[idx] > 0.0:
                final_results.append({
                    "Story ID": story_id,
                    "Story Description": story_desc,
                    "Acceptance Criteria": acceptance_criteria,
                    "Functionality Label": func_label,
                    "Comments": story.get("comments"),
                    "Relevant Test Case ID": test_case_ids[idx],
                    "Test Case Description": test_case_descriptions[idx],
                    "Test Case Expected Result": test_case_expected[idx],
                    "Similarity Score": float(cosine_similarities[idx])
                })
                
    return pd.DataFrame(final_results)

# --- UI Layout ---

# Step 1: Upload Test Cases
st.header("1. Upload Test Cases")
st.info("Please upload 'flipkart_test_cases_3000.xlsx' from the 'data' folder.")
uploaded_tests = st.file_uploader("Upload Test Cases", type=["xlsx"])

df_tests = None
if uploaded_tests:
    try:
        df_tests = pd.read_excel(uploaded_tests)
        st.success(f"Loaded {len(df_tests)} test cases.")
        st.dataframe(df_tests.head())
    except Exception as e:
        st.error(f"Error reading file: {e}")

# Step 2: Jira Stories
st.header("2. Jira Stories")
story_source = st.radio("Choose Story Source:", ["Generate Default Stories", "Upload Stories File"])

df_stories = None

if story_source == "Generate Default Stories":
    if st.button("Generate Stories"):
        stories = get_fallback_stories()
        df_stories = pd.DataFrame(stories)
        st.success(f"Generated {len(df_stories)} stories.")
        st.dataframe(df_stories)
elif story_source == "Upload Stories File":
    uploaded_stories = st.file_uploader("Upload 'jira_stories.xlsx'", type=["xlsx"])
    if uploaded_stories:
        try:
            df_stories = pd.read_excel(uploaded_stories)
            st.success(f"Loaded {len(df_stories)} stories.")
            st.dataframe(df_stories)
        except Exception as e:
            st.error(f"Error reading file: {e}")

# Step 3: Process
st.header("3. Find Relevant Test Cases")

if st.button("Find Matches"):
    if df_tests is not None and df_stories is not None:
        with st.spinner("Processing... This may take a few seconds."):
            try:
                result_df = process_data(df_stories, df_tests, top_k)
                st.success(f"Found {len(result_df)} relevant test cases!")
                
                # Show results
                st.dataframe(result_df)
                
                # Download Button
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    result_df.to_excel(writer, index=False)
                    
                st.download_button(
                    label="Download Final Report (Excel)",
                    data=buffer.getvalue(),
                    file_name="Final_Regression_Test_Cases.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please upload Test Cases and ensure Stories are available.")

