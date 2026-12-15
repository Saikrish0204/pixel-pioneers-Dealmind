# Pixel Pioneers - DealMind
# AI Sales Agent that never forgets

import os

# Step 1: Nee Keys ikkada pettali
HINDSIGHT_API_KEY = "PASTE_HINDSIGHT_KEY_HERE"
GROQ_API_KEY = "PASTE_GROQ_KEY_HERE"

# Step 2: Fake Memory - Demo kosam
# Real lo idi Hindsight nundi vasthundhi
memory = {
    "Ravi - TechCorp": [
        "Budget tight, competitor is XYZ",
        "Objection: price too high, needs discount",
        "Wants demo next week"
    ],
    "Priya - FinEdge": [
        "Likes product",
        "Waiting for CEO approval"
    ]
}

def prep_for_call(name):
    print(f"\n--- DealMind Brief for {name} ---")
    print("Past Memory:")
    for point in memory.get(name, ["No past data"]):
        print(f" - {point}")
    print("\nSuggested Next Step: Address budget concern + offer demo")
    print("-----------------------------")

# Demo Run
print("DealMind Agent Started...")
prep_for_call("Ravi - TechCorp")
prep_for_call("Priya - FinEdge")
