from typing import TypedDict, List, Dict, Any, Optional

class FinanceState(TypedDict, total=False):

    # Input
    transactions: List[Dict[str, Any]]
    starting_balance: Optional[float]

    # Categorizer output
    categorized_transactions: List[Dict[str, Any]]

    # Analyzer output
    analysis: Dict[str, Any]

    # Forecaster output
    forecast: Dict[str, Any]

    # What-if simulation input
    purchase_amount: float
    purchase_description: str
    purchase_month: int

    # What-if simulation output
    simulation: Dict[str, Any]

    # Advisor output
    recommendations: List[str]
    final_report: Dict[str, Any]