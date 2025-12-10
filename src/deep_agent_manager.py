import os
import shutil
import yaml
from typing import List, Dict, Any
from langchain_core.language_models import BaseChatModel

# --- IMPORTS FOR DEEP AGENTS ---
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend  # <--- CRITICAL IMPORT

class DeepDiscoveryAgent:
    def __init__(self, llm_backend: BaseChatModel, session_id: str, prompts_path: str = "prompts.yaml"):
        self.llm = llm_backend
        self.session_id = session_id
        self.prompts = self._load_prompts(prompts_path)
        
        # Ensure we have an absolute path for the backend to work correctly
        self.workspace_dir = os.path.abspath(os.path.join("workspaces", self.session_id))
        
        # Define file names
        self.intermediate_file = f"intermediate_extract_{self.session_id}.txt"
        self.final_file = f"final_report_{self.session_id}.txt"

    def _load_prompts(self, path: str) -> Dict[str, str]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Prompts file not found at {path}")
        with open(path, "r") as f:
            return yaml.safe_load(f)

    def _setup_workspace(self, chunks: List[str]):
        """Creates the physical folder and writes chunk files."""
        if os.path.exists(self.workspace_dir):
            shutil.rmtree(self.workspace_dir)
        os.makedirs(self.workspace_dir)

        print(f"[{self.session_id}] Workspace ready at: {self.workspace_dir}")

        for i, content in enumerate(chunks):
            file_path = os.path.join(self.workspace_dir, f"chunk_{i}.txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        
        return len(chunks)

    def run_discovery(self, chunks: List[str], topic: str) -> Dict[str, str]:
        # 1. Setup Physical Files
        chunk_count = self._setup_workspace(chunks)

        # 2. Format Prompts
        # Note: We tell the agent about files, but the backend handles the access.
        system_prompt = self.prompts["system_prompt"].format(
            workspace_path=self.workspace_dir,
            intermediate_filename=self.intermediate_file,
            final_filename=self.final_file
        )

        user_task = self.prompts["task_prompt"].format(
            chunk_count=chunk_count,
            topic=topic,
            intermediate_filename=self.intermediate_file,
            final_filename=self.final_file
        )

        # 3. Create Backend Instance
        # This bridges the agent's "read_file" tool to your actual hard drive
        fs_backend = FilesystemBackend(root_dir=self.workspace_dir)

        # 4. Instantiate the Deep Agent
        print(f"[{self.session_id}] Initializing Deep Agent with Local Backend...")
        agent = create_deep_agent(
            model=self.llm,
            system_prompt=system_prompt,
            backend=fs_backend,  # <--- THIS WAS MISSING
        )

        # 5. Run the Agent
        # We define a recursion limit to allow deep dives (reading multiple files)
        config = {"recursion_limit": 50} 
        inputs = {"messages": [("user", user_task)]}

        try:
            print(f"[{self.session_id}] 🧠 Agent thinking...")
            for event in agent.stream(inputs, config=config):
                # Debugging: Print tool calls to see what's happening
                for key, value in event.items():
                    if key == "agent":
                        msg = value['messages'][-1]
                        # If content is empty, it might be a tool call
                        if msg.content:
                            print(f"[{self.session_id}] 🤖 Thought: {msg.content[:100]}...")
                        elif hasattr(msg, 'tool_calls') and msg.tool_calls:
                            print(f"[{self.session_id}] 🛠️ Calling Tool: {msg.tool_calls[0]['name']}")
                    elif key == "tools":
                        print(f"[{self.session_id}] 📄 Tool Result Received")

        except Exception as e:
            print(f"[{self.session_id}] ❌ Error during execution: {e}")

        # 6. Retrieve Results
        results = {
            "session_id": self.session_id,
            "intermediate_content": None,
            "final_report": None,
            "files_path": self.workspace_dir
        }

        # The agent should have written these files to the workspace_dir
        inter_path = os.path.join(self.workspace_dir, self.intermediate_file)
        final_path = os.path.join(self.workspace_dir, self.final_file)

        if os.path.exists(inter_path):
            with open(inter_path, "r", encoding="utf-8") as f:
                results["intermediate_content"] = f.read()
        
        if os.path.exists(final_path):
            with open(final_path, "r", encoding="utf-8") as f:
                results["final_report"] = f.read()
        
        return results