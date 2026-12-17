# DEALMIND - TASK 1 + TASK 2
# Hindsight Memory + Groq = Smart Meeting Brief
!pip install -q hindsight-client groq nest_asyncio

import nest_asyncio
nest_asyncio.apply()
import asyncio
from hindsight_client import Hindsight
from groq import Groq

HINDSIGHT_API_KEY = "PASTE_YOUR_HINDSIGHT_KEY_HERE"
GROQ_API_KEY = "PASTE_YOUR_GROQ_KEY_HERE"
BANK_ID = "dealmind-test"

async def main():
    hindsight = Hindsight(base_url="https://api.hindsight.vectorize.io", api_key=HINDSIGHT_API_KEY)
    groq_client = Groq(api_key=GROQ_API_KEY)
    print("Saving memories...")
    await hindsight.aretain(bank_id=BANK_ID, content="Customer Ravi from TechCorp. Meeting on 15 Dec 2026. Ravi said budget is 5 lakhs only. He has price objection. Competitor XYZ offered lower price.")
    await hindsight.aretain(bank_id=BANK_ID, content="Customer Ravi from TechCorp. Follow-up on 16 Dec 2026. Ravi asked for discount and demo of reporting feature. He promised to decide by 20 Dec 2026.")
    print("Memories Saved!")
    print("Recalling memories...")
    result = await hindsight.arecall(bank_id=BANK_ID, query="What does Ravi from TechCorp need before next meeting?")
    memories_list = []
    for m in result.results:
        txt = getattr(m, "text", None) or getattr(m, "content", None) or str(m)
        memories_list.append(f"- {txt}")
    memories_text = "\n".join(memories_list)
    print(memories_text)
    print("--- WITHOUT MEMORY ---")
    no_memory = groq_client.chat.completions.create(model="openai/gpt-oss-20b", messages=[{"role": "user", "content": "Give a meeting brief for customer Ravi from TechCorp."}])
    print(no_memory.choices[0].message.content)
    print("--- WITH HINDSIGHT MEMORY ---")
    with_memory = groq_client.chat.completions.create(model="openai/gpt-oss-20b", messages=[{"role": "system", "content": "You are DealMind, a sales intelligence agent. Use ONLY the past memories below to give specific advice. Do not invent facts."}, {"role": "user", "content": f"Past Memories:\n{memories_text}\n\nTask: Give a meeting brief for Ravi from TechCorp. Include: 1. Previous Objections 2. What he promised 3. What to discuss next"}])
    print(with_memory.choices[0].message.content)
    await hindsight.aclose()
    print("TASK 2 DONE!")
await main()
