"""
report_generator.py

Reads raw business data (e.g. daily/weekly sales exports) and uses a
Generative AI model to turn it into a short, human-readable report.

This module is intentionally decoupled from Telegram: bot.py calls
`generate_report()` and just forwards the text. That keeps the "skill"
logic testable and reusable outside of the chat interface.
"""

import os
import pandas as pd
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

REPORT_PROMPT = """You are a business reporting assistant.
Summarize the sales data below into a short report for a manager who has
30 seconds to read it. Include:
1. Total revenue and units sold
2. The best- and worst-performing product
3. One notable trend or anomaly, if any
4. One actionable recommendation

Keep it under 120 words. Use plain language, not raw numbers dumps.

Data (CSV):
{data}
"""


def load_data(path: str) -> pd.DataFrame:
    """Load a sales CSV into a DataFrame. Raises if the file is missing."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"No data file found at {path}")
    return pd.read_csv(path)


def summarize_dataframe(df: pd.DataFrame) -> str:
    """Compute quick stats so the LLM has grounded numbers to reason over."""
    total_revenue = (df["unit_price"] * df["units_sold"]).sum()
    total_units = df["units_sold"].sum()
    by_product = (
        df.groupby("product")["units_sold"].sum().sort_values(ascending=False)
    )
    best = by_product.index[0]
    worst = by_product.index[-1]

    return (
        f"total_revenue={total_revenue:.2f}, total_units={total_units}, "
        f"best_product={best} ({by_product.iloc[0]} units), "
        f"worst_product={worst} ({by_product.iloc[-1]} units)\n\n"
        f"{df.to_csv(index=False)}"
    )


def generate_report(data_path: str = "data/sample_sales.csv", model: str = "gpt-4o-mini") -> str:
    """
    Full pipeline: load data -> compute stats -> ask the LLM to write the
    report a manager would actually want to read.
    """
    df = load_data(data_path)
    grounded_summary = summarize_dataframe(df)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": REPORT_PROMPT.format(data=grounded_summary)},
        ],
        temperature=0.4,
    )
    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    # Quick manual test: `python report_generator.py`
    print(generate_report())
