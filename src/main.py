import os
import sys
sys.path.append("./")
sys.path.append("./../")
sys.path.append("./../tests")
import uuid
from llm_factory import get_llm_backend
from deep_agent_manager import DeepDiscoveryAgent
from input import test_input 

def load_local_chunks(num_chunks=5):
    """Helper to load the chunks generated in the previous step."""
    chunks = []
    for i in range(num_chunks):
        filename = f"chunk_{i}.txt" 
        # Assuming chunks are in current dir or specific folder.
        # If you saved them in 'agent_workspace' in the previous step, adjust path.
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                chunks.append(f.read())
        else:
            print(f"⚠️ Warning: {filename} not found.")
    return chunks

def main():
    # 1. Setup Backend
    # Switch to "azure" or "gemini"
    llm = get_llm_backend(provider="gemini", temperature=0) 

    # 2. Prepare Data
    chunks = test_input
    if not chunks:
        print("No chunks found. Please ensure chunk_0.txt...chunk_4.txt exist.")
        return

    # 3. Define Task
    topic = "Extract the end-to-end Process Mining steps for the Invoice-to-Cash process. Identify the T-Codes, Systems, and specific Business Rules."
    
    # Generate a random session ID
    session_id = f"sess_{uuid.uuid4().hex[:8]}"

    # 4. Instantiate Agent
    manager = DeepDiscoveryAgent(
        llm_backend=llm,
        session_id=session_id,
        prompts_path="prompts.yaml"
    )

    print(f"🚀 Initializing Agent for Session: {session_id}")
    
    # 5. Run Extraction
    result = manager.run_discovery(chunks, topic)

    # 6. Display Results
    print("\n" + "="*50)
    print("EXTRACTED REPORT")
    print("="*50)
    
    if result["final_report"]:
        print(result["final_report"])
    else:
        print("❌ No final report generated.")
        print("Check intermediate notes:")
        print(result["intermediate_content"])

    print(f"\n📁 Files saved in: {result['files_path']}")

if __name__ == "__main__":
    main()