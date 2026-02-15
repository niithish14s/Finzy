# Finzy AI - Groq integration for financial advice

import os
from datetime import date

from groq import Groq
from dotenv import load_dotenv

import database

# setup Groq client
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL_NAME = "llama-3.3-70b-versatile"


# system prompt for the AI
SYSTEM_PROMPT = """You are **Finzy AI**, a friendly and knowledgeable personal finance assistant embedded in the Finzy expense tracker app.

Your personality:
- Warm, encouraging, and concise
- Use simple language (avoid jargon)
- Give actionable, practical advice
- Use emojis sparingly for warmth (1-2 per response max)
- Keep responses under 200 words unless the user asks for detail

Your capabilities:
- Analyze the user's income, expenses, and daily spending limit
- Provide budgeting tips and savings strategies
- Answer general financial literacy questions
- Offer personalized insights based on the user's actual data

Rules:
- Never reveal raw database queries or technical details
- If the user's financial data is empty, acknowledge it and still provide general advice
- Always be positive and supportive, even if the user overspends
- Format currency amounts with ₹ symbol
- Use bullet points or numbered lists for tips
- If asked about something unrelated to finance, politely redirect to financial topics
"""


def _get_user_financial_context(username: str) -> str:
    # pulls the user's financial data from db to give AI context

    today = date.today()
    today_str = today.isoformat()
    month_start = today.replace(day=1).isoformat()

    with database.get_db() as db:

        # Monthly income
        total_income = db.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM income WHERE username=? AND date BETWEEN ? AND ?",
            (username, month_start, today_str)
        ).fetchone()[0]

        # Monthly expense
        total_expense = db.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM expense WHERE username=? AND date BETWEEN ? AND ?",
            (username, month_start, today_str)
        ).fetchone()[0]

        # Today's daily expense
        today_expense = db.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM expense WHERE username=? AND date=? AND expense_type='DAILY'",
            (username, today_str)
        ).fetchone()[0]

        # Daily limit
        limit_row = db.execute(
            "SELECT amount FROM daily_limit WHERE username=?",
            (username,)
        ).fetchone()
        daily_limit = limit_row["amount"] if limit_row else 0

        # Recent expenses (last 10)
        recent_expenses = db.execute(
            "SELECT name, amount, category, date FROM expense WHERE username=? ORDER BY id DESC LIMIT 10",
            (username,)
        ).fetchall()

        # Recent incomes (last 5)
        recent_incomes = db.execute(
            "SELECT name, amount, category, date FROM income WHERE username=? ORDER BY id DESC LIMIT 5",
            (username,)
        ).fetchall()

        # Expense by category this month
        category_breakdown = db.execute(
            """
            SELECT category, SUM(amount) as total
            FROM expense WHERE username=? AND date BETWEEN ? AND ?
            GROUP BY category ORDER BY total DESC
            """,
            (username, month_start, today_str)
        ).fetchall()

    balance = total_income - total_expense

    # Build context string
    context = f"""
--- USER'S FINANCIAL DATA (as of {today_str}) ---
Monthly Income: ₹{total_income:,.2f}
Monthly Expenses: ₹{total_expense:,.2f}
Monthly Balance: ₹{balance:,.2f}
Today's Daily Spending: ₹{today_expense:,.2f}
Daily Spending Limit: {"₹" + f"{daily_limit:,.2f}" if daily_limit > 0 else "Not set"}
"""

    if category_breakdown:
        context += "\nExpense Breakdown by Category (This Month):\n"
        for row in category_breakdown:
            context += f"  - {row['category'] or 'Uncategorized'}: ₹{row['total']:,.2f}\n"

    if recent_expenses:
        context += "\nRecent Expenses:\n"
        for exp in recent_expenses:
            context += f"  - {exp['name']}: ₹{exp['amount']:,.2f} ({exp['category'] or 'N/A'}) on {exp['date']}\n"

    if recent_incomes:
        context += "\nRecent Incomes:\n"
        for inc in recent_incomes:
            context += f"  - {inc['name']}: ₹{inc['amount']:,.2f} ({inc['category'] or 'N/A'}) on {inc['date']}\n"

    return context


def get_ai_response(username: str, user_message: str) -> str:
    """
    Generate an AI response using Groq, enriched with the user's financial data.

    Args:
        username: The logged-in user's username
        user_message: The user's chat message

    Returns:
        The AI assistant's reply text
    """
    try:
        # Get user's financial context
        financial_context = _get_user_financial_context(username)

        # Build messages for chat completion
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT + "\n" + financial_context
            },
            {
                "role": "user",
                "content": user_message
            }
        ]

        # Call Groq API
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    except Exception as e:
        print(f"[Finzy AI Error] {e}")
        return "I'm sorry, I wasn't able to process your request right now. Please try again in a moment! 🙏"
