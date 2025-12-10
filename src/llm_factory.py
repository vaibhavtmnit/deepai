import os
import sys
from dotenv import load_dotenv

# Import LangChain provider classes
from langchain_openai import AzureChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables from .env file
load_dotenv()

def get_azure_gpt4o(temperature: float = 0):
    """
    Creates an instance of AzureChatOpenAI using GPT-4o.
    Ensure AZURE_OPENAI_ variables are set in your .env file.
    """
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview")

    if not api_key or not endpoint:
        print("❌ Error: Azure API Key or Endpoint missing in .env")
        sys.exit(1)

    print(f"🔌 Connecting to Azure OpenAI (Deployment: {deployment})...")
    
    llm = AzureChatOpenAI(
        azure_deployment=deployment,
        api_version=api_version,
        azure_endpoint=endpoint,
        api_key=api_key,
        temperature=temperature,
        max_retries=10
    )
    return llm

def get_google_gemini(model_name: str = "gemini-2.0-flash-exp", temperature: float = 0):
    """
    Creates an instance of ChatGoogleGenerativeAI.
    
    NOTE: As of late 2024/early 2025, 'gemini-2.0-flash-exp' is the latest preview.
    If 'Gemini 3' becomes available, simply update the 'model_name' argument
    or pass "gemini-3.0" when calling this function.
    """
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("❌ Error: Google API Key missing in .env")
        #sys.exit(1)

    print(f"🔌 Connecting to Google Gemini (Model: {model_name})...")

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key="",
        temperature=temperature,
        max_retries=2,
        # Safety settings can be adjusted here if the model refuses to process business logs
        safety_settings=None 
    )
    return llm

def get_llm_backend(provider: str = "azure", temperature: float = 0):
    """
    Factory function to return the requested LLM backend.
    
    Args:
        provider (str): 'azure' or 'gemini'
        temperature (float): 0 for deterministic extraction, 0.7 for creative writing.
    """
    provider = provider.lower()
    
    if provider == "azure":
        return get_azure_gpt4o(temperature)
    
    elif provider == "gemini":
        # You can change the default model here to "gemini-3.0" whenever it is released
        return get_google_gemini(model_name="gemini-2.0-flash-lite", temperature=temperature)
    
    else:
        raise ValueError(f"Unknown provider: {provider}. Please use 'azure' or 'gemini'.")

# ------------------------------------------------------------------
# Test block to verify connections when running this file directly
# ------------------------------------------------------------------
if __name__ == "__main__":
    try:
        # Test Azure
        # print("\n--- Testing Azure GPT-4o ---")
        # llm_azure = get_llm_backend("azure")
        # res_azure = llm_azure.invoke("Hello, are you GPT-4o?")
        # print(f"Response: {res_azure.content}")

        # Test Gemini
        print("\n--- Testing Google Gemini ---")
        llm_gemini = get_llm_backend("gemini")
        res_gemini = llm_gemini.invoke("Hello, which Gemini version are you?")
        print(f"Response: {res_gemini.content}")
        
    except Exception as e:
        print(f"\n❌ Connection Test Failed: {e}")