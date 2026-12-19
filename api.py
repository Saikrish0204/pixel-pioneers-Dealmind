"""
DEALMIND V2-V6 API
FastAPI backend for customer memory, deal intelligence, meetings,
business insights and dashboard analytics.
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


# DATABASE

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
        cursor.execute(
            "ALTER TABLE customers ADD COLUMN email TEXT DEFAULT ''"
        )

    if "notes" not in customer_columns:
        cursor.execute(
            "ALTER TABLE customers ADD COLUMN notes TEXT DEFAULT ''"
        )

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


# AI CLIENTS

def get_groq():
    global _groq_client

    api_key = os.getenv("GROQ_API_KEY") or main.GROQ_API_KEY

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Groq is not configured. Add GROQ_API_KEY in Render."
        )

    if _groq_client is None:
        _groq_client = main.Groq(api_key=api_key)

    return _groq_client


def get_hindsight():
    global _hindsight_client

    api_key = os.getenv("HINDSIGHT_API_KEY") or main.HINDSIGHT_API_KEY

    if not api_key:
        return None

    if _hindsight_client is None:
        _hindsight_client = main.Hindsight(
            base_url=os.getenv(
                "HINDSIGHT_BASE_URL",
                main.HINDSIGHT_BASE_URL
            ),
            api_key=api_key
        )

    return _hindsight_client


def ask_ai(prompt, memory=""):
    client = get_groq()
    return main.generate_ai_response(
        client,
        prompt,
        memory or ""
    )


# REQUEST MODELS

class CustomerInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: Optional[str] = ""
    company: Optional[str] = ""
    notes: Optional[str] = ""
    budget: Optional[float] = 0


class DealInput(BaseModel):
    customer_name: str = Field(min_length=1)
    title: str = Field(min_length=1, max_length=180)
    budget: float = 0
    quoted_price: float = Field(ge=0)
    requirements: Optional[str] = ""


class MemorySearchInput(BaseModel):
    query: str = Field(min_length=1)
    customer_name: Optional[str] = None


class MeetingInput(BaseModel):
    customer_name: str = Field(min_length=1)
    purpose: str = Field(min_length=1)


class InteractionInput(BaseModel):
    customer_name: str = Field(min_length=1)
    message: str = Field(min_length=1)


# SHARED HELPERS

def find_customer_by_name(name):
    conn = db_connection()

    row = conn.execute(
        """
        SELECT customer_id, name, company, budget, email, notes
        FROM customers
        WHERE LOWER(name) = LOWER(?)
        LIMIT 1
        """,
        (name.strip(),)
    ).fetchone()

    conn.close()

    return dict(row) if row else None


def customer_memory(hindsight, customer_id, query):
    if hindsight is None:
        return []

    try:
        return main.recall_memory(
            hindsight,
            customer_id,
            query
        )
    except Exception:
        return []


def save_memory(hindsight, customer_id, content, context):
    if hindsight is None:
        return False

    try:
        main.store_memory(
            hindsight,
            customer_id,
            content,
            context=context
        )
        return True
    except Exception:
        return False


def log_interaction(customer_id, message):
    conn = db_connection()

    conn.execute(
        """
        INSERT INTO interactions
        (customer_id, message, created_at)
        VALUES (?, ?, ?)
        """,
        (
            customer_id,
            message,
            datetime.now().isoformat()
        )
    )

    conn.commit()
    conn.close()


# GENERAL STATUS

@app.get("/")
def home():
    return {
        "project": "DEALMIND",
        "version": "6.0",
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
        "groq_configured": bool(
            os.getenv("GROQ_API_KEY") or main.GROQ_API_KEY
        ),
        "hindsight_configured": bool(
            os.getenv("HINDSIGHT_API_KEY") or main.HINDSIGHT_API_KEY
        )
    }


# CUSTOMER DIRECTORY

@app.get("/api/customers")
def get_customers():
    conn = db_connection()

    rows = conn.execute("""
        SELECT customer_id, name, company, budget,
               email, notes, created_at
        FROM customers
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    return [
        {
            "customer_id": row["customer_id"],
            "name": row["name"],
            "company": row["company"] or "",
            "budget": row["budget"] or 0,
            "email": row["email"] or "",
            "notes": row["notes"] or "",
            "created_at": row["created_at"] or ""
        }
        for row in rows
    ]


