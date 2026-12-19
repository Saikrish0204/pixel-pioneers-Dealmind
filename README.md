# DEALMIND V2
### AI-Powered Deal Intelligence & Customer Memory Agent

<p align="center">
  <b>Turning customer conversations into actionable business intelligence.</b>
</p>

---

## Overview

DEALMIND is an AI-powered deal intelligence platform designed to help businesses understand customer interactions, maintain historical context, and make better-informed sales decisions.

Unlike conventional AI assistants that may lose context between sessions, DEALMIND uses long-term memory to retain relevant customer information and retrieve it when needed.

The project combines Large Language Models (LLMs), persistent memory, and structured data management to support more context-aware business workflows.

## The Problem

Sales teams frequently deal with:

- Repeated customer conversations.
- Forgotten customer requirements.
- Lost follow-up commitments.
- Difficulty tracking objections.
- Limited context before customer meetings.
- Time-consuming meeting preparation.

Important customer information can become scattered across conversations and records.

## Our Solution

DEALMIND brings customer context and AI intelligence together.

It is designed to:

- Retain important customer interaction details.
- Retrieve relevant historical information.
- Analyse deal information.
- Generate customer meeting briefs.
- Provide structured sales recommendations.

## Key Features

### 1. Long-Term Customer Memory
Uses Hindsight to retain and retrieve relevant customer information across interactions.

### 2. AI-Powered Intelligence
Uses Groq-powered LLM inference to process information and generate contextual responses.

### 3. Customer Context Retrieval
Retrieves relevant historical information to support customer-specific workflows.

### 4. Meeting Intelligence
Generates structured meeting briefs using available customer context.

### 5. Deal Management
Designed to organise customer and deal information for better sales workflow management.

### 6. Structured Data Storage
Uses SQLite for persistent application data in the backend implementation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Groq | LLM inference |
| Hindsight | Long-term AI memory |
| SQLite | Structured data storage |
| HTML | Website structure |
| CSS | Website styling |
| JavaScript | Website interactions |
| python-dotenv | Environment configuration |

## System Architecture

```text
             USER INPUT
                 |
                 v
        DEALMIND APPLICATION
                 |
          +------+------+
          |             |
          v             v
     GROQ AI       HINDSIGHT
    INTELLIGENCE    MEMORY
          |             |
          v             v
     AI ANALYSIS   MEMORY RECALL
          |             |
          +------+------+
                 |
                 v
       CONTEXTUAL RESPONSE
                 |
                 v
          USER OUTPUT
```

## Project Structure

```text
pixel-pioneers-Dealmind/
│
├── main.py
├── index.html
├── style.css
├── script.js
│
├── requirements.txt
├── .env.example
├── .gitignore
│
└── README.md
```

## Installation

### Prerequisites

- Python 3.10 or later
- Groq API key
- Hindsight API credentials

### Step 1: Clone the repository

```bash
git clone https://github.com/Saikrish0204/pixel-pioneers-Dealmind.git
```

### Step 2: Enter the project directory

```bash
cd pixel-pioneers-Dealmind
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your own API credentials:

```env
GROQ_API_KEY=your_groq_api_key
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=your_hindsight_base_url
HINDSIGHT_BANK_ID=dealmind-customers
GROQ_MODEL=your_supported_groq_model
```

Never upload your real `.env` file or API keys to GitHub.

### Step 5: Run the application

```bash
python main.py
```

**Note:** The backend setup and external API integrations must be configured before running the application. Refer to the source code for the currently implemented workflows.

## Development Roadmap

| Version | Planned Improvements |
|---|---|
| V1 | AI-powered customer memory and meeting intelligence |
| V2 | Improved deal analysis and customer management |
| V3 | Advanced AI recommendations |
| V4 | Interactive dashboard and analytics |
| V5 | Enhanced website and user experience |
| V6 | Deployment and production improvements |

## Project Vision

Our vision is to develop DEALMIND into an intelligent business assistant that helps sales teams preserve customer knowledge, understand deal progress, and make more informed decisions.

## Security

- API credentials are managed through environment variables.
- Sensitive configuration files should not be committed.
- Customer information should be handled responsibly.
- Production deployments require appropriate access controls.

## Contributors

**Project Developer:** Saikrish0204

**Project:** DEALMIND

**Category:** Artificial Intelligence | Business Intelligence | Agentic AI

---

<p align="center">
  <b>DEALMIND — Intelligence That Remembers.</b>
</p>
