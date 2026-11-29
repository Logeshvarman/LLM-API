from langgraph.graph import StateGraph, START, END

from graph.state import FinanceState

from agents.categorizer import categorizer_agent
from agents.analyzer import analyzer_agent
from agents.forecaster import forecaster_agent
from agents.advisor import advisor_agent


def build_finance_graph():

    workflow = StateGraph(FinanceState)

    # Register agents
    workflow.add_node(
        "categorizer",
        categorizer_agent
    )

    workflow.add_node(
        "analyzer",
        analyzer_agent
    )

    workflow.add_node(
        "forecaster",
        forecaster_agent
    )

    workflow.add_node(
        "advisor",
        advisor_agent
    )

    # Connect agents
    workflow.add_edge(
        START,
        "categorizer"
    )

    workflow.add_edge(
        "categorizer",
        "analyzer"
    )

    workflow.add_edge(
        "analyzer",
        "forecaster"
    )

    workflow.add_edge(
        "forecaster",
        "advisor"
    )

    workflow.add_edge(
        "advisor",
        END
    )

    return workflow.compile()


finance_graph = build_finance_graph()
