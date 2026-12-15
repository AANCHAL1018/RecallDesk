
import os
import json
import httpx2

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

MEKO_API_KEY = os.getenv("MEKO_API_KEY")
MEKO_MCP_URL = os.getenv("MEKO_MCP_URL")
DATAPACK_ID = os.getenv("MEKO_DATAPACK_ID")
CONVERSATION_ID = os.getenv("MEKO_CONVERSATION_ID")
AGENT_ID = os.getenv("MEKO_AGENT_ID", "recalldesk")


async def call_meko(tool_name, arguments):

    if not MEKO_API_KEY:
        raise ValueError("MEKO_API_KEY missing from .env")

    headers = {
        "Authorization": f"Bearer {MEKO_API_KEY}",
        "User-Agent": "meko-mcp-installer/1.0"
    }

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=httpx2.Timeout(30, read=300)
    ) as http_client:

        async with streamable_http_client(
            MEKO_MCP_URL,
            http_client=http_client
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                if result.is_error:
                    raise RuntimeError(
                        f"Meko tool failed: {result.content}"
                    )

                for item in result.content:
                    if hasattr(item, "text"):
                        try:
                            return json.loads(item.text)
                        except json.JSONDecodeError:
                            return item.text

                return None


async def save_memory(solution):

    return await call_meko(
        "memory_add",
        {
            "text": solution,
            "conversation_id": CONVERSATION_ID,
            "agent_id": AGENT_ID,
            "datapack_id": DATAPACK_ID
        }
    )


async def search_memory(query, limit=5):

    return await call_meko(
        "context_search",
        {
            "query": query,
            "conversation_id": CONVERSATION_ID,
            "agent_id": AGENT_ID,
            "datapack_id": DATAPACK_ID,
            "force_source": "memory",
            "limit": limit
        }
    )
