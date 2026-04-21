from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict, Any
from orchestrator.constants import AP_GROUPS, AP_PARTIES, AP_ALLIANCES, AP_CMS, AP_SENTIMENTS


class DemographicFilter(BaseModel):
    group_name: AP_GROUPS = Field(description="The category, e.g., 'Gender', 'Area', 'Caste', 'Age', 'Assembly', 'PC', 'Zone', 'Occupation', 'State', 'Social Category', 'Religion', 'District', 'Education'")
    subgroup_name: str = Field(description="MUST EXACTLY match a string from the EXACT SUBGROUP DICTIONARY provided in the prompt.")

class CombinedQueryAnalysis(BaseModel):
    # --- FIREWALL FIELDS ---
    status: Literal["ALLOWED", "BLOCKED"] = Field(
        description="ALLOWED for AP Election queries, BLOCKED otherwise."
    )
    is_simple: bool = Field(
        description="True if asking for a direct, single metric text retrieval. False if asking for charts, graphs, summaries, trends, or deep insights."
    )
    
    # --- ENTITY MAPPER FIELDS ---
    demographics: Optional[List[DemographicFilter]] = Field(
        default=None, 
        description="A list of ALL demographic groups and subgroups mentioned in the query."
    )
    parties: Optional[List[AP_PARTIES]] = Field(
        default=None,
        description="A list of ALL recognized parties mentioned in the query."
    ) 
    alliances: Optional[List[AP_ALLIANCES]] = Field(
        default=None,
        description="A list of ALL recognized alliances mentioned in the query."
    ) 
    cm_candidates: Optional[List[AP_CMS]] = Field(
        default=None,
        description="A list of ALL recognized CM candidates mentioned in the query."
    ) 
    sentiments: Optional[List[AP_SENTIMENTS]] = Field(
        default=None,
        description="A list of ALL recognized sentiments mentioned in the query."
    )
    
    date_filter: Optional[str] = Field(
        default="LATEST",
        description="If the user asks for a specific date/month, extract it. Otherwise, output 'LATEST'."
    )
    
    is_generic: Optional[bool] = Field(
        description="Set to True ONLY if the user asks a broad summary question without specifying entities."
    )

class AnalyticalDeliverable(BaseModel):
    title: str = Field(description="A clear, professional title for this insight.")
    sql: str = Field(description="The flawless PostgreSQL query to fetch this data.")
    
    output_format: Literal['insight_only', 'chart', 'table'] = Field(
        description="CRITICAL: Use 'insight_only' for summaries, 'chart' for visuals, and 'table' ONLY if explicitly requested."
    )   
    chart_type: Optional[Literal['bar', 'pie', 'line']] = Field(
        default=None,
        description="If output_format is 'chart', specify 'bar', 'pie', or 'line'."
    )
    query_rationale: str = Field(
        description="Why are we running this query? What hypothesis are we testing?"
    )
    data: Optional[List[Dict[str, Any]]] = Field(default=None)

class FastSQLResponse(BaseModel):
    sql: str = Field(
        description="The flawless PostgreSQL query to fetch the requested metric. MUST be exactly one query."
    )

class GeneratedSQLPlan(BaseModel):
    queries: List[AnalyticalDeliverable] = Field(
        description="A list of analytical deliverables. Use 1 query for specific requests, or 3-4 for generic chart requests."
    )

class ChartConfig(BaseModel):
    x_axis_key: Optional[str] = Field(default=None)
    y_axis_keys: Optional[List[str]] = Field(default=None)
    pie_label_keys: Optional[List[str]] = Field(default=None)

class UIWidget(BaseModel):
    title: str = Field(description="The polished title.")
    insight_narrative: str = Field(description="The deep, data-backed analytical text.")
    output_format: Literal['insight_only', 'chart', 'table'] = Field(
        description="Must perfectly match the upstream plan: 'insight_only', 'chart' or 'table'"
    )
    chart_type: Optional[str] = Field(default=None)
    chart_config: Optional[ChartConfig] = Field(default=None)

class FinalDashboardPayload(BaseModel):
    widgets: List[UIWidget]

class QueryRequest(BaseModel):
    query: str
    model: str

class FirewallResponse(BaseModel):
    status: Literal["ALLOWED", "BLOCKED"] = Field(
        description="Must be ALLOWED if related to AP politics/elections, otherwise BLOCKED."
    )
    is_simple: bool = Field(
        description="True if the user asks for a direct metric. False if they ask for charts, summaries, or dashboards."
    )

class FastInsightPayload(BaseModel):
    insight_narrative: str = Field(
        description="The single, highly professional and clinical sentence revealing the metric."
    )