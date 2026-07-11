# 🚀 StarIntel Market Intelligence Engine

An AI-powered startup and media intelligence platform built entirely on n8n.

StarIntel transforms raw startup news into executive-grade market intelligence by automatically generating:

* Strategic Executive Insights
* Macro Industry Trends
* Executive Summaries
* Curated Newsletters

and delivering them through a professionally designed HTML newsletter.

---

# Overview

StarIntel is designed to automate the intelligence gathering process for leadership teams, analysts, innovation teams, and media strategists.

Instead of manually reviewing dozens of startup articles, the workflow:

1. Collects startup news from Google Sheets
2. Filters and cleans the dataset
3. Uses AI to generate strategic insights
4. Detects ecosystem-wide market trends
5. Creates executive summaries
6. Produces a professional newsletter
7. Distributes reports automatically via Gmail

---

# Workflow Architecture

```mermaid
flowchart LR

A[Google Sheets Trigger]

B[Filter Last 7 Days]

C[Sort Latest News]

D[Deduplicate Articles]

E[Top 12 News]

F[Executive Insight Agent]
G[Macro Trends Agent]
H[Executive Summary Agent]

I[Hero Story Selection]

J[Merge AI Outputs]

K[Newsletter Data Layer]

L[Figma HTML Template]

M[Gmail Delivery]

A --> B
B --> C
C --> D
D --> E

E --> F
E --> G
E --> H
E --> I

F --> J
G --> J
H --> J
I --> J

J --> K
K --> L
L --> M
```

---

# Core Components

## 1. News Ingestion Layer

### Google Sheets Trigger

Acts as the workflow entry point.

Monitors:

```text
Startup Tracker
└── News_Log_V2
```

Purpose:

* Detect new startup news
* Trigger newsletter generation automatically

---

## 2. Data Processing Layer

### Filter Last 7 Days

Filters outdated articles.

Business Rule:

```text
Published Date >= Last 7 Days
```

---

### Sort Latest News

Orders records:

```text
Newest → Oldest
```

---

### Deduplicate

Removes duplicate stories using:

```text
Article Title
```

---

### Top News Selection

Limits processing to:

```text
Top 12 Stories
```

Benefits:

* Faster AI execution
* Lower compute cost
* Cleaner newsletter

---

# AI Intelligence Layer

The workflow contains three independent intelligence engines.

---

## Executive Insight Engine

### Node

```text
AI Agent
```

### Model

```text
llama3:8b
```

### Runtime

```text
Ollama
```

### Purpose

Generates strategic relevance for each article.

Example:

```text
AI infrastructure investments signal growing enterprise demand for scalable automation platforms.
```

Focus Areas:

* Media technology
* Sports broadcasting
* Streaming
* OTT
* AdTech
* AI infrastructure

---

## Macro Trends Engine

### Node

```text
Macro Trends AI Agent
```

Purpose:

Analyze all selected stories collectively.

Produces:

```json
[
  "Enterprise AI funding remains strong",
  "Strategic acquisitions accelerate market consolidation",
  "Streaming infrastructure investments continue growing"
]
```

Rules:

* Exactly 3 trends
* Evidence based
* No hallucinations

---

## Executive Summary Engine

### Node

```text
Executive Summary
```

Purpose:

Generate one leadership-level market signal.

Output:

```text
Strategic investment activity suggests accelerating competition across AI-powered media and content infrastructure platforms.
```

Characteristics:

* Single sentence
* Maximum 30 words
* Executive tone
* Decision-maker focused

---

# Newsletter Intelligence Layer

## Hero Story Selection

Automatically identifies:

```text
Most Important Story
```

Used as:

* Newsletter headline
* Hero section
* Primary call-to-action

---

## Strategic Categorization

Automatically classifies topics:

* AI
* Broadcasting
* Streaming
* Media Rights
* Media Technology
* Industry News

---

# Presentation Layer

## Figma Newsletter Template

The newsletter UI is generated through a custom HTML rendering engine.

Sections include:

### Hero Story

Featured article of the week.

### More News & Insights

Additional strategic stories.

### Macro Trends

AI-generated ecosystem observations.

### Executive Intelligence

Leadership-focused insights.

### Newsletter CTA

Subscriber acquisition block.

### Footer

Branding and newsletter controls.

---

# Delivery Layer

## Gmail Distribution

Node:

```text
Send a Message
```

Responsible for:

* HTML rendering
* Email delivery
* Newsletter distribution

---

# Technology Stack

| Component          | Technology            |
| ------------------ | --------------------- |
| Workflow Engine    | n8n                   |
| LLM Runtime        | Ollama                |
| Model              | Llama3 8B             |
| Data Source        | Google Sheets         |
| Email Service      | Gmail                 |
| Processing         | JavaScript            |
| Prompt Engineering | LangChain Agent Nodes |
| Template System    | Custom HTML           |

---

# Required Credentials

## Google Sheets OAuth

Used by:

```text
Google Sheets Trigger
```

---

## Gmail OAuth

Used by:

```text
Send a Message
```

---

## Ollama API

Used by:

```text
AI Agent
Macro Trends AI Agent
Executive Summary Agent
```

---

# Expected Dataset Schema

| Column       |
| ------------ |
| Startup Name |
| Title        |
| Published    |
| Source       |
| Link         |
| Fetched At   |
| Insights     |

---

# Local Setup

## Install n8n

```bash
npm install -g n8n
```

---

## Install Ollama

```bash
ollama pull llama3:8b
```

Start Ollama:

```bash
ollama serve
```

---

## Import Workflow

Import:

```text
New Updated Workflow.json
```

into n8n.

---

# Output Artifacts

The workflow generates:

### Executive Insights

Per-article strategic observations.

### Macro Trends

Weekly ecosystem signals.

### Executive Summary

Single leadership takeaway.

### HTML Newsletter

Fully branded market intelligence newsletter.

### Gmail Report

Automated newsletter delivery.

---

# Troubleshooting

## Empty Newsletter

Verify:

* Published column
* Fetched At column
* Date formats

---

## Ollama Not Responding

Check:

```bash
ollama serve
```

and ensure:

```bash
ollama list
```

shows:

```text
llama3:8b
```

---

## Gmail Delivery Failure

Verify:

* OAuth token validity
* Gmail permissions
* Recipient configuration

---

# Future Enhancements

* OpenAI Integration
* Gemini Integration
* RSS Feed Connectors
* Slack Delivery
* Microsoft Teams Delivery
* Dynamic Topic Classification
* Sentiment Analysis
* Startup Scoring Engine
* Funding Trend Dashboard
* Competitive Intelligence Reports

---

# Developer

Rushikesh Deshmukh

Production Technology Intern

JioStar

---


