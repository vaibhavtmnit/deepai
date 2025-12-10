import os
import sys
sys.path.append("./")
sys.path.append("./../")
sys.path.append("./../src")
import shutil
import asyncio
import orchestrator
from typing import List, Dict

# Import the real classes
from deep_agent_manager import DeepDiscoveryAgent
from config_topics import TOPIC_CONFIGS

# =========================================================
# 1. DEFINE THE MOCK AGENT (Simulates Phase 1)
# =========================================================
class MockDiscoveryAgent:
    """
    Pretends to be the DeepDiscoveryAgent.
    Instead of calling LLM, it copies our pre-cooked notes to the workspace.
    """
    def __init__(self, llm_backend, session_id, prompts_path="prompts.yaml"):
        self.session_id = session_id
        # Creates the real folder so Phase 2 has somewhere to work
        self.workspace_dir = os.path.abspath(os.path.join("workspaces", self.session_id))
        self.intermediate_file = f"intermediate_extract_{self.session_id}.txt"

    def run_discovery(self, chunks, topic, **kwargs) -> Dict[str, str]:
        print(f"     👻 [MOCK] Bypassing AI Discovery for {self.session_id}...")
        
        # 1. Create Workspace
        if os.path.exists(self.workspace_dir):
            shutil.rmtree(self.workspace_dir)
        os.makedirs(self.workspace_dir)

        # 2. Determine which mock file to use based on the session ID or topic
        # We assume session_id looks like "doc_100_process_extraction"
        # We map the topic name to the file we created in Step 1
        
        mock_source = None
        for config in TOPIC_CONFIGS:
            if config.name in self.session_id:
                mock_source = f"mock_inter_{config.name}.txt"
                break
        
        content = ""
        if mock_source and os.path.exists(mock_source):
            with open(mock_source, "r", encoding="utf-8") as f:
                content = f.read()
            print(f"     ✅ [MOCK] Loaded pre-cooked notes from {mock_source}")
        else:
            content = "No mock data found for this topic."

        # 3. Write the intermediate file into the workspace (So Agent 2 can read it)
        inter_path = os.path.join(self.workspace_dir, self.intermediate_file)
        with open(inter_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "session_id": self.session_id,
            "intermediate_content": content,
            "files_path": self.workspace_dir
        }

# =========================================================
# 2. MONKEY PATCH THE ORCHESTRATOR
# =========================================================
# This tells the orchestrator module: "Whenever you try to use 
# DeepDiscoveryAgent, use MockDiscoveryAgent instead."
orchestrator.DeepDiscoveryAgent = MockDiscoveryAgent

# =========================================================
# 3. RUN THE BATCH (Same logic as batch_runner.py)
# =========================================================
from batch_runner import main as run_batch

if __name__ == "__main__":
    print("🧪 STARTING ORCHESTRATOR TEST SIMULATION")
    print("--------------------------------------------------")
    print("ℹ️  Phase 1 (Discovery) is MOCKED (Zero Cost).")
    print("ℹ️  Phase 2 (Synthesis) is REAL (Uses LLM to generate files).")
    print("--------------------------------------------------")
    
    # Run the standard batch runner, but with the patched agent
    try:
        asyncio.run(run_batch())
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(run_batch())