
from langgraph.graph import StateGraph, START, END

from graph.state import FinanceState
from agents.whatif_simulator import whatif_simulator_agent


def build_simulation_graph():

    workflow = StateGraph(FinanceState)

    workflow.add_node(
        "whatif_simulator",
        whatif_simulator_agent
    )

    workflow.add_edge(
        START,
        "whatif_simulator"
    )

    workflow.add_edge(
        "whatif_simulator",
        END
    )

    return workflow.compile()


simulation_graph = build_simulation_graph()
