# PDF report generator using fpdf2

from io import BytesIO
from fpdf import FPDF


class FinzyPDF(FPDF):

    def header(self):
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(99, 102, 241)  # Primary indigo
        self.cell(0, 12, "Finzy", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(107, 114, 128)
        self.cell(0, 6, "Personal Finance Report", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        # Divider line
        self.set_draw_color(229, 231, 235)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(156, 163, 175)
        self.cell(0, 10, f"Finzy Report  |  Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(17, 24, 39)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def summary_row(self, label, value, color=None):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(107, 114, 128)
        self.cell(80, 8, label)
        self.set_font("Helvetica", "B", 10)
        if color:
            self.set_text_color(*color)
        else:
            self.set_text_color(17, 24, 39)
        self.cell(0, 8, value, new_x="LMARGIN", new_y="NEXT")

    def table_header(self, columns, widths):
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(243, 244, 246)
        self.set_text_color(55, 65, 81)
        for i, col in enumerate(columns):
            align = "R" if i == len(columns) - 1 else "L"
            self.cell(widths[i], 8, col, border=0, fill=True, align=align)
        self.ln()

    def table_row(self, values, widths):
        self.set_font("Helvetica", "", 9)
        self.set_text_color(75, 85, 99)
        for i, val in enumerate(values):
            align = "R" if i == len(values) - 1 else "L"
            self.cell(widths[i], 7, str(val), border=0, align=align)
        self.ln()


def generate_report_pdf(report_data, from_date, to_date, username):
    # creates the PDF with all report sections
    pdf = FinzyPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ── Report Info ──
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 6, f"User: {username}   |   Period: {from_date} to {to_date}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # ══════════════════════════════════════
    #  SECTION 1: FINANCIAL SUMMARY
    # ══════════════════════════════════════
    pdf.section_title("Financial Summary")

    pdf.summary_row("Total Income", f"Rs. {report_data['total_income']:,.2f}", (16, 185, 129))
    pdf.summary_row("Total Expense", f"Rs. {report_data['total_expense']:,.2f}", (239, 68, 68))

    savings_color = (16, 185, 129) if report_data["net_savings"] >= 0 else (239, 68, 68)
    pdf.summary_row("Net Savings", f"Rs. {report_data['net_savings']:,.2f}", savings_color)

    pdf.summary_row("Avg Daily Expense", f"Rs. {report_data['avg_daily_expense']:,.2f}")

    rate = report_data.get("savings_rate", 0)
    rate_color = (16, 185, 129) if rate >= 0 else (239, 68, 68)
    pdf.summary_row("Savings Rate", f"{rate}%", rate_color)

    pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 2: EXPENSE BY CATEGORY
    # ══════════════════════════════════════
    if report_data.get("category_amounts"):
        pdf.section_title("Expense by Category")

        col_widths = [80, 50, 50]
        pdf.table_header(["Category", "Percentage", "Amount"], col_widths)

        for cat, amt in report_data["category_amounts"].items():
            pct = report_data["category_percentages"].get(cat, 0)
            pdf.table_row(
                [cat or "Uncategorized", f"{pct}%", f"Rs. {amt:,.2f}"],
                col_widths
            )

        pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 3: INCOME BY CATEGORY
    # ══════════════════════════════════════
    if report_data.get("income_category_amounts"):
        pdf.section_title("Income by Category")

        col_widths = [80, 50, 50]
        pdf.table_header(["Category", "Percentage", "Amount"], col_widths)

        for cat, amt in report_data["income_category_amounts"].items():
            pct = report_data["income_category_percentages"].get(cat, 0)
            pdf.table_row(
                [cat, f"{pct}%", f"Rs. {amt:,.2f}"],
                col_widths
            )

        pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 4: TOP SPENDING CATEGORIES
    # ══════════════════════════════════════
    if report_data.get("top_categories"):
        pdf.section_title("Top Spending Categories")

        col_widths = [20, 80, 80]
        pdf.table_header(["#", "Category", "Amount"], col_widths)

        for i, cat in enumerate(report_data["top_categories"], 1):
            pdf.table_row(
                [str(i), cat["category"] or "Uncategorized", f"Rs. {cat['total']:,.2f}"],
                col_widths
            )

        pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 5: DAILY LIMIT ANALYSIS
    # ══════════════════════════════════════
    pdf.section_title("Daily Limit Analysis")

    pdf.summary_row("Days Analyzed", str(report_data.get("days_analyzed", 0)))
    pdf.summary_row("Limit Crossed", str(report_data.get("days_crossed", 0)), (239, 68, 68))
    pdf.summary_row("Safe Days", str(report_data.get("safe_days", 0)), (16, 185, 129))
    pdf.summary_row("Max Overspend", f"Rs. {report_data.get('max_overspend', 0):,.2f}")

    pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 6: FIXED VS DAILY
    # ══════════════════════════════════════
    fixed_vs_daily = report_data.get("fixed_vs_daily", {})
    if fixed_vs_daily:
        pdf.section_title("Fixed vs Daily Expense Split")

        for exp_type, amount in fixed_vs_daily.items():
            label = exp_type if exp_type else "Unknown"
            pdf.summary_row(label, f"Rs. {amount:,.2f}")

        pdf.ln(8)

    # ══════════════════════════════════════
    #  SECTION 7: DAILY TREND
    # ══════════════════════════════════════
    trend = report_data.get("daily_expense_trend", [])
    if trend:
        pdf.section_title("Daily Expense Trend")

        col_widths = [90, 90]
        pdf.table_header(["Date", "Amount"], col_widths)

        for entry in trend:
            pdf.table_row(
                [entry["date"], f"Rs. {entry['amount']:,.2f}"],
                col_widths
            )

    # ── Output ──
    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer.getvalue()