@app.post("/api/customers")
def add_customer(customer: CustomerInput):

    name = customer.name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Customer name is required."
        )

    customer_id = "CUST-" + uuid.uuid4().hex[:10].upper()

    conn = db_connection()

    try:
        conn.execute("""
            INSERT INTO customers
            (customer_id, name, company, budget,
             created_at, email, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            customer_id,
            name,
            customer.company or "",
            customer.budget or 0,
            datetime.now().isoformat(),
            customer.email or "",
            customer.notes or ""
        ))

        conn.commit()

    except sqlite3.Error as error:
        conn.close()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    conn.close()

    hindsight = get_hindsight()

    if hindsight:
        try:
            main.initialize_customer_memory(
                hindsight,
                customer_id
            )
        except Exception:
            pass

    if customer.notes:
        log_interaction(
            customer_id,
            customer.notes
        )

        save_memory(
            hindsight,
            customer_id,
            f"Customer profile notes: {customer.notes}",
            "Customer profile"
        )

    return {
        "success": True,
        "customer_id": customer_id,
        "message": "Customer saved successfully."
    }


# DEAL INTELLIGENCE

@app.get("/api/deals")
def get_deals():

    conn = db_connection()

    rows = conn.execute("""
        SELECT d.deal_id,
               d.customer_id,
               c.name AS customer_name,
               d.product,
               d.quoted_price,
               d.status,
               d.created_at
        FROM deals d
        LEFT JOIN customers c
        ON c.customer_id = d.customer_id
        ORDER BY d.deal_id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


@app.post("/api/deals/analyze")
def analyze_deal(deal: DealInput):

    customer = find_customer_by_name(
        deal.customer_name
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found. Add the customer first."
        )

    hindsight = get_hindsight()

    memories = customer_memory(
        hindsight,
        customer["customer_id"],
        "Previous discussions, preferences, objections, promises and requirements"
    )

    memory_text = "\n".join(memories)

    prompt = f"""
You are DEALMIND, a professional sales deal intelligence assistant.

Analyse the following deal using only the facts supplied.
Clearly separate known facts from assumptions.

CUSTOMER

Name: {customer['name']}
Company: {customer['company']}
Recorded budget: {customer['budget']}
Email: {customer['email']}

DEAL

Title: {deal.title}
Customer budget: {deal.budget}
Quoted price: {deal.quoted_price}
Requirements: {deal.requirements or 'Not provided'}

Provide:

1. Deal overview
2. Budget compatibility
3. Requirements assessment
4. Potential objections and risks
5. Deal strengths
6. Negotiation suggestions
7. Recommended next action
8. Missing information to confirm

Previous customer memories:

{memory_text or 'No previous memories available.'}
"""

    analysis = ask_ai(prompt, memory_text)

    conn = db_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO deals
        (customer_id, product, quoted_price, status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer["customer_id"],
        deal.title,
        deal.quoted_price,
        "Open",
        datetime.now().isoformat()
    ))

    deal_id = cursor.lastrowid

    conn.commit()
    conn.close()

    saved = save_memory(
        hindsight,
        customer["customer_id"],
        (
            f"Deal: {deal.title}. "
            f"Budget: {deal.budget}. "
            f"Quoted price: {deal.quoted_price}. "
            f"Requirements: {deal.requirements}. "
            f"AI analysis: {analysis}"
        ),
        "AI deal analysis"
    )

    log_interaction(
        customer["customer_id"],
        f"Deal created and analysed: {deal.title}"
    )

    return {
        "success": True,
        "deal_id": deal_id,
        "analysis": analysis,
        "memory_saved": saved
    }


# CUSTOMER INTERACTIONS

@app.post("/api/interactions")
def add_interaction(item: InteractionInput):

    customer = find_customer_by_name(
        item.customer_name
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    log_interaction(
        customer["customer_id"],
        item.message
    )

    saved = save_memory(
        get_hindsight(),
        customer["customer_id"],
        item.message,
        "Customer conversation"
    )

    return {
        "success": True,
        "message": "Interaction recorded.",
        "memory_saved": saved
    }


# CUSTOMER MEMORY SEARCH

@app.post("/api/memories/search")
def search_memories(item: MemorySearchInput):

    query = item.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Enter a search query."
        )

    conn = db_connection()

    if item.customer_name:

        rows = conn.execute(
            """
            SELECT customer_id, name, notes
            FROM customers
            WHERE LOWER(name) = LOWER(?)
            """,
            (item.customer_name.strip(),)
        ).fetchall()

    else:

        rows = conn.execute(
            """
            SELECT customer_id, name, notes
            FROM customers
            """
        ).fetchall()

    results = []

    for row in rows[:15]:

        if row["notes"] and query.lower() in row["notes"].lower():

            results.append({
                "customer_name": row["name"],
                "text": row["notes"],
                "source": "Customer profile"
            })

        interaction_rows = conn.execute("""
            SELECT message, created_at
            FROM interactions
            WHERE customer_id = ?
            ORDER BY interaction_id DESC
            LIMIT 30
        """, (row["customer_id"],)).fetchall()

        for interaction in interaction_rows:

            if query.lower() in interaction["message"].lower():

                results.append({
                    "customer_name": row["name"],
                    "text": interaction["message"],
                    "date": interaction["created_at"],
                    "source": "Saved interaction"
                })

        recalled = customer_memory(
            get_hindsight(),
            row["customer_id"],
            query
        )

        for memory in recalled:

            results.append({
                "customer_name": row["name"],
                "text": memory,
                "source": "Hindsight memory"
            })

    conn.close()

    return {
        "query": query,
        "results": results[:30]
    }


