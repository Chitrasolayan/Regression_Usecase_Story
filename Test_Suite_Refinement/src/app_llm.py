import streamlit as st
import pandas as pd
import io
import os
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# Page Config
st.set_page_config(
    page_title="AI Regression Test Finder (LLM)",
    page_icon="🤖",
    layout="wide"
)

# Title and Description
st.title("🤖 AI Regression Test Finder (LLM)")
st.markdown("""
This tool uses a **Hybrid Approach** to find the best regression test cases:
1.  **TF-IDF Retrieval**: Quickly finds the top candidates from thousands of tests.
2.  **LLM Refinement**: Uses GPT to analyze the candidates and select the *truly* relevant ones with explanations.
""")

# Sidebar
st.sidebar.header("Configuration")
# api_key = st.sidebar.text_input("OpenAI / OpenRouter API Key", type="password")
# model_name = st.sidebar.selectbox("Model", ["openai/gpt-3.5-turbo", "openai/gpt-4o"])
api_key = os.getenv("openrouterkey2") or os.getenv("OPEN_ROUTER_KEY")
if api_key:
    print(f"Using API Key starting with: {api_key[:10]}...")
else:
    print("No API Key found!")

model_name = "openai/gpt-3.5-turbo" # Default model
top_k_retrieval = st.sidebar.slider("Candidates to retrieve (TF-IDF)", 5, 20, 10)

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
        # ... (Keeping it brief for the file, user can upload their own)
        {
            "Story ID": "STORY-103",
            "Description": "Create homepage banner carousel",
            "Acceptance Criteria": "- Banners auto-scroll every 3 seconds\n- Clicking banner redirects to PLP\n- Admin can update banners",
            "Functionality label": "Home Page",
            "comments": "Optimize images for load speed"
        }
    ]

def retrieve_candidates(df_tests, story_text, top_k):
    """Uses TF-IDF to find top K candidate test cases."""
    # Prepare Test Cases
    test_case_texts = []
    for _, row in df_tests.iterrows():
        text = f"{row.get('Module', '')} {row.get('Description', '')} {row.get('Expected Result', '')}"
        test_case_texts.append(text)

    # Vectorize
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(test_case_texts)
    
    # Query
    query_vec = vectorizer.transform([story_text])
    
    # Similarity
    cosine_similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
    
    # Top K
    top_indices = cosine_similarities.argsort()[:-top_k-1:-1]
    
    candidates = []
    for idx in top_indices:
        if cosine_similarities[idx] > 0.0:
            candidates.append(df_tests.iloc[idx].to_dict())
            
    return candidates

def refine_with_llm(story, candidates, api_key, model_name):
    """Uses LLM to select the best matches from candidates."""
    if not candidates:
        return []
        
    llm = ChatOpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        model=model_name,
        temperature=0
    )
    
    # Format candidates for prompt
    candidates_text = ""
    for i, c in enumerate(candidates):
        candidates_text += f"Candidate {i+1}:\nID: {c.get('Test ID')}\nDescription: {c.get('Description')}\nExpected Result: {c.get('Expected Result')}\n\n"
        
    prompt = ChatPromptTemplate.from_template(
        """You are an expert QA Lead. Your task is to identify which of the provided candidate test cases are RELEVANT for the given Jira Story.
        
        Story:
        ID: {story_id}
        Description: {story_desc}
        Acceptance Criteria: {acceptance_criteria}
        
        Candidate Test Cases:
        {candidates_text}
        
        Instructions:
        1. Analyze the Story and Candidates.
        2. Select ONLY the test cases that directly verify the story or its acceptance criteria.
        3. Explain WHY each selected test case is relevant.
        4. Return the result as a JSON list of objects with keys: "Test ID", "Reason".
        
        Example Output:
        [
            {{"Test ID": "TC-001", "Reason": "Verifies the login failure scenario mentioned in AC."}},
            {{"Test ID": "TC-005", "Reason": "Checks the success redirect."}}
        ]
        
        Return ONLY valid JSON.
        """
    )
    
    chain = prompt | llm
    try:
        response = chain.invoke({
            "story_id": story.get("Story ID"),
            "story_desc": story.get("Description"),
            "acceptance_criteria": story.get("Acceptance Criteria"),
            "candidates_text": candidates_text
        })
        
        content = response.content
        # Clean code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
            
        return json.loads(content.strip())
    except Exception as e:
        st.error(f"LLM Error: {e}")
        return []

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
st.header("3. Find & Refine Matches")

if st.button("Start AI Analysis"):
    if not api_key:
        st.error("API Key not found in .env file (OPEN_ROUTER_KEY).")
    elif df_tests is not None and df_stories is not None:
        
        final_results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        stories_list = df_stories.to_dict('records')
        total_stories = len(stories_list)
        
        for i, story in enumerate(stories_list):
            status_text.text(f"Processing Story {i+1}/{total_stories}: {story.get('Story ID')}")
            
            # 1. Retrieval (TF-IDF)
            story_text = f"{story.get('Functionality label')} {story.get('Description')} {story.get('Acceptance Criteria')} {story.get('Acceptance Criteria')}"
            candidates = retrieve_candidates(df_tests, story_text, top_k_retrieval)
            
            # 2. Refinement (LLM)
            refined_matches = refine_with_llm(story, candidates, api_key, model_name)
            
            # 3. Merge Results
            for match in refined_matches:
                # Find full test details
                test_detail = next((c for c in candidates if c['Test ID'] == match['Test ID']), None)
                if test_detail:
                    final_results.append({
                        "Story ID": story.get("Story ID"),
                        "Story Description": story.get("Description"),
                        "Test ID": match.get('Test ID'),
                        "Test Description": test_detail.get('Description'),
                        "Reason": match.get('Reason', 'No reason provided by AI')
                    })
            
            progress_bar.progress((i + 1) / total_stories)
            
        status_text.text("Analysis Complete!")
        
        if final_results:
            result_df = pd.DataFrame(final_results)
            st.dataframe(result_df)
            
            # Download
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                result_df.to_excel(writer, index=False)
                
            st.download_button(
                label="Download AI Report (Excel)",
                data=buffer.getvalue(),
                file_name="AI_Regression_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.warning("No relevant test cases found after LLM refinement.")
    else:
        st.warning("Please upload files and ensure stories are generated.")
