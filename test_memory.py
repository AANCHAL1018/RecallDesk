
import asyncio

from meko_client import save_memory, search_memory


async def main():

    print("\n--- SAVING MEMORY ---")

    saved = await save_memory(
        "VERIFIED SOLUTION: For a customer unable to log in "
        "after password reset, clear browser cookies and retry. "
        "If unsuccessful, check whether the account is locked."
    )

    print(saved)

    print("\n--- SEARCHING MEMORY ---")

    found = await search_memory(
        "Customer cannot log in after password reset"
    )

    print(found)


if __name__ == "__main__":
    asyncio.run(main())
