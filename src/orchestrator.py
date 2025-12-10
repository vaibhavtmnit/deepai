import os
from typing import List, Dict, Optional

from deep_agent_manager import DeepDiscoveryAgent
from deep_synthesis_agent import DeepSynthesisAgent
from config_topics import TOPIC_CONFIGS, TopicConfig

class DocumentOrchestrator:
    def __init__(self, llm_backend):
        self.llm = llm_backend

    def _create_topic_reference_file(self, workspace_path: str, filename: str, content: str):
        if filename and content:
            path = os.path.join(workspace_path, filename)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return filename
        return None

    def process_single_document(self, 
                                doc_id: str, 
                                chunks: List[str], 
                                original_filename: str = "unknown_source.txt") -> Dict:
        """
        Args:
            doc_id: Unique ID for the document (e.g., 'doc_100')
            chunks: The list of text content.
            original_filename: The actual name of the source file (e.g. 'Invoice_A.pdf') for tracking.
        """
        print(f"\n📂 [Doc: {doc_id}] Processing: {original_filename}")
        
        # MASTER RECORD
        # This will be returned to the batch runner to save in the final summary.
        doc_result = {
            "document_id": doc_id,
            "original_filename": original_filename, # <--- Track Original Name
            "status": "processing",
            "outputs": {}
        }

        for config in TOPIC_CONFIGS: 
            config: TopicConfig = config 
            
            # Create Session ID (Isolation)
            safe_topic = config.name.replace(" ", "_")
            topic_session_id = f"{doc_id}_{safe_topic}"
            
            # 1. DYNAMIC FILENAME GENERATION
            # We prefix the Doc ID to the output suffix defined in config
            # e.g., "doc_100" + "_" + "process_model.bpmn"
            dynamic_output_name = f"{doc_id}_{config.output_suffix}"

            print(f"  ➡️ [Topic: {config.name}] Target: {dynamic_output_name}")

            try:
                # --- PHASE 1: DISCOVERY ---
                discovery_agent = DeepDiscoveryAgent(self.llm, topic_session_id)
                disc_result = discovery_agent.run_discovery(
                    chunks=chunks,
                    topic=config.discovery_topic,
                    system_prompt_key=config.discovery_system_prompt_key,
                    task_prompt_key=config.discovery_task_prompt_key
                )

                if not disc_result["intermediate_content"]:
                    print(f"     ⚠️ Discovery empty for {config.name}")
                    doc_result["outputs"][config.name] = {"status": "skipped_no_data"}
                    continue

                # --- PHASE 2: SYNTHESIS ---
                synthesis_agent = DeepSynthesisAgent(self.llm, topic_session_id)
                
                ref_file = self._create_topic_reference_file(
                    workspace_path=disc_result["files_path"],
                    filename=config.reference_filename,
                    content=config.reference_content
                )

                # We pass the NEW dynamic filename here
                final_path = synthesis_agent.run_synthesis(
                    intermediate_filename=f"intermediate_extract_{topic_session_id}.txt",
                    output_filename=dynamic_output_name, # <--- Pass the unique name
                    target_format=config.target_format,
                    user_instructions=config.synthesis_instructions,
                    reference_filename=ref_file,
                    system_prompt_key=config.synthesis_system_prompt_key,
                    task_prompt_key=config.synthesis_task_prompt_key
                )

                # Update Master Record
                doc_result["outputs"][config.name] = {
                    "session_id": topic_session_id,
                    "final_filename": dynamic_output_name,
                    "absolute_path": final_path, # <--- Full path to file
                    "status": "success" if final_path else "failed"
                }

            except Exception as e:
                print(f"     ❌ Error: {e}")
                doc_result["outputs"][config.name] = {"status": "error", "message": str(e)}

        doc_result["status"] = "completed"
        return doc_result