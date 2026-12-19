
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

app = FastAPI(
    title="DEALMIND API",
    description="AI Deal Intelligence Platform",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://saikrish0204.github.io"],
    allow_methods=["*"],
    allow_headers=["*"]
)

DB_NAME = "dealmind.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                company TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS deals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                title TEXT,
                value INTEGER,
                status TEXT,
                objection TEXT,
                strategy TEXT
            )
        """)


initialize_database()


class CustomerInput(BaseModel):
    name: str
    company: Optional[str] = ""


@app.get("/")
def home():
    return {
        "project": "DEALMIND",
        "version": "2.0",
        "message": "API is running"
    }


@app.get("/health")
def health():
    return {"status": "online"}


@app.get("/api/status")
def status():
    return {
        "backend": "connected",
        "database": "initialized",
        "groq": "configured" if os.getenv("GROQ_API_KEY") else "missing",
        "hindsight": "configured" if os.getenv("HINDSIGHT_API_KEY") else "missing"
    }


@app.get("/api/customers")
def get_customers():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, name, company FROM customers ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]


@app.post("/api/customers")
def add_customer(customer: CustomerInput):
    if not customer.name.strip():
        raise HTTPException(400, "Customer name is required")

    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO customers (name, company) VALUES (?, ?)",
            (customer.name.strip(), customer.company or "")
        )
        customer_id = cursor.lastrowid

    return {
        "success": True,
        "customer_id": customer_id,
        "message": "Customer added successfully"
    }
