from typing import Literal
from orchestrator.state import SurveyGPTState
from orchestrator.prompts import SQL_AGENT_PROMPT, PROACTIVE_ANALYST_PROMPT, FAST_SQL_AGENT_PROMPT, FAST_ANALYST_PROMPT, COMBINED_ROUTER_MAPPER_PROMPT
from orchestrator.models import GeneratedSQLPlan, UIWidget, FirewallResponse, FastSQLResponse, AnalyticalDeliverable, FastInsightPayload, CombinedQueryAnalysis
from database.executor import get_live_table_context, execute_single_sql
from orchestrator.constants import AP_SUBGROUP_CATALOG
from orchestrator.llm_factory import get_llm
import logging, sys
import asyncio
import time


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[ logging.StreamHandler(sys.stdout),])
logger = logging.getLogger(__name__)


def combined_analyzer_node(state: SurveyGPTState) -> SurveyGPTState:
    """Acts as a firewall and intercepts jargon/entities in a single LLM call."""
    start_time = time.perf_counter()
    logger.info("Executing Combined Classifier & Mapper...")
    
    llm = get_llm(state.get("model_name", "claude-sonnet-4-20250514"))
    last_message = state["messages"][-1]
    query_text = last_message.content if hasattr(last_message, "content") else str(last_message)
    
    structured_llm = llm.with_structured_output(CombinedQueryAnalysis, include_raw=True)
    chain = COMBINED_ROUTER_MAPPER_PROMPT | structured_llm
    
    response = chain.invoke({
        "query": query_text, 
        "subgroup_catalog": AP_SUBGROUP_CATALOG
    })
    
    parsed_model: CombinedQueryAnalysis = response["parsed"]
    raw_message = response["raw"]

    if parsed_model.status == "ALLOWED":
        logger.info(f"[GUARDRAIL] ALLOWED | Simple: {parsed_model.is_simple} | Entities extracted.")
    else:
        logger.warning(f"[GUARDRAIL] REJECTED | Reason: Off-topic or unsafe prompt")

    entities_dict = {}
    if parsed_model.demographics:
        entities_dict["demographics"] = [
            {"group_name": d.group_name, "subgroup_name": d.subgroup_name} 
            for d in parsed_model.demographics
        ]
        
    if parsed_model.parties: entities_dict["parties"] = parsed_model.parties
    if parsed_model.alliances: entities_dict["alliances"] = parsed_model.alliances
    if parsed_model.cm_candidates: entities_dict["cm_candidates"] = parsed_model.cm_candidates
    if parsed_model.sentiments: entities_dict["sentiments"] = parsed_model.sentiments
    if parsed_model.date_filter: entities_dict["date_filter"] = parsed_model.date_filter
    
    if parsed_model.is_generic:
        entities_dict["demographics"] = [
            {"group_name": "State", "subgroup_name": "State VS"}
        ] 

    usage = raw_message.usage_metadata or {}
    in_tokens = usage.get("input_tokens", 0)
    out_tokens = usage.get("output_tokens", 0)
    
    execution_time = time.perf_counter() - start_time
    logger.info(f"Combined node finished! It took {execution_time:.4f} seconds.")

    return {
        "is_ap_domain": parsed_model.status == "ALLOWED",
        "is_simple_query": parsed_model.is_simple,
        "entities": entities_dict,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens
    }


def sql_agent_node(state: SurveyGPTState) -> SurveyGPTState:
    """Generates precise PostgreSQL for complex paths."""
    start_time = time.perf_counter()
    logger.info("Executing SQL Agent...")
    
    llm = get_llm(state.get("model_name", "claude-sonnet-4-20250514"))
    structured_llm = llm.with_structured_output(GeneratedSQLPlan, include_raw=True)
    
    logger.info("Fetching live database context via MCP...")
    live_db_context = get_live_table_context()
    
    sql_chain = SQL_AGENT_PROMPT | structured_llm
    user_query = state["messages"][-1] if isinstance(state["messages"], list) else state["messages"]
    
    response = sql_chain.invoke({
        "user_query": user_query,
        "mapped_entities": state["entities"],
        "db_schema": live_db_context  
    })
    
    generated_plan: GeneratedSQLPlan = response["parsed"]
    raw_message = response["raw"]
    
    formatted_plan = [query.model_dump() for query in generated_plan.queries]
    
    usage = raw_message.usage_metadata or {}
    in_tokens = usage.get("input_tokens", 0)
    out_tokens = usage.get("output_tokens", 0)
    
    execution_time = time.perf_counter() - start_time
    logger.info(f"SQL Agent node finished! It took {execution_time:.4f} seconds.")
    
    return {
        "sql_analytics_plan": formatted_plan,
        "error_count": 0,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens
    }


def fast_sql_agent_node(state: SurveyGPTState) -> SurveyGPTState:
    """Generates precise PostgreSQL for simple paths."""
    start_time = time.perf_counter()
    logger.info("Executing Fast SQL Agent...")
    
    llm = get_llm(state.get("model_name", "claude-sonnet-4-20250514"))
    structured_fast_llm = llm.with_structured_output(FastSQLResponse, include_raw=True)
    live_db_context = get_live_table_context()

    fast_sql_chain = FAST_SQL_AGENT_PROMPT | structured_fast_llm
    user_query = state["messages"][-1] if isinstance(state["messages"], list) else state["messages"]
    
    response = fast_sql_chain.invoke({
        "user_query": user_query,
        "mapped_entities": state["entities"],
        "db_schema": live_db_context  
    })
    
    parsed_model: FastSQLResponse = response["parsed"]
    raw_message = response["raw"]
    
    fast_deliverable = AnalyticalDeliverable(
        title="Quick Metric Retrieval",
        sql=parsed_model.sql,
        output_format="insight_only",
        chart_type=None,
        query_rationale="Fast path metric execution.",
        data=None
    )
    
    # Pack it into the same list structure so DB Executor handles it seamlessly
    formatted_plan = [fast_deliverable.model_dump()]

    usage = raw_message.usage_metadata or {}
    in_tokens = usage.get("input_tokens", 0)
    out_tokens = usage.get("output_tokens", 0)
    
    execution_time = time.perf_counter() - start_time
    logger.info(f"Fast SQL Agent node finished! It took {execution_time:.4f} seconds.")
    
    return {
        "sql_analytics_plan": formatted_plan,
        "error_count": 0,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens
    }

