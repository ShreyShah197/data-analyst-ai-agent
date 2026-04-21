import os
import json
from typing import Any

def save_workflow_diagram(app: Any, filename: str = "survey_gpt_workflow.png") -> bool:
    """
    Generates a Mermaid PNG diagram from a compiled graph application and saves it.

    Args:
        app: The compiled graph application (e.g., LangGraph CompiledStateGraph).
        filename (str): The destination file path.

    Returns:
        bool: True if the file was saved successfully, False otherwise.
    """
    print(f"Attempting to generate diagram and save to '{filename}'...")
    
    try:
        # 1. Generate the image data
        image_data = app.get_graph().draw_mermaid_png()
        
        # 2. Save it to the specified file
        with open(filename, "wb") as f:
            f.write(image_data)
            
        print(f"Success! Diagram saved as '{filename}'. Open this file to view it.")
        return True
        
    except Exception as e:
        print(f"Could not generate diagram: {e}")
        print("Hint: Ensure you have the necessary dependencies installed for rendering.")
        return False
