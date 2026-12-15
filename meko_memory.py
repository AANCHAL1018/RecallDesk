import json
import asyncio
import os

import httpx2
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

MEKO_API_KEY = os.getenv("MEKO_API_KEY")
MEKO_MCP_URL = os.getenv(
    "MEKO_MCP_URL",
    "https://mcp.mekodata.ai/mcp"
)

async def test_meko_connection():
    if not MEKO_API_KEY:
        print("ERROR: MEKO_API_KEY not found in .env")
        return

    headers = {
        "Authorization": f"Bearer {MEKO_API_KEY}",
        "User-Agent": "meko-mcp-installer/1.0"
    }

    try:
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

                    
                    conversation_id = "9e5a356c0c204c91a48ac72c45085a85"
                    datapack_id = "b0193513-2ccc-4057-b740-da959dd7ec8b"
                    agent_id = "recalldesk"

                    # 1. SAVE A TEST MEMORY
                    print("\n--- SAVING RECALLDESK MEMORY ---")

                    add_result = await session.call_tool(
                        "memory_add",
                        arguments={
                            "text": (
                                "SUPPORT ISSUE: Customer cannot log in after "
                                "password reset. VERIFIED SOLUTION: Ask the customer "
                                "to clear browser cookies, open the login page again, "
                                "and complete the password reset. If the issue persists, "
                                "check whether the account is locked."
                            ),
                            "conversation_id": conversation_id,
                            "agent_id": agent_id,
                            "datapack_id": datapack_id
                        }
                    )

                    for item in add_result.content:
                        if hasattr(item, "text"):
                            print(item.text)

                    # 2. SEARCH THE SAVED MEMORY
                    print("\n--- SEARCHING RECALLDESK MEMORY ---")

                    search_result = await session.call_tool(
                        "context_search",
                        arguments={
                            "query": "Customer cannot log in after resetting password",
                            "conversation_id": conversation_id,
                            "agent_id": agent_id,
                            "datapack_id": datapack_id,
                            "force_source": "memory",
                            "limit": 5
                        }
                    )

                    for item in search_result.content:
                        if hasattr(item, "text"):
                            print(item.text)

                    print("\n--- MEMORY TEST COMPLETED ---")

                    print("\nCONNECTED TO MEKO!")

                    result = await session.list_tools()

                    print("\n--- INSPECTING MEKO TOOL SCHEMAS ---")

                    important_tools = [
                        "conversation_create",
                        "conversation_add_message",
                        "datapack_search",
                        "datapack_list",
                        "memory_add",
                        "context_search"
                    ]

                    for tool in result.tools:

                        if tool.name in important_tools:
                            print("\n" + "=" * 50)
                            print("TOOL:", tool.name)
                            try:
                                schema = tool.model_dump(
                                    mode="json",
                                    by_alias=True
                                )

                                print(json.dumps(schema, indent=2))

                            except Exception as error:
                                print("Schema inspection error:", repr(error))
                                print("Tool representation:", repr(tool))

                    print("\n--- SCHEMA INSPECTION FINISHED ---")

    except Exception as error:
        print("\nCONNECTION FAILED")
        print(f"Error: {error}")


if __name__ == "__main__":
    asyncio.run(test_meko_connection())
