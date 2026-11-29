import os

from pydantic import BaseModel, Field
from typing import List

from langchain_openrouter import ChatOpenRouter


llm = ChatOpenRouter(
    model=os.getenv(
        "OPENROUTER_MODEL",
        "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
    ),
    temperature=0.2
)


class FinancialAdvice(BaseModel):

    recommendations: List[str] = Field(
        description="Actionable financial recommendations"
    )

    financial_summary: str

    risk_level: str = Field(
        description="Low, Medium, or High"
    )


advisor_model = llm.with_structured_output(
    FinancialAdvice
)


def advisor_agent(state):

    analysis = state["analysis"]

    forecast = state["forecast"]

    prompt = f"""
    You are a personal financial advisor AI.

    Analyze the following financial information.

    FINANCIAL ANALYSIS:
    {analysis}

    FINANCIAL FORECAST:
    {forecast}

    Your responsibilities:

    1. Identify financial weaknesses.
    2. Identify opportunities to save money.
    3. Explain future financial risks.
    4. Provide 3 practical recommendations.
    5. Never invent financial data.
    6. Clearly distinguish estimates from actual results.
    7. Do not recommend risky investments.
    8. Do not claim to know future expenses with certainty.

    Return a structured financial report.
    """

    result = advisor_model.invoke(prompt)

    final_report = {

        "financial_summary": result.financial_summary,

        "risk_level": result.risk_level,

        "recommendations": result.recommendations,

        "analysis": analysis,

        "forecast": forecast
    }

    return {
        "recommendations": result.recommendations,
        "final_report": final_report
    }