# MEETING ASSISTANT

@app.post("/api/meetings/brief")
def meeting_brief(item: MeetingInput):

    customer = find_customer_by_name(
        item.customer_name
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    hindsight = get_hindsight()

    memories = customer_memory(
        hindsight,
        customer["customer_id"],
        "Customer history, requirements, previous discussions, objections and preferences"
    )

    conn = db_connection()

    deals = conn.execute("""
        SELECT product, quoted_price, status, created_at
        FROM deals
        WHERE customer_id = ?
        ORDER BY deal_id DESC
        LIMIT 20
    """, (customer["customer_id"],)).fetchall()

    conn.close()

    prompt = f"""
Prepare a professional customer meeting brief.

Customer: {customer['name']}
Company: {customer['company']}
Recorded budget: {customer['budget']}
Meeting purpose: {item.purpose}

Previous deals:

{[dict(row) for row in deals]}

Customer memories:

{chr(10).join(memories) if memories else 'No previous memories found.'}

Include:

1. Customer background
2. Meeting objective
3. Known requirements
4. Previous deals and discussions
5. Questions to ask
6. Suggested talking points
7. Potential concerns
8. Clear next steps

Do not invent missing facts.
"""

    brief = ask_ai(
        prompt,
        "\n".join(memories)
    )

    save_memory(
        hindsight,
        customer["customer_id"],
        f"Meeting brief prepared. Purpose: {item.purpose}. Brief: {brief}",
        "Meeting preparation"
    )

    log_interaction(
        customer["customer_id"],
        f"Meeting brief prepared: {item.purpose}"
    )

    return {
        "success": True,
        "brief": brief
    }


# AI BUSINESS INSIGHTS

@app.post("/api/insights/generate")
def generate_insights():

    conn = db_connection()

    customer_count = conn.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]

    deal_rows = conn.execute("""
        SELECT d.product,
               d.quoted_price,
               d.status,
               c.name AS customer_name
        FROM deals d
        LEFT JOIN customers c
        ON c.customer_id = d.customer_id
        ORDER BY d.deal_id DESC
        LIMIT 100
    """).fetchall()

    interaction_count = conn.execute(
        "SELECT COUNT(*) FROM interactions"
    ).fetchone()[0]

    conn.close()

    deal_data = [
        dict(row) for row in deal_rows
    ]

    open_deals = [
        d for d in deal_data
        if d["status"] == "Open"
    ]

    won_deals = [
        d for d in deal_data
        if d["status"] == "Won"
    ]

    lost_deals = [
        d for d in deal_data
        if d["status"] == "Lost"
    ]

    prompt = f"""
You are DEALMIND's business intelligence analyst.

Analyse this supplied sales dataset.
Do not invent metrics or facts.

Customer count: {customer_count}
Total deals: {len(deal_data)}
Open deals: {len(open_deals)}
Won deals: {len(won_deals)}
Lost deals: {len(lost_deals)}
Customer interactions: {interaction_count}

Deal records:

{deal_data}

Provide:

1. Executive summary
2. Positive patterns and opportunities
3. Risks and deals needing attention
4. Practical recommendations
5. Data limitations

Only draw conclusions supported by the supplied data.
"""

    insights = ask_ai(prompt)

    return {
        "success": True,
        "insights": insights,
        "metrics": {
            "customers": customer_count,
            "deals": len(deal_data),
            "open_deals": len(open_deals),
            "won_deals": len(won_deals),
            "lost_deals": len(lost_deals),
            "interactions": interaction_count,
            "risks": len(lost_deals),
            "opportunities": len(open_deals)
        }
    }


# DASHBOARD

@app.get("/api/dashboard")
def dashboard():

    conn = db_connection()

    customers = conn.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]

    deals = conn.execute(
        "SELECT COUNT(*) FROM deals"
    ).fetchone()[0]

    interactions = conn.execute(
        "SELECT COUNT(*) FROM interactions"
    ).fetchone()[0]

    open_deals = conn.execute(
        "SELECT COUNT(*) FROM deals WHERE status = 'Open'"
    ).fetchone()[0]

    recent = conn.execute("""
        SELECT message AS activity, created_at
        FROM interactions
        ORDER BY interaction_id DESC
        LIMIT 8
    """).fetchall()

    conn.close()

    return {
        "customers": customers,
        "deals": deals,
        "memories": interactions,
        "insights": 0,
        "risks": 0,
        "opportunities": open_deals,
        "recent_activity": [
            dict(row) for row in recent
        ]
    }
