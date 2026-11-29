import os

from pydantic import BaseModel, Field
from typing import List

from langchain_openrouter import ChatOpenRouter


llm = ChatOpenRouter(
    model=os.getenv(
        "OPENROUTER_MODEL",
        "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
    ),
    temperature=0
)


class TransactionCategory(BaseModel):
    transaction_id: str
    category: str
    transaction_type: str = Field(
        description="income or expense"
    )


class CategoryBatch(BaseModel):
    categories: List[TransactionCategory]


categorizer_model = llm.with_structured_output(
    CategoryBatch
)


def categorizer_agent(state):

    transactions = state["transactions"]

    prompt = f"""
    You are a financial transaction categorization agent.

    Categorize each transaction into one of these categories:

    Income
    Housing
    Food
    Transportation
    Shopping
    Healthcare
    Utilities
    Subscription
    Entertainment
    Education
    Investment
    Transfer
    Other

    Rules:
    1. Positive amounts generally represent income.
    2. Negative amounts generally represent expenses.
    3. Use transaction descriptions and merchant names.
    4. Do not change transaction IDs or amounts.
    5. Return one category for every transaction.

    Transactions:
    {transactions}
    """

    result = categorizer_model.invoke(prompt)

    categorized = []

    for transaction in transactions:

        match = next(
            (
                item for item in result.categories
                if item.transaction_id == str(
                    transaction["id"]
                )
            ),
            None
        )

        categorized.append({
            **transaction,
            "category": match.category if match else "Other",
            "transaction_type": (
                match.transaction_type if match
                else ("income" if float(transaction.get("amount", 0)) > 0 else "expense")
            )
        })

    return {
        "categorized_transactions": categorized
    }
