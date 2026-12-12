# DealFlow

Two-way B2B matchmaking platform that helps buyers, sellers, and partners find qualified companies, understand why each match fits, verify strict requirements, and start conversations.

## Features
- **Plain-language intake**: Converts everyday business requests (e.g., *"20,000 food-safe printed pouches per month in Madhya Pradesh"*) into editable structured requirements.
- **Strict hard-requirement gates**: Automatically excludes candidates failing delivery region, required certifications, or minimum order quantity before ranking.
- **Two-way & complementary matching**: Matches needs to capabilities across **113 fictional B2B profiles**, including reverse capacity matching (e.g., `Sharma Foods` spare snack line capacity matched with `Malwa Crunch` and `Betwa Bites D2C`).
- **Explainable rankings & verifiable Trust Score**: Shows why each match ranks `#1`, `#2`, etc., alongside a 5-signal Trust Score breakdown.
- **Operating modes & AI Advisor chatbot**: Switch between `Balanced`, `Buyer`, `Seller`, and `Collaborator` modes with contextual suggestions.
- **Timeframe records & analytics**: Compare `Past Week`, `Past Month`, and `Past Year` added profit vs downflow, plus 1-click **Merge Similar Data**.
- **Two-sided connection requests & Deal Rooms**: Send editable introductions with the match rationale shown to the recipient, accept requests into active deals, and track milestones.

## Quick Start (Zero External Dependencies)
Requires Python 3.10+.

```bash
python server.py
```

Then open **http://127.0.0.1:8080** in your browser.

## Run Tests

```bash
python -m unittest tests.test_dealflow -v
```
