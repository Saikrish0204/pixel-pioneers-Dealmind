# DEALMIND - FIXED VERSION
# Run: pip install hindsight-client groq
# Then: python main.py

import asyncio
import sqlite3
import os
from hindsight_client import Hindsight
from groq import Groq

HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY", "PASTE_YOUR_HINDSIGHT_KEY_HERE")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "PASTE_YOUR_GROQ_KEY_HERE")
BANK_ID = "dealmind-test"

conn = sqlite3.connect("dealmind.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY, name TEXT, company TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS deals (id INTEGER PRIMARY KEY, customer_id INTEGER, title TEXT, value INTEGER, status TEXT, objection TEXT, strategy TEXT)")
conn.commit()

def add_customer(name, company):
    cur.execute("INSERT INTO customers (name, company) VALUES (?,?)", (name, company))
    conn.commit()
    return cur.lastrowid

def add_deal(cid, title, value, status, objection, strategy):
    cur.execute("INSERT INTO deals (customer_id, title, value, status, objection, strategy) VALUES (?,?,?,?,?,?)", (cid, title, value, status, objection, strategy))
    conn.commit()

async def main():
    print("=== DEALMIND - AI Sales Agent ===")
    cust_name = input("Customer Name (Enter = Ravi): ").strip() or "Ravi"
    company = input("Company (Enter = TechCorp): ").strip() or "TechCorp"
    budget = input("Budget (Enter = 5 lakhs): ").strip() or "5 lakhs"
    objection = input("Objection (Enter = Pricing too high): ").strip() or "Pricing too high"

    hindsight = Hindsight(base_url="https://api.hindsight.vectorize.io", api_key=HINDSIGHT_API_KEY)
    groq_client = Groq(api_key=GROQ_API_KEY)

    print("\nSaving memories...")
    a = add_customer("Ravi", "TechCorp")
    add_deal(a, "Inventory Software", 500000, "Lost", "Pricing too high", "Standard pricing - failed")
    await hindsight.aretain(bank_id=BANK_ID, content="Customer Ravi from TechCorp. Ravi said budget is 5 lakhs only. He has price objection. Competitor XYZ offered lower price. Deal LOST due to pricing.")

    b = add_customer("Priya", "Priya Retail")
    add_deal(b, "Retail CRM", 750000, "Won", "Implementation concern", "Free onboarding - worked")
    await hindsight.aretain(bank_id=BANK_ID, content="Customer Priya from Priya Retail. She worried about implementation. We offered free onboarding and training. Deal WON.")

    c = add_customer(cust_name, company)
    add_deal(c, "Current Deal", 600000, "Active", objection, "Pending")
    await hindsight.aretain(bank_id=BANK_ID, content=f"Customer {cust_name} from {company}. Current deal. Budget is {budget}. Objection: {objection}.")

    print("Memories Saved!")

    result = await hindsight.arecall(bank_id=BANK_ID, query=f"What does {cust_name} need? What worked for pricing objection deals?")
    memories_list = []
    for m in result.results:
        txt = getattr(m, "text", None) or getattr(m, "content", None) or str(m)
        memories_list.append(f"- {txt}")
    memories_text = "\n".join(memories_list)

    print("\n--- WITHOUT MEMORY (Generic AI) ---")
    no_memory = groq_client.chat.completions.create(model="openai/gpt-oss-20b", messages=[{"role": "user", "content": f"Give a meeting brief for customer {cust_name} from {company}."}])
    print(no_memory.choices[0].message.content)

    print("\n--- WITH HINDSIGHT MEMORY (DealMind) ---")
    with_memory = groq_client.chat.completions.create(model="openai/gpt-oss-20b", messages=[
        {"role": "system", "content": "You are DealMind. Use ONLY past memories. Do not invent facts. Separate EVIDENCE vs SUGGESTION."},
        {"role": "user", "content": f"Past Memories:\n{memories_text}\n\nTask: Give meeting brief for {cust_name}. Include: 1. Previous Objections 2. Evidence from Ravi/Priya 3. What to suggest 4. Next questions"}
    ])
    print(with_memory.choices[0].message.content)

    await hindsight.aclose()
    print("\nDONE!")

if __name__ == "__main__":
    asyncio.run(main())
