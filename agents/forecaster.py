from collections import defaultdict
from datetime import datetime


def forecaster_agent(state):

    transactions = state["categorized_transactions"]

    monthly_income = defaultdict(float)
    monthly_expenses = defaultdict(float)

    for transaction in transactions:

        raw_date = (
            transaction.get("date")
            or transaction.get("tx_date")
            or ""
        )

        if not raw_date:
            continue

        date = datetime.strptime(
            raw_date[:10],
            "%Y-%m-%d"
        )

        month = date.strftime("%Y-%m")

        amount = float(transaction["amount"])

        if amount > 0:
            monthly_income[month] += amount

        elif amount < 0:
            monthly_expenses[month] += abs(amount)

    months = sorted(
        set(monthly_income) | set(monthly_expenses)
    )

    # Use the latest three observed months
    recent_months = months[-3:]

    if not recent_months:
        raise ValueError("No valid transaction history")

    avg_income = sum(
        monthly_income[m] for m in recent_months
    ) / len(recent_months)

    avg_expenses = sum(
        monthly_expenses[m] for m in recent_months
    ) / len(recent_months)

    predicted_savings = avg_income - avg_expenses

    forecast = {

        "based_on_months": recent_months,

        "predicted_monthly_income": round(avg_income, 2),

        "predicted_monthly_expenses": round(avg_expenses, 2),

        "predicted_monthly_savings": round(
            predicted_savings, 2
        ),

        "expense_trend": (
            "Increasing"
            if len(recent_months) >= 2
            and monthly_expenses[recent_months[-1]]
                > monthly_expenses[recent_months[-2]]
            else "Stable or decreasing"
        )
    }

    starting_balance = state.get("starting_balance")

    if starting_balance is not None:

        forecast["projected_balance_next_month"] = round(
            starting_balance + predicted_savings,
            2
        )

    return {
        "forecast": forecast
    }
