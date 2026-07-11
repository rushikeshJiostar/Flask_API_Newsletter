# Setup Guide

## Overview

This guide explains how to configure and run the StarIntel Market Intelligence Engine locally using n8n, Ollama, Google Sheets, and Gmail.

---

# Prerequisites

Before starting, ensure the following are installed:

* Node.js 18+
* npm
* n8n
* Ollama
* Gmail Account
* Google Cloud Project

---

# Install n8n

```bash
npm install -g n8n
```

Verify installation:

```bash
n8n --version
```

---

# Install Ollama

Download Ollama:

https://ollama.com

Verify installation:

```bash
ollama --version
```

---

# Pull Llama3 Model

The workflow uses Llama 3 8B for:

* Executive Insights
* Macro Trends
* Executive Summary

Pull the model:

```bash
ollama pull llama3:8b
```

Verify:

```bash
ollama list
```

Expected:

```text
llama3:8b
```

---

# Start Ollama Server

Launch the local inference server:

```bash
ollama serve
```

Default endpoint:

```text
http://localhost:11434
```

---

# Start n8n

Run:

```bash
n8n start
```

Default UI:

```text
http://localhost:5678
```

---

# Import Workflow

1. Open n8n
2. Click Workflows
3. Import from File
4. Select:

```text
New Updated Workflow.json
```

5. Save Workflow

---

# Configure Credentials

## Google Sheets OAuth

Used by:

```text
Google Sheets Trigger
```

Steps:

1. Open Credentials
2. Create Google Sheets OAuth Credential
3. Authenticate Google Account
4. Select Startup Tracker Sheet

---

## Gmail OAuth

Used by:

```text
Send a Message
```

Steps:

1. Create Gmail OAuth Credential
2. Authenticate Gmail Account
3. Grant Send Mail Permission

---

## Ollama Credential

Used by:

```text
AI Agent
Macro Trends Agent
Executive Summary Agent
```

Configuration:

```text
Base URL:
http://localhost:11434
```

---

# Verify Data Source

The workflow expects a Google Sheet named:

```text
Startup Tracker
```

Worksheet:

```text
News_Log_V2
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

# Test Execution

Add a sample article to Google Sheets.

Example:

```text
Startup Name: OpenAI
Title: OpenAI launches new AI infrastructure initiative
Published: 2026-06-01
Source: TechCrunch
Link: https://example.com
```

Expected Result:

* Workflow Triggered
* Insight Generated
* Macro Trends Generated
* Executive Summary Generated
* Newsletter Sent

---


## Ollama

Recommended:

```text
8GB+ RAM
4 CPU Cores
```

For faster inference:

```text
16GB RAM
8 CPU Cores
```

---

# Workflow Validation Checklist

* Google Sheets Trigger Connected
* Gmail OAuth Connected
* Ollama Running
* Llama3 Downloaded
* Workflow Active
* Newsletter Delivered

If all checks pass, the workflow is production-ready.
