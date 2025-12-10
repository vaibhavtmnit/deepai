import os
import yaml
from typing import Dict, Optional
from langchain_core.language_models import BaseChatModel

# Deep Agents Imports
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

class DeepSynthesisAgent:
    def __init__(self, llm_backend: BaseChatModel, session_id: str, prompts_path: str = "prompts.yaml"):
        """
        Args:
            llm_backend: The LLM instance.
            session_id: MUST be the same ID as the Discovery Agent to access the notes.
        """
        self.llm = llm_backend
        self.session_id = session_id
        
        # Point to the SAME workspace as the previous agent
        self.workspace_dir = os.path.abspath(os.path.join("workspaces", self.session_id))
        self.prompts = self._load_prompts(prompts_path)

    def _load_prompts(self, path: str) -> Dict[str, str]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Prompts file not found at {path}")
        with open(path, "r") as f:
            return yaml.safe_load(f)

    def run_synthesis(self, 
                      intermediate_filename: str, 
                      output_filename: str, 
                      target_format: str,
                      user_instructions: str,
                      reference_filename: Optional[str] = None) -> str:
        """
        Runs the synthesis agent to generate the structured output.
        """
        
        # 1. Validation: Ensure workspace and intermediate inputs exist
        if not os.path.exists(self.workspace_dir):
            raise FileNotFoundError(f"Workspace for session {self.session_id} does not exist. Run Discovery first.")
        
        # 2. Prepare Prompts
        ref_file_str = reference_filename if reference_filename else "No secondary reference provided."
        
        system_prompt = self.prompts["synthesis_system_prompt"].format(
            workspace_path=self.workspace_dir,
            intermediate_file=intermediate_filename
        )

        task_prompt = self.prompts["synthesis_task_prompt"].format(
            output_filename=output_filename,
            intermediate_file=intermediate_filename,
            reference_file=ref_file_str,
            target_format=target_format,
            user_instructions=user_instructions
        )

        # 3. Setup Backend (Access to the same files)
        fs_backend = FilesystemBackend(root_dir=self.workspace_dir)

        # 4. Create Agent
        print(f"[{self.session_id}] 🏗️ Initializing Synthesis Agent...")
        agent = create_deep_agent(
            model=self.llm,
            system_prompt=system_prompt,
            backend=fs_backend
        )

        # 5. Execution Loop
        config = {"recursion_limit": 50} 
        inputs = {"messages": [("user", task_prompt)]}
        
        try:
            print(f"[{self.session_id}] 🧱 Building {target_format.upper()} Structure...")
            for event in agent.stream(inputs, config=config):
                for key, value in event.items():
                    if key == "agent":
                        msg = value['messages'][-1]
                        if msg.content:
                            print(f"[{self.session_id}] 🤖 Architect: {msg.content[:100]}...")
                        elif hasattr(msg, 'tool_calls') and msg.tool_calls:
                            print(f"[{self.session_id}] 🛠️ {msg.tool_calls[0]['name']} -> {msg.tool_calls[0]['args'].get('path', 'file')}")

        except Exception as e:
            print(f"[{self.session_id}] ❌ Synthesis Failed: {e}")
            return None

        # 6. Verify and Return Result Path
        final_output_path = os.path.join(self.workspace_dir, output_filename)
        if os.path.exists(final_output_path):
            return final_output_path
        else:
            return None