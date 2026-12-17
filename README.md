# DealMind - Sales Agent with Memory 🧠

DealMind is an AI-powered sales intelligence agent that remembers past customer conversations and generates smart meeting briefs.

Normal AI forgets everything after every chat. DealMind does not. It uses **Hindsight** as its long-term memory and **Groq** as its brain.

---

## 🚀 What Does It Do?

1.  **Remembers:** Saves every customer meeting, objection, and promise as a memory.
2.  **Recalls:** Before a new meeting, it recalls only the relevant past memories for that customer.
3.  **Briefs:** Generates a specific meeting brief using ONLY the recalled memories - no hallucination.

---

## 🆚 Without Memory vs With Memory

| Without Memory (Normal AI) | With DealMind Memory |
| :--- | :--- |
| Gives generic advice | Gives specific advice |
| Forgets budget and objections | Remembers: Budget is 5 Lakhs only |
| Forgets promises | Remembers: Ravi promised to decide by 20 Dec 2026 |
| Invents facts | Uses only real past facts |

---

## 🛠️ Tech Stack

* **Python** - Main language
* **Hindsight** - Long-term vector memory for storing & recalling customer facts
* **Groq** - Fast LLM inference (`openai/gpt-oss-20b` model)
* **Google Colab** - To run the notebook

---

## 📁 Project Structure
