from collections import defaultdict
from statistics import median


def analyzer_agent(state):

    transactions = state["categorized_transactions"]

    income = 0
    expenses = 0

    category_spending = defaultdict(float)
    expense_values = []

    for transaction in transactions:

        amount = float(transaction["amount"])
        category = transaction["category"]

        if amount > 0:
            income += amount

        elif amount < 0:

            expense = abs(amount)

            expenses += expense

            category_spending[category] += expense

            expense_values.append(expense)

    savings = income - expenses

    savings_rate = (
        (savings / income) * 100
        if income > 0 else 0
    )

    highest_category = (
        max(category_spending, key=category_spending.get)
        if category_spending else None
    )

    average_expense = (
        sum(expense_values) / len(expense_values)
        if expense_values else 0
    )

    unusual_expenses = []

    if expense_values:

        expense_median = median(expense_values)

        for transaction in transactions:

            amount = abs(float(transaction["amount"]))

            if (
                float(transaction["amount"]) < 0
                and amount > expense_median * 2
            ):
                unusual_expenses.append(transaction)

    analysis = {

        "total_income": round(income, 2),

        "total_expenses": round(expenses, 2),

        "savings": round(savings, 2),

        "savings_rate": round(savings_rate, 2),

        "category_spending": dict(category_spending),

        "highest_spending_category": highest_category,

        "average_expense": round(average_expense, 2),

        "unusual_expenses": unusual_expenses
    }

    return {
        "analysis": analysis
    }
