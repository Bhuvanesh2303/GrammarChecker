# Grammar Checker — Dependency Parsing NLP

An interactive, browser-based Python application that teaches how **Dependency Parsing** works in NLP, step-by-step. Built with spaCy and a lightweight vanilla Python web server — no heavy frameworks needed.

---

## What is Dependency Parsing?

> "Dependency parsing is an NLP technique that analyzes the grammatical structure of a sentence by identifying relationships between words."

Instead of just labeling words, dependency parsing builds a **tree structure** that shows *how* words relate:

| Word  | Role              | Dep Label |
|-------|-------------------|-----------|
| She   | Nominal subject   | `nsubj`   |
| eats  | Root verb         | `ROOT`    |
| food  | Direct object     | `dobj`    |

---

## How the NLP Pipeline Works

```
Input Sentence
      │
      ▼
┌─────────────────┐
│  Tokenization   │  Split into words: [She] [go] [to] [school]
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   POS Tagging   │  She→PRON, go→VERB, to→ADP, school→NOUN
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│  Dependency Parsing  │  nsubj, ROOT, prep, pobj relationships
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│   Grammar Checking   │  Subject-verb agreement, continuous tense
└──────────────────────┘
```

---

## Grammar Rules Implemented

### 1. Subject-Verb Agreement
Detects when a 3rd-person singular subject (he/she/it) is paired with an unconjugated verb.

| Input              | Error                    | Correction             |
|--------------------|--------------------------|------------------------|
| She **go** to school | `go` should be `goes`  | She **goes** to school |
| He **run** fast    | `run` should be `runs`   | He **runs** fast       |

### 2. Continuous Tense Error
Detects `-ing` verbs used without an auxiliary `be` verb.

| Input               | Error                          | Correction                  |
|---------------------|--------------------------------|-----------------------------|
| She **running** fast | Missing `is` before `running` | She **is running** fast      |
| He **playing** cricket | Missing `is/are`           | He **is playing** cricket    |

---

## Project Structure

```
GrammarChecker/
├── checker.py        ← NLP logic (tokenization, POS, dependency parsing, grammar rules)
├── main.py           ← HTTP server (serves UI + /analyze API endpoint)
├── index.html        ← Frontend (theory, input form, visual results)
├── requirements.txt  ← Python dependencies
└── README.md         ← This file
```

---

## How to Run

### Step 1 — Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Download the spaCy English model
```bash
python -m spacy download en_core_web_sm
```

### Step 3 — Start the server
```bash
python main.py
```

### Step 4 — Open the app
Open your browser and visit:
```
http://localhost:5000
```

---

## Sample Input & Output

### Input
```
She go to school
```

### Output

**Tokens:**
`She` `go` `to` `school`

**POS Tags:**
| Word   | POS  |
|--------|------|
| She    | PRON |
| go     | VERB |
| to     | ADP  |
| school | NOUN |

**Dependencies:**
| Word   | Dep Label | Head |
|--------|-----------|------|
| She    | nsubj     | go   |
| go     | ROOT      | go   |
| to     | prep      | go   |
| school | pobj      | to   |

**Grammar Error:**
- Type: Subject-Verb Agreement
- Error word: `go`
- Suggestion: `goes`
- Explanation: With the subject 'She' (3rd person singular), use 'goes' instead of 'go'.

**Corrected Sentence:**
> She **goes** to school

---

## Tech Stack

| Layer    | Technology           |
|----------|----------------------|
| NLP      | spaCy 3.x            |
| Backend  | Python (stdlib http.server) |
| Frontend | HTML + CSS + Vanilla JS |
| Model    | en_core_web_sm       |

---

## Educational Goals

This project is designed for students to:
- Understand how NLP pipelines work end-to-end
- Visualize dependency trees and grammatical roles
- Learn how grammar rules can be programmatically enforced
- Practice explaining NLP concepts in viva/presentations
