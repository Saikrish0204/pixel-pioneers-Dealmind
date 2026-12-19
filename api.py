import os
import sqlite3
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import main


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(
    title="DEALMIND AI Deal Intelligence",
    description="AI-powered customer memory and deal intelligence",
    version="6.0"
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
    allow_headers=["*"]
)


# ==========================================
# 2. DATABASE
# Uses the SAME database schema as main.py
# ==========================================

def get_db():
    conn = sqlite3.connect(main.DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    main.initialize_database()

    with get_db() as conn:

        customer_columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(customers)"
            ).fetchall()
        ]

        if "email" not in customer_columns:
            conn.execute(
                "ALTER TABLE customers ADD COLUMN email TEXT"
            )

        if "notes" not in customer_columns:
            conn.execute(
                "ALTER TABLE customers ADD COLUMN notes TEXT"
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS insight_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT,
                created_at TEXT
            )
        """)

        conn.commit()


initialize_database()


# ==========================================
# 3. AI CLIENTS
# ==========================================

def get_groq():

    key = os.getenv("GROQ_API_KEY")

    if not key:
        return None

    return main.Groq(api_key=key)


def get_hindsight():

    key = os.getenv("HINDSIGHT_API_KEY")

    if not key:
        return None

    return main.Hindsight(
        base_url=main.HINDSIGHT_BASE_URL,
        api_key=key
    )


def generate_ai(prompt, memory=""):

    client = get_groq()

    if client is None:
        raise HTTPException(
            status_code=503,
            detail="Groq API key is not configured."
        )

    return main.generate_ai_response(
        client,
        prompt,
        memory
    )


def get_customer_by_name(name):

    with get_db() as conn:

        customer = conn.execute("""
            SELECT *
            FROM customers
            WHERE LOWER(name) = LOWER(?)
            LIMIT 1
        """, (name.strip(),)).fetchone()

    return customer


def ensure_customer(name, company="", budget=0):

    customer = get_customer_by_name(name)

    if customer:
        return customer["customer_id"]

    customer_id = str(uuid.uuid4())

    main.add_customer(
        customer_id,
        name,
        company,
        budget
    )

    return customer_id


# ==========================================
# 4. HINDSIGHT MEMORY HELPERS
# ==========================================

def save_customer_memory(
    customer_id,
    content,
    context="Customer interaction"
):

    hindsight = get_hindsight()

    if hindsight is None:
        return False

    try:

        main.initialize_customer_memory(
            hindsight,
            customer_id
        )

        main.store_memory(
            hindsight,
            customer_id,
            content,
            context=context
        )

        return True

    except Exception as error:

        print("Hindsight save error:", error)
        return False


def recall_customer_memory(customer_id, query):

    hindsight = get_hindsight()

    if hindsight is None:
        return []

    try:

        return main.recall_memory(
            hindsight,
            customer_id,
            query
        )

    except Exception as error:

        print("Hindsight recall error:", error)
        return []


# ==========================================
# 5. REQUEST MODELS
# ==========================================

class CustomerInput(BaseModel):

    name: str
    company: Optional[str] = ""
    email: Optional[str] = ""
    notes: Optional[str] = ""


class DealInput(BaseModel):

    customer_name: str
    title: str
    budget: float = 0
    quoted_price: float
    requirements: Optional[str] = ""


class MemorySearchInput(BaseModel):

    query: str


class MeetingInput(BaseModel):

    customer_name: str
    purpose: str


class InteractionInput(BaseModel):

    customer_name: str
    message: str


# ==========================================
# 6. HOME AND SYSTEM STATUS
# ==========================================

@app.get("/")
def home():

    return {
        "project": "DEALMIND",
        "version": "6.0",
        "status": "online",
        "message": "AI Deal Intelligence API is running"
    }


@app.get("/health")
def health():

    return {
        "status": "online"
    }


@app.get("/api/status")
def status():

    return {
        "backend": "connected",
        "database": "initialized",

        "groq_configured": bool(
            os.getenv("GROQ_API_KEY")
        ),

        "hindsight_configured": bool(
            os.getenv("HINDSIGHT_API_KEY")
        ),

        "groq": (
            "configured"
            if os.getenv("GROQ_API_KEY")
            else "missing"
        ),

        "hindsight": (
            "configured"
            if os.getenv("HINDSIGHT_API_KEY")
            else "missing"
        )
    }


# ==========================================
# 7. CUSTOMER MANAGEMENT
# ==========================================

@app.get("/api/customers")
def get_customers():

    with get_db() as conn:

        rows = conn.execute("""
            SELECT
                customer_id,
                name,
                company,
                budget,
                email,
                notes,
                created_at
            FROM customers
            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


@app.post("/api/customers")
def add_customer(customer: CustomerInput):

    if not customer.name.strip():

        raise HTTPException(
            status_code=400,
            detail="Customer name is required."
        )

    customer_id = str(uuid.uuid4())

    try:

        main.add_customer(
            customer_id,
            customer.name.strip(),
            customer.company or "",
            0
        )

        with get_db() as conn:

            conn.execute("""
                UPDATE customers
                SET email = ?, notes = ?
                WHERE customer_id = ?
            """, (
                customer.email or "",
                customer.notes or "",
                customer_id
            ))

            conn.commit()

        save_customer_memory(
            customer_id,
            f"""
            Customer: {customer.name}
            Company: {customer.company}
            Email: {customer.email}
            Notes: {customer.notes}
            """,
            context="Customer profile"
        )

        return {
            "success": True,
            "customer_id": customer_id,
            "message": "Customer saved successfully"
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 8. DEAL INTELLIGENCE
# ==========================================

@app.get("/api/deals")
def get_deals():

    with get_db() as conn:

        rows = conn.execute("""
            SELECT
                d.deal_id,
                d.customer_id,
                d.product,
                d.quoted_price,
                d.status,
                d.created_at,
                c.name AS customer_name
            FROM deals d
            LEFT JOIN customers c
                ON d.customer_id = c.customer_id
            ORDER BY d.deal_id DESC
        """).fetchall()

    return [dict(row) for row in rows]


@app.post("/api/deals/analyze")
def analyze_deal(deal: DealInput):

    if not deal.customer_name.strip():
        raise HTTPException(400, "Customer name is required.")

    if not deal.title.strip():
        raise HTTPException(400, "Deal title is required.")

    if deal.quoted_price < 0 or deal.budget < 0:
        raise HTTPException(400, "Amounts cannot be negative.")

    try:

        customer_id = ensure_customer(
            deal.customer_name,
            budget=deal.budget
        )

        with get_db() as conn:

            conn.execute("""
                UPDATE customers
                SET budget = ?
                WHERE customer_id = ?
            """, (deal.budget, customer_id))

            conn.commit()

        memories = recall_customer_memory(
            customer_id,
            "Previous discussions, customer preferences, "
            "requirements and objections"
        )

        memory_text = "\n".join(memories)

        prompt = f"""
        Analyse this business deal professionally.

        Customer: {deal.customer_name}

        Deal: {deal.title}

        Customer Budget: {deal.budget}

        Quoted Price: {deal.quoted_price}

        Requirements: {deal.requirements}

        Provide:

        1. Deal Overview
        2. Budget Compatibility
        3. Requirements Analysis
        4. Potential Objections
        5. Deal Strengths
        6. Deal Risks
        7. Recommended Strategy
        8. Next Best Action

        Distinguish facts from assumptions.
        Never invent customer information.
        """

        analysis = generate_ai(
            prompt,
            memory_text
        )

        main.create_deal(
            customer_id,
            deal.title,
            deal.quoted_price
        )

        with get_db() as conn:

            deal_id = conn.execute(
                "SELECT MAX(deal_id) FROM deals"
            ).fetchone()[0]

        memory_saved = save_customer_memory(
            customer_id,
            f"""
            Deal: {deal.title}
            Quoted Price: {deal.quoted_price}
            Budget: {deal.budget}
            Requirements: {deal.requirements}
            Analysis: {analysis}
            """,
            context="Deal analysis"
        )

        return {
            "success": True,
            "deal_id": deal_id,
            "analysis": analysis,
            "memory_saved": memory_saved
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 9. CUSTOMER INTERACTIONS
# ==========================================

@app.post("/api/interactions")
def record_interaction(data: InteractionInput):

    customer = get_customer_by_name(
        data.customer_name
    )

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    customer_id = customer["customer_id"]

    if not data.message.strip():
        raise HTTPException(400, "Message is required.")

    try:

        main.record_interaction(
            get_hindsight(),
            customer_id,
            data.message
        )

        return {
            "success": True,
            "message": "Customer interaction recorded."
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 10. CUSTOMER MEMORY SEARCH
# ==========================================

@app.post("/api/memories/search")
def search_memories(data: MemorySearchInput):

    query = data.query.strip()

    if not query:
        raise HTTPException(400, "Search query is required.")

    customers = get_customers()

    results = []

    for customer in customers:

        memories = recall_customer_memory(
            customer["customer_id"],
            query
        )

        for memory in memories:

            results.append({
                "customer_name": customer["name"],
                "text": memory,
                "source": "Hindsight customer memory",
                "date": ""
            })

    return {
        "success": True,
        "results": results
    }


# ==========================================
# 11. MEETING ASSISTANT
# ==========================================

@app.post("/api/meetings/brief")
def generate_meeting_brief(data: MeetingInput):

    customer = get_customer_by_name(
        data.customer_name
    )

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found. Add the customer first."
        )

    customer_id = customer["customer_id"]

    memories = recall_customer_memory(
        customer_id,
        "Customer history, preferences, objections and discussions"
    )

    with get_db() as conn:

        deals = conn.execute("""
            SELECT product, quoted_price, status
            FROM deals
            WHERE customer_id = ?
        """, (customer_id,)).fetchall()

    prompt = f"""
    Prepare a professional customer meeting brief.

    Customer: {customer["name"]}

    Company: {customer["company"]}

    Budget: {customer["budget"]}

    Meeting Purpose: {data.purpose}

    Previous Deals: {[dict(row) for row in deals]}

    Customer Notes: {customer["notes"] or "Not available"}

    Historical Memories:
    {" ".join(memories)}

    Include:

    1. Customer Background
    2. Previous Discussions
    3. Customer Requirements
    4. Possible Objections
    5. Current Deal Progress
    6. Meeting Objectives
    7. Talking Points
    8. Suggested Next Steps

    Do not invent missing information.
    """

    try:

        brief = generate_ai(
            prompt,
            "\n".join(memories)
        )

        save_customer_memory(
            customer_id,
            f"Meeting preparation: {data.purpose}",
            context="Meeting preparation"
        )

        return {
            "success": True,
            "brief": brief
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 12. AI BUSINESS INSIGHTS
# ==========================================

@app.post("/api/insights/generate")
def generate_insights():

    with get_db() as conn:

        customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        deals = conn.execute(
            "SELECT COUNT(*) FROM deals"
        ).fetchone()[0]

        open_deals = conn.execute("""
            SELECT COUNT(*) FROM deals
            WHERE status = 'Open'
        """).fetchone()[0]

        won_deals = conn.execute("""
            SELECT COUNT(*) FROM deals
            WHERE status = 'Won'
        """).fetchone()[0]

        lost_deals = conn.execute("""
            SELECT COUNT(*) FROM deals
            WHERE status = 'Lost'
        """).fetchone()[0]

        total_value = conn.execute("""
            SELECT COALESCE(SUM(quoted_price), 0)
            FROM deals
        """).fetchone()[0]

    metrics = {
        "customers": customers,
        "deals": deals,
        "open_deals": open_deals,
        "won_deals": won_deals,
        "lost_deals": lost_deals,
        "total_value": total_value,
        "risks": lost_deals,
        "opportunities": open_deals
    }

    prompt = f"""
    Analyse the following business performance data.

    {metrics}

    Provide:

    1. Business Performance Overview
    2. Sales Pipeline Analysis
    3. Potential Risks
    4. Growth Opportunities
    5. Customer Management Observations
    6. Recommended Actions
    7. Priorities for the Next 7 Days

    Use only the supplied numbers.
    Do not invent business data.
    """

    try:

        insights = generate_ai(prompt)

        with get_db() as conn:

            conn.execute("""
                INSERT INTO insight_history
                (content, created_at)
                VALUES (?, ?)
            """, (
                insights,
                datetime.now().isoformat()
            ))

            conn.commit()

        return {
            "success": True,
            "insights": insights,
            "metrics": metrics
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# 13. DASHBOARD
# ==========================================

@app.get("/api/dashboard")
def dashboard():

    with get_db() as conn:

        customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        deals = conn.execute(
            "SELECT COUNT(*) FROM deals"
        ).fetchone()[0]

        memories = conn.execute(
            "SELECT COUNT(*) FROM interactions"
        ).fetchone()[0]

        insights = conn.execute(
            "SELECT COUNT(*) FROM insight_history"
        ).fetchone()[0]

        risks = conn.execute("""
            SELECT COUNT(*) FROM deals
            WHERE status = 'Lost'
        """).fetchone()[0]

        opportunities = conn.execute("""
            SELECT COUNT(*) FROM deals
            WHERE status = 'Open'
        """).fetchone()[0]

        recent = conn.execute("""
            SELECT
                'New customer: ' || name AS activity,
                created_at
            FROM customers

            UNION ALL

            SELECT
                'New deal: ' || product AS activity,
                created_at
            FROM deals

            UNION ALL

            SELECT
                'Customer interaction recorded' AS activity,
                created_at
            FROM interactions

            ORDER BY created_at DESC
            LIMIT 10
        """).fetchall()

    return {
        "customers": customers,
        "deals": deals,
        "memories": memories,
        "insights": insights,
        "risks": risks,
        "opportunities": opportunities,
        "recent_activity": [
            dict(row) for row in recent
        ]
    }


# ==========================================
# 14. STARTUP MESSAGE
# ==========================================

@app.get("/api")
def api_information():

    return {
        "application": "DEALMIND",
        "version": "6.0",
        "modules": [
            "Dashboard",
            "Deal Intelligence",
            "Customer Memory",
            "Meeting Assistant",
            "AI Insights",
            "Settings"
        ],
        "status": "ready"
    }