def db_executor_node(state: SurveyGPTState) -> SurveyGPTState:
    """Executes SQL queries and drops failed ones."""
    start_time = time.perf_counter()
    logger.info("Executing DB Executor...")
    
    analytics_plan = state.get("sql_analytics_plan", [])
    successful_plan = []
    
    for item in analytics_plan:
        # It's already a dict from upstream .model_dump()
        sql_query = item.get("sql")
        
        if not sql_query:
            continue
            
        try:
            fetched_data = execute_single_sql(sql_query)
            item["data"] = fetched_data
            successful_plan.append(item)
        except Exception as e:
            logger.warning(f"Dropping deliverable '{item.get('title')}' due to SQL error: {str(e)}")
            
    execution_time = time.perf_counter() - start_time
    logger.info(f"DB Executor node finished! It took {execution_time:.4f} seconds.")
    
    return {
        "sql_analytics_plan": successful_plan
    }

async def process_single_widget(deliverable: dict, model_name: str):
    if not deliverable.get("data"):
        return None, 0, 0 

    llm = get_llm(model_name)
    structured_llm = llm.with_structured_output(UIWidget, include_raw=True)
    chain = PROACTIVE_ANALYST_PROMPT | structured_llm
    
    response = await chain.ainvoke({
        "title": deliverable.get("title"),
        "output_format": deliverable.get("output_format"),
        "chart_type": deliverable.get("chart_type"),
        "query_rationale": deliverable.get("query_rationale"),
        "raw_data": deliverable.get("data")
    })
    
    llm_output: UIWidget = response["parsed"]
    raw_message = response["raw"]
    
    usage = raw_message.usage_metadata or {}
    in_tok = usage.get("input_tokens", 0)
    out_tok = usage.get("output_tokens", 0)
    
    final_widget = llm_output.model_dump() 
    final_widget["raw_data"] = deliverable.get("data")
    
    return final_widget, in_tok, out_tok


async def gather_all_widgets(plan_with_data: list, model_name: str):
    tasks = [process_single_widget(item, model_name) for item in plan_with_data]
    results = await asyncio.gather(*tasks)
    
    valid_widgets = []
    total_in = 0
    total_out = 0
    
    for res in results:
        if res[0] is not None: 
            valid_widgets.append(res[0])
            total_in += res[1]
            total_out += res[2]
            
    return valid_widgets, total_in, total_out


async def proactive_analyst_node(state: SurveyGPTState) -> SurveyGPTState:
    """Generates narratives blazingly fast."""
    start_time = time.perf_counter()
    logger.info("Executing Proactive Analyst node...")
    
    plan_with_data = state.get("sql_analytics_plan", [])
    is_simple_query = state.get("is_simple_query", False)
    model_name = state.get("model_name", "claude-sonnet-4-20250514")
    
    in_tokens = 0
    out_tokens = 0

    # If DB Executor dropped everything (e.g., SQL failed), return early
    if not plan_with_data:
        return {"proactive_insights": [], "input_tokens": 0, "output_tokens": 0}

    if is_simple_query:
        llm = get_llm(model_name)
        structured_llm = llm.with_structured_output(FastInsightPayload, include_raw=True)
        chain = FAST_ANALYST_PROMPT | structured_llm
        user_query = state["messages"][-1] if isinstance(state["messages"], list) else state["messages"]
        
        response = await chain.ainvoke({
            "user_query": user_query,
            "raw_data": plan_with_data[0].get("data")
        })

        llm_output: FastInsightPayload = response["parsed"]
        raw_message = response["raw"]
        
        usage = raw_message.usage_metadata or {}
        in_tokens = usage.get("input_tokens", 0)
        out_tokens = usage.get("output_tokens", 0)

        fast_widget = UIWidget(
            title=plan_with_data[0].get("title"), 
            insight_narrative=llm_output.insight_narrative,
            output_format="insight_only", 
            chart_type=None,
            chart_config=None
        )
        final_ui_payload = [fast_widget.model_dump()]

    else:
        final_ui_payload, in_tokens, out_tokens = await gather_all_widgets(plan_with_data, model_name)
        
    execution_time = time.perf_counter() - start_time
    logger.info(f"Proactive Analyst node finished! It took {execution_time:.4f} seconds.")
    
    return {
        "proactive_insights": final_ui_payload,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens
    }

def route_after_analyzer(state: SurveyGPTState) -> Literal["fast_sql_agent", "sql_agent", "__end__"]:
    """Routes the query based on firewall status and complexity."""
    
    # 1. Firewall Check: If blocked, skip the rest of the graph
    if not state.get("is_ap_domain", False):
        logger.warning("Query Blocked. Routing to END.")
        return "__end__"
    
    # 2. Complexity Check: Route to appropriate SQL agent
    if state.get("is_simple_query", False):
        logger.info("Simple Query detected. Routing to fast_sql_agent.")
        return "fast_sql_agent"
    else:
        logger.info("Complex Query detected. Routing to sql_agent.")
        return "sql_agent"