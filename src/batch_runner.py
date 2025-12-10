import asyncio
import os
import csv
from typing import List
from concurrent.futures import ThreadPoolExecutor

from llm_factory import get_llm_backend
from orchestrator import DocumentOrchestrator
from config_topics import TOPIC_CONFIGS  # Imported to get column headers

# Configuration
CONCURRENT_DOCS = 3
TOTAL_DOCS_TO_SIMULATE = 5

async def run_document_task(doc_id: str, original_filename: str, chunks: List[str], llm, semaphore):
    """
    Async wrapper for the blocking Orchestrator logic.
    """
    async with semaphore:
        print(f"🚦 [Batch] Acquired lock for {doc_id}. Processing...")
        
        loop = asyncio.get_running_loop()
        orchestrator = DocumentOrchestrator(llm)
        
        # Run blocking code in thread
        result = await loop.run_in_executor(
            None, 
            orchestrator.process_single_document, 
            doc_id, 
            chunks,
            original_filename      
        )
        
        print(f"✅ [Batch] Finished {doc_id}")
        return result

def load_mock_chunks(doc_id: str) -> List[str]:
    """Mock data loader."""
    chunks = []
    # Assuming chunk_0.txt exists in current dir
    for i in range(3): 
        fname = f"chunk_{i}.txt"
        if os.path.exists(fname):
            with open(fname, "r", encoding="utf-8") as f:
                content = f"DOC_ID_MARKER: {doc_id}\n" + f.read()
                chunks.append(content)
    return chunks

def save_results_to_csv(results: List[dict], filename: str):
    """
    Flattens the complex nested JSON results into a simple CSV table.
    """
    # 1. Define Headers
    # Standard columns
    headers = ["Document_ID", "Original_Filename", "Overall_Status"]
    
    # Dynamic columns based on the config topics
    # e.g., "process_extraction_Path", "compliance_audit_Path"
    for config in TOPIC_CONFIGS:
        headers.append(f"{config.name}_Path")

    print(f"\n💾 Saving CSV Report to: {filename}...")

    with open(filename, mode='w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()

        for res in results:
            # Start with base info
            row = {
                "Document_ID": res.get("document_id"),
                "Original_Filename": res.get("original_filename"),
                "Overall_Status": res.get("status")
            }

            # Extract paths for each topic
            outputs = res.get("outputs", {})
            
            for config in TOPIC_CONFIGS:
                topic_name = config.name
                col_name = f"{topic_name}_Path"
                
                # Check if this topic has an entry
                if topic_name in outputs:
                    topic_data = outputs[topic_name]
                    # If success, grab the absolute path, otherwise label the error
                    if topic_data.get("status") == "success":
                        row[col_name] = topic_data.get("absolute_path")
                    else:
                        # e.g. "SKIPPED" or "ERROR: timeout"
                        row[col_name] = f"FAILED: {topic_data.get('status', 'unknown')}"
                else:
                    row[col_name] = "N/A"

            writer.writerow(row)

#TODO implement load_document function
def load_document():

    docs = []

    return docs

async def main():
    # 1. Setup Shared LLM
    llm = get_llm_backend(provider="azure", temperature=0)
    
    # 2. Setup Parallel Control
    semaphore = asyncio.Semaphore(CONCURRENT_DOCS)
    tasks = []

    docs = load_document()

    TOTAL_DOCS_TO_SIMULATE = len(docs)

    print(f"🚀 Starting Batch Run: {TOTAL_DOCS_TO_SIMULATE} Documents")
    
    # 3. Create Tasks
    for i in range(TOTAL_DOCS_TO_SIMULATE):
        doc_id = f"doc_{100 + i}" 
        chunks = docs[i].get("chunks")
        original_filename = docs[i].get("original_filename")
        
        if not chunks:
            print(f"⚠️ No chunks found for {doc_id}.")
            continue

        tasks.append(run_document_task(doc_id, original_filename, chunks, llm, semaphore))

    # 4. Gather Results
    results = await asyncio.gather(*tasks)

    # 5. Save as CSV
    save_results_to_csv(results, "final_execution_report.csv")

    print(f"\n🎉 Batch Complete.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(main())