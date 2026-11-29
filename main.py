import csv
import io
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


from graph.simulation_graph import simulation_graph
from graph.workflow import finance_graph


app = FastAPI()


class FinanceRequest(BaseModel):

    transactions: List[Dict[str, Any]]

    starting_balance: Optional[float] = None


@app.post("/finance/analyze")
async def analyze_finances(request: FinanceRequest):

    try:

        # Inject IDs so the categorizer can match LLM output back
        transactions = [
            {**t, "id": i + 1}
            for i, t in enumerate(request.transactions)
        ]

        result = await finance_graph.ainvoke({

            "transactions": transactions,

            "starting_balance": request.starting_balance

        })

        return result["final_report"]

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


class SimulationRequest(BaseModel):

    purchase_description: str

    purchase_amount: float = Field(gt=0)

    purchase_month: int = Field(default=1, ge=1, le=12)

    current_balance: float = Field(ge=0)

    forecast: Dict[str, Any]


@app.post("/finance/simulate")
async def simulate_finances(request: SimulationRequest):

    try:

        result = await simulation_graph.ainvoke({

            "forecast": request.forecast,

            "starting_balance": request.current_balance,

            "purchase_amount": request.purchase_amount,

            "purchase_description": request.purchase_description,

            "purchase_month": request.purchase_month

        })

        return result["simulation"]

    except (ValueError, KeyError, TypeError) as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Financial simulation failed"
        )


@app.post("/finance/upload-csv")
async def upload_csv(
    file: UploadFile = File(...),
    starting_balance: Optional[float] = Form(default=None),
):

    try:

        raw_bytes = await file.read()
        text = raw_bytes.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))

        transactions = []
        for idx, row in enumerate(reader, start=1):
            tx_date = (row.get("date") or row.get("tx_date") or "").strip()
            merchant = (row.get("merchant") or "").strip()
            amount_str = (row.get("amount") or "").strip()
            if not (tx_date and merchant and amount_str):
                continue

            transactions.append({
                "id": idx,
                "date": tx_date,
                "merchant": merchant,
                "description": (row.get("description") or "").strip(),
                "amount": float(amount_str),
            })

        if not transactions:
            raise HTTPException(
                status_code=400,
                detail="No valid transactions found in CSV"
            )

        result = await finance_graph.ainvoke({
            "transactions": transactions,
            "starting_balance": starting_balance,
        })

        return {
            "imported_count": len(transactions),
            **result["final_report"],
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
