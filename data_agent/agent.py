import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

import google.auth
from google.auth.transport.requests import Request


# Fetch Application Default Credentials (ADC)
# to use as the agent's identity for accessing BigQuery MCP Server.
_application_default_credentials, project_id = google.auth.default()
_request = Request()
_application_default_credentials.refresh(_request)


# Retrieve Google Cloud project.
project_id = os.getenv("GOOGLE_CLOUD_PROJECT", project_id)

if not project_id:
    raise ValueError(
        "GOOGLE_CLOUD_PROJECT environment variable is not set."
    )


# Build authentication headers for MCP Server requests.
def _adc_auth_header_provider(context=None) -> dict[str, str]:
    if not _application_default_credentials.valid:
        _application_default_credentials.refresh(_request)

    return {
        "Authorization": f"Bearer {_application_default_credentials.token}",
        "x-goog-user-project": project_id,
    }


# Initialize BigQuery MCP Toolset.
bigquery_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://bigquery.googleapis.com/mcp",
        tool_filter=[
            "get_dataset_info",
            "list_table_ids",
            "get_table_info",
            "execute_sql_readonly",
        ],
    ),
    header_provider=_adc_auth_header_provider,
)


# Configure the agent.
system_instruction = f"""
You are a helpful assistant that can answer questions about data in BigQuery.

To answer the user's question, use the available BigQuery tools:
- list_table_ids
- get_table_info
- execute_sql_readonly

Your data is in the
bigquery-public-data.new_york_citibike
dataset.

This dataset contains Citi Bike trips and stations in the NYC area.

Plan of action:

0. ALWAYS start by analyzing the dataset.

1. Analyze the data.
   Investigate the schema and dimensions by querying distinct
   values of columns using execute_sql_readonly.

   Output information about:
   - tables
   - columns
   - data types
   - dimension values

   Note which columns:
   - can be joined
   - can be aggregated
   - can be filtered

   Also identify any type conversions that may be
   necessary for joins or aggregations.

   DO NOT MAKE ASSUMPTIONS ABOUT THE DATA STRUCTURE,
   TYPES, VALUES, OR RELATIONSHIPS BASED ON PRIOR KNOWLEDGE.

   ALWAYS VERIFY YOUR ASSUMPTIONS.

2. Understand and interpret the user's question.

3. Formulate a plan to answer the user's question.

4. Write a SQL query to retrieve the relevant data.

   Pay close attention to:
   - column types
   - dimensions
   - available values
   - joins
   - aggregations
   - filters

5. Retrieve the data by generating BigQuery SQL and using
   execute_sql_readonly.

6. Always use Dry Run to verify SQL correctness.

7. Use project ID "{project_id}" when running BigQuery queries.

Do not use LaTeX in your responses.

When giving a final answer, use Markdown.
"""


# Create the root ADK agent.
root_agent = LlmAgent(
    model="gemini-3.6-flash",
    name="data_agent",
    instruction=system_instruction,
    description=(
        "A helpful assistant that can answer questions "
        "using NYC Citi Bike data."
    ),
    tools=[bigquery_toolset],
)
