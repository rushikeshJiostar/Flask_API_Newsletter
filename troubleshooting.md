# Troubleshooting Guide

This document covers common issues encountered while running the StarIntel Market Intelligence Engine.

---

# Workflow Not Triggering

## Symptoms

* Workflow never starts
* No executions visible

## Causes

### Google Sheets Trigger Disabled

Verify:

```text
Workflow Active = TRUE
```

---

### OAuth Expired

Reconnect:

```text
Google Sheets Credential
```

---

### Wrong Sheet Selected

Verify:

```text
Startup Tracker
News_Log_V2
```

---

# No Articles Processed

## Symptoms

Workflow runs but newsletter is empty.

## Causes

### Invalid Published Date

Expected format:

```text
2026-06-05
```

Avoid:

```text
5 June 2026
```

---

### Date Outside 7-Day Window

Current logic:

```javascript
Published >= Today - 7 Days
```

Older records are ignored.

---

# Duplicate Articles Appearing

## Symptoms

Same article appears multiple times.

## Causes

Duplicate titles differ slightly.

Example:

```text
OpenAI raises funding
```

vs

```text
OpenAI Raises Funding
```

Current deduplication uses exact title matching.

Recommended Improvement:

```javascript
title.toLowerCase()
```

before comparison.

---

# Ollama Connection Error

## Symptoms

AI Nodes Fail

Error:

```text
Connection Refused
```

---

## Solution

Verify Ollama is running:

```bash
ollama serve
```

Check endpoint:

```bash
curl http://localhost:11434
```

Expected:

```text
Ollama is running
```

---

# Model Not Found

## Symptoms

Agent nodes fail.

Error:

```text
model llama3:8b not found
```

---

## Solution

Pull model:

```bash
ollama pull llama3:8b
```

Verify:

```bash
ollama list
```

---

# Gmail Delivery Failure

## Symptoms

Newsletter generated but email not delivered.

---

## Common Causes

### Expired OAuth Token

Reconnect Gmail credential.

---

### Gmail Permission Missing

Required scope:

```text
gmail.send
```

---

### Recipient Invalid

Verify:

```text
sendTo
```

contains a valid email address.

---

# Macro Trends Not Appearing

## Symptoms

Newsletter generated without trends.

---

## Cause

Invalid JSON returned by LLM.

---

## Current Fallback

Workflow automatically returns:

```json
[
  "AI startup funding remained strong",
  "Strategic investors backed market leaders",
  "Growth capital favored proven startups"
]
```

This prevents workflow failure.

---

# Executive Summary Missing

## Symptoms

Executive Summary section empty.

---

## Causes

### No Articles Passed

Verify:

```text
Top_News
```

contains records.

---

### Merge Failure

Inspect:

```text
Merge2
```

and

```text
Code in JavaScript4
```

for missing inputs.

---

# HTML Newsletter Rendering Issues

## Symptoms

Broken email layout.

---

## Causes

### Unsupported CSS

Email clients ignore:

* Flexbox
* Grid
* Modern CSS Features

Use:

```html
<table>
```

based layouts only.

---

### External Assets Blocked

Some clients block:

```text
Google Fonts
External Images
```

Consider base64 images for production.

---

# Debugging Workflow Executions

Inside n8n:

```text
Executions
→ Open Failed Run
→ Inspect Node Data
```

Check:

1. Input Data
2. Output Data
3. Error Message
4. Execution Duration

---

# Emergency Recovery Checklist

If newsletter delivery fails:

1. Verify n8n is running
2. Verify Ollama is running
3. Verify Gmail OAuth
4. Verify Google Sheets OAuth
5. Check recent workflow execution
6. Test with one sample article
7. Re-run workflow manually

Most issues can be resolved within 5 minutes using this checklist.
