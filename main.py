from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from orchestrator.models import QueryRequest
import logging
import time
from orchestrator.graph import langgraph_app 
import sys, os, json
from auth import get_current_user
from database.executor import log_request
from langchain_core.messages import HumanMessage
from fastapi.responses import StreamingResponse
import asyncio

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[ logging.StreamHandler(sys.stdout),])
logger = logging.getLogger(__name__)

# Cost constants — adjust per your model pricing
COST_PER_1K_INPUT  = 0.003   # $3 / 1M input tokens
COST_PER_1K_OUTPUT = 0.015   # $15 / 1M output tokens

MODEL_NAME_MAPPING = {
  "Claude Sonnet 4.5": "claude-sonnet-4-20250514",
  "Claude Opus 4.6": "claude-opus-4-6",
}

# 1. Initialize FastAPI
app = FastAPI(
    title="Survey GPT Analytics API",
    description="Text-to-SQL AI Backend for UI Generation",
    version="1.0.0"
)

# 2. Configure CORS (CRITICAL FOR FRONTEND)
# This allows your local React app (e.g., localhost:3000) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://inview.in",
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Create the API Endpoint
@app.post("/api/v1/analyze")
async def analyze_query(
    request: QueryRequest,
    current_user: dict = Depends(get_current_user)   # <-- auth wired in
):
    logger.info(f"Received query: {request.query}")
    logger.info(f"Received model: {request.model}")

    start_time = time.time()
    user_id = current_user["id"]

    initial_state = {
        "messages": [HumanMessage(content=request.query)], 
        "model_name": MODEL_NAME_MAPPING[request.model],
        "is_ap_domain": False,
        "is_simple_query": False,
        "entities": {},
        "sql_analytics_plan": [],
        "proactive_insights": [],
        "input_tokens": 0,  
        "output_tokens": 0  
    }

    async def event_generator():
        status = "success"
        error_msg = None
        input_token = 0
        output_token = 0
        final_payload = []

        # --- THE SCHEMA ENFORCER HELPER ---
        def create_payload(event_type: str, event_status: str, msg: str = None, data=None):
            """Ensures every yielded event has the exact same structure."""
            return json.dumps({
                "type": event_type,
                "status": event_status,
                "message": msg,
                "data": data,
                "metadata": {
                    "input_tokens": input_token,
                    "output_tokens": output_token,
                    "total_tokens": input_token + output_token
                }
            })

        try:
            logger.info("--- Survey GPT Stream Initialized ---")

            async for step in langgraph_app.astream(initial_state, stream_mode="updates"):
                for node_name, node_state in step.items():
                    # Update tokens dynamically
                    input_token += node_state.get("input_tokens", 0)
                    output_token += node_state.get("output_tokens", 0)

                    # --- YIELD PROGRESS WITH UNIFIED SCHEMA ---
                    if node_name == "combined_analyzer":
                        is_query = node_state.get("is_ap_domain", True)
                        if not is_query:
                            yield f"data: {create_payload('progress', 'processing', 'Out of domain query detected...')}\n\n"
                            final_payload = [{
                                "title": "Invalid Query - Out of Domain",
                                "insight_narrative": "I can only answer questions about AP election data.",
                                "output_format": "insight_only",
                                "chart_type": None,
                                "chart_config": {"x_axis_key": None, "y_axis_keys": None, "pie_label_keys": None},
                                "raw_data": []
                            }]
                        else:
                            yield f"data: {create_payload('progress', 'processing', 'Analyzing Query...')}\n\n"

                    elif node_name in ["sql_agent", "fast_sql_agent"]:
                        yield f"data: {create_payload('progress', 'processing', 'Fetching relevant data...')}\n\n"
                    
                    elif node_name == "db_executor":
                        yield f"data: {create_payload('progress', 'processing', 'Building insights...')}\n\n"
                    
                    elif node_name == "proactive_analyst":
                        yield f"data: {create_payload('progress', 'processing', 'Response Generated...')}\n\n"
                        final_payload = node_state.get("proactive_insights", [])

            # --- YIELD COMPLETION WITH UNIFIED SCHEMA ---
            yield f"data: {create_payload('complete', 'success', msg='Workflow finished.', data=final_payload)}\n\n"

        except asyncio.CancelledError:
            logger.info("Client disconnected: User clicked Stop.")
            status = "cancelled"
            error_msg = "User aborted the request."
            # We don't yield an error back because the frontend is already disconnected!
            raise
        except Exception as e:
            status = "error"
            error_msg = str(e)
            logger.error(f"Error processing query: {error_msg}", exc_info=True)
            # --- YIELD ERROR WITH UNIFIED SCHEMA ---
            yield f"data: {create_payload('error', 'error', msg=f'Internal Server Error: {error_msg}')}\n\n"

        finally:
            # Billing and Logging execution
            execution_time_ms = round((time.time() - start_time) * 1000)
            estimated_cost_usd = round((input_token / 1000 * COST_PER_1K_INPUT) + (output_token / 1000 * COST_PER_1K_OUTPUT), 8)

            try:
                log_request(
                    user_id=user_id, question=request.query, execution_time_ms=execution_time_ms,
                    tokens_input=input_token, tokens_output=output_token, estimated_cost_usd=estimated_cost_usd,
                    status=status, error_message=error_msg
                )
            except Exception as log_err:
                logger.error(f"Failed to log request to DB: {log_err}")

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# Health Check
@app.get("/health")
def health_check():
    return {"status": "healthy", "engine": "Survey GPT Core"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8001)))