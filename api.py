from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import main
import sqlite3

app = FastAPI(
    title="DEALMIND API",
    description="AI-Powered Deal Intelligence Platform",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://saikrish0204.github.io"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
main.initialize_database()


class CustomerInput(BaseModel):
    customer_id: str
    name: str
    company: Optional[str] = ""
    budget: Optional[float] = 0


@app.get("/")
def home():
    return {
        "project": "DEALMIND",
        "version": "2.0",
        "message": "DEALMIND API is running"
    }


@app.get("/health")
def health():
    return {"status": "online"}


@app.get("/api/status")
def status():
    return {
        "backend": "connected",
        "database": "initialized",
        "groq": "configured" if main.GROQ_API_KEY else "missing",
        "hindsight": "configured" if main.HINDSIGHT_API_KEY else "missing"
    }


@app.get("/api/customers")
def get_customers():
    customers = main.get_customers()

    return [
        {
            "customer_id": c[0],
            "name": c[1],
            "company": c[2],
            "budget": c[3]
        }
        for c in customers
    ]


@app.post("/api/customers")
def add_customer(customer: CustomerInput):
    try:
        if not customer.customer_id.strip() or not customer.name.strip():
            raise HTTPException(
                status_code=400,
                detail="Customer ID and name are required"
            )

        main.add_customer(
            customer.customer_id,
            customer.name,
            customer.company,
            customer.budget
        )

        saved = main.get_customer(customer.customer_id)

        if not saved:
            raise HTTPException(
                status_code=409,
                detail="Customer ID already exists"
            )

        return {
            "success": True,
            "message": "Customer added successfully"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
