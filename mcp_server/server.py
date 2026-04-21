import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from .tools import get_ap_election_schema, execute_read_only_sql, fetch_demographic_cube

app = Server("survey-gpt-mcp")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_ap_election_schema",
            description="Returns a hardcoded string of the DDL for our allowed semantic views.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="execute_single_sql",
            description="Executes a SINGLE SQL query and returns the results.Completely isolated from LangGraph state or Pydantic models.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_live_table_context",
            description="Returns a hardcoded string of the Latest Snapshot of Database Tables.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="execute_read_only_sql",
            description="Fetches a connection from the pool, verifies SELECT, and returns rows as a list of dictionaries.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Read-only SQL SELECT query to execute"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="fetch_demographic_cube",
            description="Executes a predefined parameterized PostgreSQL GROUP BY CUBE query for age, caste, and gender.",
            inputSchema={
                "type": "object",
                "properties": {
                    "region": {
                        "type": "string",
                        "description": "The specific region to query"
                    }
                },
                "required": ["region"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    try:
        if name == "get_ap_election_schema":
            result = get_ap_election_schema()
            return [TextContent(type="text", text=str(result))]
        
        elif name == "execute_read_only_sql":
            query = arguments.get("query")
            if not query:
                return [TextContent(type="text", text="Error: query argument is required")]
            result = execute_read_only_sql(query)
            if isinstance(result, str):
                return [TextContent(type="text", text=result)]
            return [TextContent(type="text", text=json.dumps(result, default=str))]
        
        elif name == "fetch_demographic_cube":
            region = arguments.get("region")
            if not region:
                return [TextContent(type="text", text="Error: region argument is required")]
            result = fetch_demographic_cube(region)
            if isinstance(result, str):
                return [TextContent(type="text", text=result)]
            return [TextContent(type="text", text=json.dumps(result, default=str))]
            
        else:
            return [TextContent(type="text", text=f"Error: Tool {name} not found.")]
    except Exception as e:
        return [TextContent(type="text", text=f"Tool Execution Error: {str(e)}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
