from dataclasses import dataclass
from typing import Optional, List

@dataclass
class TopicConfig:
    # --- REQUIRED FIELDS ---
    name: str  
    discovery_topic: str
    synthesis_instructions: str
    target_format: str           
    output_suffix: str         
    
    # --- OPTIONAL FIELDS (Mapped to prompts.yaml) ---
    reference_filename: Optional[str] = None 
    reference_content: Optional[str] = None
    
    # Defaults are set to "default_..." but we will override them below
    discovery_system_prompt_key: str = "default_discovery_system" 
    discovery_task_prompt_key: str = "default_discovery_task"
    synthesis_system_prompt_key: str = "default_synthesis_system"
    synthesis_task_prompt_key: str = "default_synthesis_task"


# ==========================================
# CONFIGURATION INSTANCES
# ==========================================

TOPIC_CONFIGS: List[TopicConfig] = [
    # --- TOPIC 1: PROCESS EXTRACTION ---
    TopicConfig(
        name="process_extraction",
        discovery_topic="Extract end-to-end Process Mining steps, actors, and systems.",
        synthesis_instructions="Create a BPMN 2.0 XML file. Use <serviceTask> for automated steps.",
        target_format="BPMN 2.0 XML",
        output_suffix="process_model.bpmn",
        reference_filename="naming_standards.txt",
        reference_content="NAMING CONVENTION: Start events must be named 'StartEvent_1'...",
        
        # Mapping to specific YAML keys
        discovery_system_prompt_key="process_discovery_system",
        discovery_task_prompt_key="process_discovery_task",
        synthesis_system_prompt_key="process_synthesis_system",
        synthesis_task_prompt_key="process_synthesis_task"
    ),

    # --- TOPIC 2: COMPLIANCE AUDIT ---
    TopicConfig(
        name="compliance_audit",
        discovery_topic="Identify all compliance risks, missing approvals, and segregation of duty violations.",
        synthesis_instructions="Create a CSV with columns: Risk_ID, Severity, Description, Mitigation.",
        target_format="CSV",
        output_suffix="compliance_risks.csv",
        reference_filename="risk_matrix.txt",
        reference_content="RISK MATRIX: High = >$10k impact. Medium = >$1k impact.",
        
        # Mapping to specific YAML keys
        discovery_system_prompt_key="compliance_discovery_system",
        discovery_task_prompt_key="compliance_discovery_task",
        synthesis_system_prompt_key="compliance_synthesis_system",
        synthesis_task_prompt_key="compliance_synthesis_task"
    ),

    # --- TOPIC 3: DATA DICTIONARY ---
    TopicConfig(
        name="data_dictionary",
        discovery_topic="Extract all technical field names, SAP Table names, and database fields mentioned.",
        synthesis_instructions="Create a YAML file mapping Business Terms to Technical Field Names.",
        target_format="YAML",
        output_suffix="data_dictionary.yaml",
        
        # Mapping to specific YAML keys
        discovery_system_prompt_key="data_discovery_system",
        discovery_task_prompt_key="data_discovery_task",
        synthesis_system_prompt_key="data_synthesis_system",
        synthesis_task_prompt_key="data_synthesis_task"
    ),

    # --- TOPIC 4: ACTOR ANALYSIS ---
    TopicConfig(
        name="actor_analysis",
        discovery_topic="List all human and digital actors and their specific responsibilities.",
        synthesis_instructions="Create a JSON object listing actors and an array of their tasks.",
        target_format="JSON",
        output_suffix="actors.json",
        
        # Mapping to specific YAML keys
        discovery_system_prompt_key="actor_discovery_system",
        discovery_task_prompt_key="actor_discovery_task",
        synthesis_system_prompt_key="actor_synthesis_system",
        synthesis_task_prompt_key="actor_synthesis_task"
    ),

    # --- TOPIC 5: FINANCIAL IMPACT ---
    TopicConfig(
        name="financial_impact",
        discovery_topic="Extract all monetary values, invoice amounts, and variance thresholds.",
        synthesis_instructions="Summarize financial data into a Markdown report with tables.",
        target_format="Markdown",
        output_suffix="financial_summary.md",
        
        # Mapping to specific YAML keys
        discovery_system_prompt_key="finance_discovery_system",
        discovery_task_prompt_key="finance_discovery_task",
        synthesis_system_prompt_key="finance_synthesis_system",
        synthesis_task_prompt_key="finance_synthesis_task"
    )
]