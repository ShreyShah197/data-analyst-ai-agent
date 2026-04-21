from typing import TypedDict, Annotated, List, Dict, Any
import operator

class SurveyGPTState(TypedDict):
    # --- Core Tracking ---
    messages: Annotated[list, operator.add]
    model_name: str
    
    # --- Routing & Firewall Flags ---
    is_ap_domain: bool
    is_simple_query: bool
    
    # --- Extracted Data ---
    entities: dict
    
    # --- Pipeline Payloads ---
    # This now holds the SQL queries AND the fetched database results
    sql_analytics_plan: List[Dict[str, Any]] 
    
    # This holds your final UIWidgets ready for the frontend
    proactive_insights: List[Dict[str, Any]] 
    
    # --- Billing Metrics ---
    input_tokens: Annotated[int, operator.add]
    output_tokens: Annotated[int, operator.add]
