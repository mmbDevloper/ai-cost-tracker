import json #import json module for saving results to a file
import os #import os module for accessing environment variables
import sys #import sys module for command line arguments
import time #import time module for measuring execution time

# Load environment variables from .env file and import necessary libraries for interacting with Gemini and Groq APIs
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

# Define a function to call the Gemini API with a given prompt and return relevant information about the response, including token usage and cost calculations.
def call_gemini(prompt: str) -> dict:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"]) #create a Gemini client using the API key from environment variables
    model = os.environ["GEMINI_MODEL"] #get the model name from environment variables
    start = time.perf_counter()
    resp = client.models.generate_content(model=model, contents=prompt)
    seconds = time.perf_counter() - start
    usage = resp.usage_metadata
    # "Thinking" tokens are billed as output, so count them too.
    output_tokens = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
    return { #return a dictionary containing relevant information about the response, including provider name, model name, reply text, token usage, execution time, and cost calculations
        "provider": "gemini",
        "model": model,
        "reply": resp.text or "",
        "input_tokens": usage.prompt_token_count or 0,
        "output_tokens": output_tokens,
        "seconds": seconds,
        "input_price_per_m": float(os.environ["GEMINI_INPUT_PRICE_PER_M"]),
        "output_price_per_m": float(os.environ["GEMINI_OUTPUT_PRICE_PER_M"]),
    }

# Define a function to call the Groq API with a given prompt and return relevant information about the response, including token usage and cost calculations.
def call_groq(prompt: str) -> dict:
    client = Groq(api_key=os.environ["GROQ_API_KEY"]) #create a Groq client using the API key from environment variables
    model = os.environ["GROQ_MODEL"] #get the model name from environment variables
    start = time.perf_counter()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    seconds = time.perf_counter() - start #measure the time taken for the API call
    return { #return a dictionary containing relevant information about the response, including provider name, model name, reply text, token usage, execution time, and cost calculations
        "provider": "groq",
        "model": model,
        "reply": resp.choices[0].message.content or "",
        "input_tokens": resp.usage.prompt_tokens,
        "output_tokens": resp.usage.completion_tokens,
        "seconds": seconds,
        "input_price_per_m": float(os.environ["GROQ_INPUT_PRICE_PER_M"]),
        "output_price_per_m": float(os.environ["GROQ_OUTPUT_PRICE_PER_M"]),
    }

# Define a function to calculate the total cost of the API call based on the number of input and output tokens and their respective prices per million tokens.
def add_cost(r: dict) -> dict:
    r["cost_usd"] = (
        r["input_tokens"] * r["input_price_per_m"] / 1_000_000
        + r["output_tokens"] * r["output_price_per_m"] / 1_000_000
    )
    return r

# Define a function to print the results in a formatted table, including provider name, token usage, execution time, and cost calculations.
def print_table(results: list[dict]) -> None:
    headers = ["provider", "input tokens", "output tokens", "seconds", "cost (USD)"]
    # Create a list of rows containing the relevant information for each result, formatted as strings with appropriate precision for seconds and cost.
    rows = [ 
        [r["provider"], str(r["input_tokens"]), str(r["output_tokens"]),
         f"{r['seconds']:.2f}", f"{r['cost_usd']:.6f}"]
        for r in results
    ]

    # Calculate the maximum width for each column based on the header and row values, and print the table with appropriate formatting.
    widths = [max(len(h), *(len(row[i]) for row in rows)) for i, h in enumerate(headers)]
    line = "-+-".join("-" * w for w in widths)
    print(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print(line)

    # Print each row of the table, left-justified according to the calculated column widths.
    for row in rows:
        print(" | ".join(c.ljust(w) for c, w in zip(row, widths)))

# Define the main function to handle command line arguments, call the API functions, and print the results in a formatted table. It also saves the results to a JSON file for future reference.
def main() -> None:
    if len(sys.argv) < 2: #check if the user provided a prompt as a command line argument
        sys.exit('Usage: uv run tracker.py "your prompt"')
    prompt = sys.argv[1]

    results = [] #initialize an empty list to store the results from each provider
    for fn in (call_gemini, call_groq):
        try:
            results.append(add_cost(fn(prompt)))
        except Exception as e:  # keep going if one provider fails
            print(f"[{fn.__name__} failed] {e}", file=sys.stderr)

    # Error handling if both providers fail, exit the program with an error message.
    if not results:
        sys.exit("Both providers failed.")

    # Print the results for each provider, including provider name, model name, and reply text. Then print the formatted table of results and save the results to a JSON file for future reference.
    for r in results:
        print(f"\n=== {r['provider']} ({r['model']}) ===\n{r['reply']}")
    print()
    print_table(results)

    saved = [{k: v for k, v in r.items() if k != "seconds"} for r in results]
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(saved, f, indent=2, ensure_ascii=False)
    print("\nSaved results.json")

# Run the main function if the script is executed directly, allowing for command line usage and interaction with the API functions.
if __name__ == "__main__":
    main()
