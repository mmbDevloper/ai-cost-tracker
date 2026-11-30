# LLM Tracker

Sends one prompt to Google Gemini and Groq, then prints each reply and a
table of input tokens, output tokens, seconds and cost in USD. Results are
also saved to `results.json`.

## Setup

```bash
git clone <repo-url> && cd <repo>
uv sync
```

Keys: Gemini from Google AI Studio, Groq from the GroqCloud console.
Prices in `.env` are USD per 1M tokens, copied from each provider's pricing page.

## Run

```bash
uv run tracker.py "Explain what a token is in two sentences."
```

## Sample output

[
  {
    "provider": "gemini",
    "model": "gemini-4-hydrogen",
    "reply": "In artificial intelligence, a token is the fundamental unit of text—such as a word, part of a word, or punctuation mark—that a language model uses to process information. By converting text into sequences of these tokens, the model can analyze patterns and predict what comes next when generating a response.",
    "input_tokens": 40,
    "output_tokens": 487,
    "input_price_per_m": 1.5,
    "output_price_per_m": 7.5,
    "cost_usd": 0.0037125
  },
  {
    "provider": "groq",
    "model": "openai/gpt-oss-120b",
    "reply": "A token is the smallest unit of text that a language model processes, which can be a whole word, a sub‑word piece, punctuation mark, or even a single character, depending on the model’s tokenization scheme. In practice, each token is mapped to a numerical identifier that the model uses to look up embeddings and generate predictions.",
    "input_tokens": 80,
    "output_tokens": 141,
    "input_price_per_m": 0.15,
    "output_price_per_m": 0.6,
    "cost_usd": 9.659999999999999e-05
  }
]

## What I learned

what i learn is when i compare this both models i found groq model is more efficient as compare to gemini model in comparision of time and output tokens and have huge diffrence