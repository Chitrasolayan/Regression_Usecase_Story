import pandas as pd
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("OPEN_ROUTER_KEY")
if not api_key:
    raise RuntimeError("OPEN_ROUTER_KEY is not set.")

openrouter_base_url = "https://openrouter.ai/api/v1"

def generate_jira_stories():
    print("Initializing LLM for story generation...")
    llm = ChatOpenAI(
        api_key=api_key,
        base_url=openrouter_base_url,
        model="openai/gpt-3.5-turbo",
        temperature=0.7
    )

    prompt = ChatPromptTemplate.from_template(
        """Generate 20 realistic Jira stories for the Flipkart e-commerce application.
        Focus on critical features like Login, Checkout, Payment, Search, and Cart.
        
        For each story, provide:
        1. Story ID (e.g., STORY-101)
        2. Description (A brief summary of the feature)
        3. Acceptance Criteria (Bullet points of what needs to be verified)
        4. Functionality Label (e.g., Checkout, Payment, Search)
        5. Comments (Any developer notes or priority)

        Format the output as a JSON list of dictionaries with keys: "Story ID", "Description", "Acceptance Criteria", "Functionality label", "comments".
        Ensure the output is valid JSON.
        """
    )

    print("Generating stories...")
    chain = prompt | llm
    result = chain.invoke({})
    
    # Parse the JSON output
    import json
    try:
        content = result.content
        # Clean up code blocks if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
            
        stories = json.loads(content.strip())
        
        # Create DataFrame
        df = pd.DataFrame(stories)
        
        # Export to Excel
        output_file = "jira_stories.xlsx"
        df.to_excel(output_file, index=False)
        print(f"Successfully generated {len(df)} Jira stories and saved to '{output_file}'")
        
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON response: {e}")
        print("Raw content:", result.content)
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    generate_jira_stories()
