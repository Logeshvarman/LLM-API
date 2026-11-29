def whatif_simulator_agent(state):

    forecast = state["forecast"]

    purchase_amount = float(state["purchase_amount"])
    starting_balance = float(state["starting_balance"])

    purchase_month = int(state.get("purchase_month", 1))

    purchase_description = state.get(
        "purchase_description", "Planned purchase"
    )

    if purchase_amount <= 0:
        raise ValueError("Purchase amount must be positive")

    if starting_balance < 0:
        raise ValueError("Starting balance cannot be negative")

    if not 1 <= purchase_month <= 12:
        raise ValueError("Purchase month must be between 1 and 12")

    monthly_income = float(
        forecast["predicted_monthly_income"]
    )

    monthly_expenses = float(
        forecast["predicted_monthly_expenses"]
    )

    monthly_savings = float(
        forecast["predicted_monthly_savings"]
    )

    if monthly_income < 0 or monthly_expenses < 0:
        raise ValueError("Invalid forecast values")

    # Validate forecast consistency
    calculated_savings = monthly_income - monthly_expenses

    if abs(calculated_savings - monthly_savings) > 0.02:
        raise ValueError(
            "Forecast mismatch: income minus expenses "
            "does not equal predicted monthly savings"
        )

    baseline_balance = starting_balance
    simulated_balance = starting_balance

    lowest_simulated_balance = starting_balance

    timeline = []

    for month in range(1, 13):

        # Baseline monthly cash flow
        baseline_balance += monthly_savings

        # Apply purchase at the beginning of selected month
        additional_expense = 0

        if month == purchase_month:

            additional_expense = purchase_amount

            simulated_balance -= purchase_amount

        balance_after_purchase = simulated_balance

        lowest_simulated_balance = min(
            lowest_simulated_balance,
            balance_after_purchase
        )

        # Apply normal monthly cash flow
        simulated_balance += monthly_savings

        lowest_simulated_balance = min(
            lowest_simulated_balance,
            simulated_balance
        )

        timeline.append({

            "month": month,

            "baseline_balance": round(
                baseline_balance, 2
            ),

            "balance_after_purchase": round(
                balance_after_purchase, 2
            ),

            "simulated_balance": round(
                simulated_balance, 2
            ),

            "additional_expense": additional_expense,

            "difference": round(
                baseline_balance - simulated_balance, 2
            )
        })

    # Use one month of expenses as the reserve threshold
    minimum_reserve = monthly_expenses

    if lowest_simulated_balance < 0:
        affordability = "Not Affordable"

    elif lowest_simulated_balance < minimum_reserve:
        affordability = "Tight Budget"

    else:
        affordability = "Affordable"

    return {

        "simulation": {

            "purchase_description": purchase_description,

            "purchase_amount": purchase_amount,

            "purchase_month": purchase_month,

            "affordability": affordability,

            "baseline_final_balance": round(
                baseline_balance, 2
            ),

            "simulated_final_balance": round(
                simulated_balance, 2
            ),

            "lowest_simulated_balance": round(
                lowest_simulated_balance, 2
            ),

            "minimum_reserve": round(
                minimum_reserve, 2
            ),

            "financial_impact": round(
                baseline_balance - simulated_balance, 2
            ),

            "timeline": timeline
        }
    }
