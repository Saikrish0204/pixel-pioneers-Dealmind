"""
DEALMIND V2-V6 API
FastAPI backend for customer memory, deal intelligence, meetings,
business insights and dashboard analytics.

Uses the existing main.py helpers and existing SQLite database.
"""

import os
import sqlite3
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import main

app = FastAPI(
    title="DEALMIND API",
    description="AI-powered Deal Intelligence and Customer Memory Platform",
    version="6.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://saikrish0204.github.io",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

_groq_client = None
_hindsight_client = None


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def db_connection():
    conn = sqlite3.connect(main.DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    main.initialize_database()

    conn = db_connection()
    cursor = conn.cursor()

    customer_columns = {
        row["name"] for row in cursor.execute(
            "PRAGMA table_info(customers)"
        ).fetchall()
    }

    if "email" not in customer_columns:
        cursor.execute("ALTER TABLE customers ADD COLUMN email TEXT DEFAULT ''")

    if "notes" not in customer_columns:
        cursor.execute("ALTER TABLE customers ADD COLUMN notes TEXT DEFAULT ''")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            message TEXT,
            created_at TEXT,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        )
    """)

    conn.commit()
    conn.close()


initialize_database()


# --------------------------------------------------
# AI CLIENTS
# --------------------------------------------------

def get_groq():
    global _groq_client

    api_key = os.getenv("GROQ_API_KEY") or main.GROQ_API_KEY
    if not api_key:
