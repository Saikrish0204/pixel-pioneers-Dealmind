"""
DEALMIND V2
AI-Powered Deal Intelligence Agent

Technologies:
- Python
- Groq LLM
- Hindsight Long-Term Memory
- SQLite Database
"""

import os
import sqlite3
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

APP_NAME = "DEALMIND V2"

DB_NAME = "dealmind.db"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")

HINDSIGHT_BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

BANK_PREFIX = os.getenv(
    "HINDSIGHT_BANK_ID",
    "dealmind-customers"
)


# ==========================================
# 2. INITIALIZE AI CLIENTS
# ==========================================

def initialize_clients():

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing in .env")

    if not HINDSIGHT_API_KEY:
        raise ValueError("HINDSIGHT_API_KEY is missing in .env")

    groq_client = Groq(api_key=GROQ_API_KEY)

    hindsight_client = Hindsight(
        base_url=HINDSIGHT_BASE_URL,
        api_key=HINDSIGHT_API_KEY
    )

    return groq_client, hindsight_client


# ==========================================
# 3. DATABASE MANAGEMENT
# ==========================================

def initialize_database():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            company TEXT,
            budget REAL,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deals (
            deal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            product TEXT,
            quoted_price REAL,
            status TEXT DEFAULT 'Open',
            created_at TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            message TEXT,
            created_at TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 4. CUSTOMER MANAGEMENT
# ==========================================

def add_customer(customer_id, name, company, budget):

    conn = sqlite3.connect(DB_NAME)

    try:

        conn.execute("""
            INSERT INTO customers
            (customer_id, name, company, budget, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            name,
            company,
            budget,
            datetime.now().isoformat()
        ))

        conn.commit()

        print("\nCustomer added successfully!")

    except sqlite3.IntegrityError:

        print("\nCustomer ID already exists.")

    finally:

        conn.close()


def get_customers():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT customer_id, name, company, budget
        FROM customers
    """)

    customers = cursor.fetchall()

    conn.close()

    return customers


def get_customer(customer_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT customer_id, name, company, budget
        FROM customers
        WHERE customer_id = ?
    """, (customer_id,))

    customer = cursor.fetchone()

    conn.close()

    return customer


# ==========================================
# 5. DEAL MANAGEMENT
# ==========================================

def create_deal(customer_id, product, price):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO deals
        (customer_id, product, quoted_price, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        customer_id,
        product,
        price,
        datetime.now().isoformat()
    ))

    conn.commit()

    deal_id = cursor.lastrowid

    conn.close()

    print(f"\nDeal created successfully! Deal ID: {deal_id}")


def get_customer_deals(customer_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT deal_id, product, quoted_price, status
        FROM deals
        WHERE customer_id = ?
    """, (customer_id,))

    deals = cursor.fetchall()

    conn.close()

    return deals


def update_deal_status(deal_id, status):

    allowed_statuses = ["Open", "Won", "Lost"]

    if status not in allowed_statuses:
        print("Invalid deal status.")
        return

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE deals
        SET status = ?
        WHERE deal_id = ?
    """, (status, deal_id))

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    if updated:
        print("Deal status updated successfully.")
    else:
        print("Deal not found.")


# ==========================================
# 6. HINDSIGHT MEMORY SYSTEM
# ==========================================

def get_customer_bank(customer_id):

    safe_id = "".join(
        char.lower() if char.isalnum() else "-"
        for char in customer_id
    )

    return f"{BANK_PREFIX}-{safe_id}"


def initialize_customer_memory(hindsight, customer_id):

    bank_id = get_customer_bank(customer_id)

    hindsight.create_bank(
        bank_id=bank_id,
        name=f"DEALMIND Customer {customer_id}",
        background=(
            "Stores sales interactions, customer preferences, "
            "deal history and objections for this customer."
        )
    )

    return bank_id


def store_memory(
    hindsight,
    customer_id,
    content,
    context="Customer interaction"
):

    bank_id = get_customer_bank(customer_id)

    hindsight.retain(
        bank_id=bank_id,
        content=content,
        context=context
    )


def recall_memory(hindsight, customer_id, query):

    bank_id = get_customer_bank(customer_id)

    result = hindsight.recall(
        bank_id=bank_id,
        query=query
    )

    memories = []

    for item in result.results:

        memories.append(item.text)

    return memories


# ==========================================
# 7. GROQ AI INTELLIGENCE
# ==========================================

def generate_ai_response(
    groq_client,
    prompt,
    memory=""
):

    system_prompt = """
    You are DEALMIND, an intelligent AI Deal Intelligence Agent.

    Your responsibilities:

    1. Analyse business deals.
    2. Understand customer requirements.
    3. Identify customer objections.
    4. Evaluate pricing and budgets.
    5. Generate practical recommendations.
    6. Prepare meeting briefs.
    7. Learn from previous customer interactions.

    Rules:

    - Never invent customer information.
    - Clearly distinguish facts from assumptions.
    - Explain your reasoning.
    - Give realistic recommendations.
    - Use professional business language.
    - If information is missing, mention it.
    """

    user_prompt = f"""
    RELEVANT CUSTOMER MEMORY:

    {memory if memory else "No previous memories available."}

    CURRENT REQUEST:

    {prompt}

    Provide a structured and useful response.
    """

    response = groq_client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        temperature=0.2,

        max_tokens=1500
    )

    return response.choices[0].message.content


# ==========================================
# 8. DEAL INTELLIGENCE ENGINE
# ==========================================

def analyze_deal(
    groq_client,
    hindsight,
    customer_id,
    product,
    quoted_price,
    requirements
):

    customer = get_customer(customer_id)

    if not customer:
        print("Customer not found.")
        return

    customer_name = customer[1]
    company = customer[2]
    budget = customer[3]

    previous_memories = recall_memory(
        hindsight,
        customer_id,
        f"Previous discussions, objections, preferences "
        f"and requirements of {customer_name}"
    )

    memory_text = "\n".join(previous_memories)

    prompt = f"""
    DEAL ANALYSIS

    Customer: {customer_name}

    Company: {company}

    Customer Budget: {budget}

    Product: {product}

    Quoted Price: {quoted_price}

    Customer Requirements: {requirements}

    Analyse this deal using the following structure:

    1. Deal Overview
    2. Budget Compatibility
    3. Customer Requirements
    4. Potential Objections
    5. Deal Strengths
    6. Deal Risks
    7. Recommended Sales Strategy
    8. Next Best Action

    Do not assume that a deal is good simply because
    the customer has a sufficient budget.
    """

    print("\nDEALMIND is analysing your deal...\n")

    result = generate_ai_response(
        groq_client,
        prompt,
        memory_text
    )

    print("=" * 55)
    print("DEALMIND AI DEAL ANALYSIS")
    print("=" * 55)

    print(result)

    create_deal(
        customer_id,
        product,
        quoted_price
    )

    store_memory(
        hindsight,
        customer_id,
        f"""
        Product: {product}
        Quoted Price: {quoted_price}
        Customer Requirements: {requirements}
        AI Deal Analysis: {result}
        """,
        context="Deal analysis"
    )


# ==========================================
# 9. MEETING PREPARATION
# ==========================================

def generate_meeting_brief(
    groq_client,
    hindsight,
    customer_id
):

    customer = get_customer(customer_id)

    if not customer:
        print("Customer not found.")
        return

    memories = recall_memory(
        hindsight,
        customer_id,
        "Customer history, previous discussions, "
        "objections, preferences and deal progress"
    )

    deals = get_customer_deals(customer_id)

    memory_text = "\n".join(memories)

    prompt = f"""
    Prepare a professional customer meeting brief.

    Customer: {customer[1]}

    Company: {customer[2]}

    Budget: {customer[3]}

    Previous Deals: {deals}

    Historical Information:
    {memory_text}

    Include:

    1. Customer Background
    2. Previous Discussions
    3. Important Customer Requirements
    4. Previous Objections
    5. Current Deal Progress
    6. Meeting Objectives
    7. Recommended Talking Points
    8. Suggested Next Steps

    Do not invent missing information.
    """

    print("\nPreparing meeting brief...\n")

    result = generate_ai_response(
        groq_client,
        prompt,
        memory_text
    )

    print("\n" + "=" * 55)
    print("DEALMIND MEETING BRIEF")
    print("=" * 55)

    print(result)


# ==========================================
# 10. CUSTOMER INTERACTION MEMORY
# ==========================================

def record_interaction(
    hindsight,
    customer_id,
    message
):

    customer = get_customer(customer_id)

    if not customer:
        print("Customer not found.")
        return

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO interactions
        (customer_id, message, created_at)
        VALUES (?, ?, ?)
    """, (
        customer_id,
        message,
        datetime.now().isoformat()
    ))

    conn.commit()

    conn.close()

    store_memory(
        hindsight,
        customer_id,
        message,
        context="Customer conversation"
    )

    print("Interaction recorded successfully.")


