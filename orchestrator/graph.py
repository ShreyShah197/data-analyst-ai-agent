from langgraph.graph import StateGraph, START, END
from orchestrator.state import SurveyGPTState
from orchestrator.nodes import (
    sql_agent_node,
    db_executor_node,
    proactive_analyst_node,
    fast_sql_agent_node,
    combined_analyzer_node,
    route_after_analyzer,
)
# Initialize graph with SurveyGPTState
workflow = StateGraph(SurveyGPTState)

# Add Nodes
workflow.add_node("combined_analyzer", combined_analyzer_node)
workflow.add_node("fast_sql_agent", fast_sql_agent_node)
workflow.add_node("sql_agent", sql_agent_node)
workflow.add_node("db_executor", db_executor_node)
workflow.add_node("proactive_analyst", proactive_analyst_node)

# Add Edges
workflow.set_entry_point("combined_analyzer")

# Add Conditional Route
workflow.add_conditional_edges(
    "combined_analyzer",
    route_after_analyzer,
    {
        "__end__": END,                  # Reject off-topic queries immediately
        "fast_sql_agent": "fast_sql_agent",   # Simple queries go here
        "sql_agent": "sql_agent"      # Charts, dashboards, summaries go here
    }
)

# Funnel both SQL paths into the DB executor
workflow.add_edge("fast_sql_agent", "db_executor")
workflow.add_edge("sql_agent", "db_executor")

# Finish the linear pipeline
workflow.add_edge("db_executor", "proactive_analyst")
workflow.add_edge("proactive_analyst", END)

# Compile
langgraph_app = workflow.compile()