# ==========================================
# 11. DASHBOARD
# ==========================================

def show_dashboard():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM customers")
    customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM deals")
    deals = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM deals WHERE status = 'Won'
    """)
    won = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM deals WHERE status = 'Lost'
    """)
    lost = cursor.fetchone()[0]

    conn.close()

    print("\n" + "=" * 45)
    print("         DEALMIND V2 DASHBOARD")
    print("=" * 45)

    print(f"Total Customers : {customers}")
    print(f"Total Deals     : {deals}")
    print(f"Won Deals       : {won}")
    print(f"Lost Deals      : {lost}")

    print("=" * 45)


# ==========================================
# 12. MAIN APPLICATION
# ==========================================

def main():

    initialize_database()

    try:

        groq_client, hindsight = initialize_clients()

    except Exception as error:

        print(f"\nInitialization Error: {error}")
        return

    print("\n" + "=" * 50)
    print("       WELCOME TO DEALMIND V2")
    print("       AI DEAL INTELLIGENCE AGENT")
    print("=" * 50)

    try:

        while True:

            print("""
    1. Add Customer
    2. View Customers
    3. Create Deal
    4. Analyse Deal with AI
    5. Record Customer Interaction
    6. Generate Meeting Brief
    7. Update Deal Status
    8. View Dashboard
    9. Exit
    """)

            choice = input("Select an option: ").strip()

            if choice == "1":

                customer_id = input("Customer ID: ").strip()

                name = input("Customer Name: ").strip()

                company = input("Company: ").strip()

                budget = float(input("Customer Budget: "))

                if not customer_id or not name:
                    print("Customer ID and name are required.")
                    continue

                add_customer(
                    customer_id,
                    name,
                    company,
                    budget
                )

                initialize_customer_memory(
                    hindsight,
                    customer_id
                )

            elif choice == "2":

                customers = get_customers()

                print("\nREGISTERED CUSTOMERS")

                for customer in customers:
                    print(customer)

            elif choice == "3":

                customer_id = input("Customer ID: ").strip()

                product = input("Product: ").strip()

                price = float(input("Quoted Price: "))

                if not get_customer(customer_id):
                    print("Customer not found.")
                    continue

                create_deal(
                    customer_id,
                    product,
                    price
                )

            elif choice == "4":

                customer_id = input("Customer ID: ").strip()

                product = input("Product: ").strip()

                price = float(input("Quoted Price: "))

                requirements = input(
                    "Customer Requirements: "
                ).strip()

                analyze_deal(
                    groq_client,
                    hindsight,
                    customer_id,
                    product,
                    price,
                    requirements
                )

            elif choice == "5":

                customer_id = input("Customer ID: ").strip()

                message = input(
                    "Enter Customer Interaction: "
                ).strip()

                record_interaction(
                    hindsight,
                    customer_id,
                    message
                )

            elif choice == "6":

                customer_id = input("Customer ID: ").strip()

                generate_meeting_brief(
                    groq_client,
                    hindsight,
                    customer_id
                )

            elif choice == "7":

                deal_id = int(input("Deal ID: "))

                status = input(
                    "Status (Open/Won/Lost): "
                ).strip()

                update_deal_status(
                    deal_id,
                    status
                )

            elif choice == "8":

                show_dashboard()

            elif choice == "9":

                print("\nThank you for using DEALMIND V2!")

                break

            else:

                print("Invalid option. Try again.")

    except KeyboardInterrupt:

        print("\nApplication stopped.")

    except Exception as error:

        print(f"\nApplication Error: {error}")

    finally:

        hindsight.close()


if __name__ == "__main__":
    main()
