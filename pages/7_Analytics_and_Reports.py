
import streamlit as st
import pandas as pd
import plotly.express as px

from src.services.income_service import get_income
from src.services.expense_service import get_expenses

st.set_page_config(
    page_title="Analytics & Reports | Verdant",
    layout="wide"
)

# Login check
if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.title("Analytics & Reports")
st.caption("Understand your financial habits through detailed reports.")

st.divider()

try:
    incomes = get_income(client, user.id)
    expenses = get_expenses(client, user.id)

    income_df = pd.DataFrame(incomes or [])
    expense_df = pd.DataFrame(expenses or [])

    # Prepare dates and amounts
    if not income_df.empty:
        income_df["amount"] = income_df["amount"].astype(float)
        income_df["Date"] = pd.to_datetime(
            income_df["income_date"], errors="coerce"
        )

    if not expense_df.empty:
        expense_df["amount"] = expense_df["amount"].astype(float)
        expense_df["Date"] = pd.to_datetime(
            expense_df["expense_date"], errors="coerce"
        )

    total_income = (
        income_df["amount"].sum() if not income_df.empty else 0
    )

    total_expenses = (
        expense_df["amount"].sum() if not expense_df.empty else 0
    )

    balance = total_income - total_expenses

    # Financial summary
    st.subheader("Financial Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.caption("Total Income")
            st.subheader(f"₹{total_income:,.2f}")

    with col2:
        with st.container(border=True):
            st.caption("Total Expenses")
            st.subheader(f"₹{total_expenses:,.2f}")

    with col3:
        with st.container(border=True):
            st.caption("Net Balance")
            st.subheader(f"₹{balance:,.2f}")

    st.divider()

    # Monthly comparison
    st.subheader("Monthly Financial Comparison")

    monthly_data = []

    if not income_df.empty:
        temp = income_df.dropna(subset=["Date"]).copy()
        temp["Month"] = temp["Date"].dt.to_period("M").astype(str)

        monthly_data.append(
            temp.groupby("Month")["amount"].sum().rename("Income")
        )

    if not expense_df.empty:
        temp = expense_df.dropna(subset=["Date"]).copy()
        temp["Month"] = temp["Date"].dt.to_period("M").astype(str)

        monthly_data.append(
            temp.groupby("Month")["amount"].sum().rename("Expenses")
        )

    if monthly_data:

        monthly_df = pd.concat(
            monthly_data, axis=1
        ).fillna(0)

        monthly_df = monthly_df.sort_index()

        monthly_df.index.name = "Month"

        chart_data = monthly_df.reset_index().melt(
            id_vars="Month",
            var_name="Type",
            value_name="Amount"
        )

        fig = px.bar(
            chart_data,
            x="Month",
            y="Amount",
            color="Type",
            barmode="group",
            color_discrete_map={
                "Income": "#527A60",
                "Expenses": "#A8C3AD"
            }
        )

        fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            legend_title=""
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Add transactions to view monthly comparison.")

    st.divider()

    # Category analysis
    chart_col1, chart_col2 = st.columns(2, gap="large")

    with chart_col1:

        st.subheader("Expense Category Analysis")

        if not expense_df.empty:

            category_data = (
                expense_df.groupby("category")["amount"]
                .sum()
                .reset_index()
                .sort_values("amount", ascending=False)
            )

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                hole=0.55,
                color_discrete_sequence=[
                    "#527A60",
                    "#A8C3AD",
                    "#789681",
                    "#C5D5C6",
                    "#263B2E",
                    "#DCE7DC"
                ]
            )

            fig.update_layout(
                paper_bgcolor="white",
                legend_title=""
            )

            st.plotly_chart(fig, use_container_width=True)

            highest_category = category_data.iloc[0]

            st.metric(
                "Highest Spending Category",
                highest_category["category"],
                f"₹{highest_category['amount']:,.2f}"
            )

        else:
            st.info("No expense data available.")

    with chart_col2:

        st.subheader("Income Source Analysis")

        if not income_df.empty:

            income_category = (
                income_df.groupby("category")["amount"]
                .sum()
                .reset_index()
                .sort_values("amount", ascending=False)
            )

            fig = px.bar(
                income_category,
                x="category",
                y="amount",
                color_discrete_sequence=["#527A60"]
            )

            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                xaxis_title="Income Source",
                yaxis_title="Amount (₹)"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No income data available.")

    st.divider()

    # Detailed transaction report
    st.subheader("Detailed Transaction Report")

    report_frames = []

    if not income_df.empty:
        temp = income_df.copy()
        temp["Description"] = temp["description"]
        temp["Category"] = temp["category"]
        temp["Amount"] = temp["amount"]
        temp["Type"] = "Income"

        report_frames.append(
            temp[["Date", "Description", "Category", "Amount", "Type"]]
        )

    if not expense_df.empty:
        temp = expense_df.copy()
        temp["Description"] = temp["description"]
        temp["Category"] = temp["category"]
        temp["Amount"] = temp["amount"]
        temp["Type"] = "Expense"

        report_frames.append(
            temp[["Date", "Description", "Category", "Amount", "Type"]]
        )

    if report_frames:

        report_df = pd.concat(
            report_frames, ignore_index=True
        )

        report_df = report_df.dropna(subset=["Date"])
        report_df = report_df.sort_values(
            "Date", ascending=False
        )

        report_df["Date"] = report_df["Date"].dt.strftime(
            "%d %b %Y"
        )

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Financial Report (CSV)",
            data=report_df.to_csv(index=False).encode("utf-8"),
            file_name="verdant_financial_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("No transactions available for the report.")

except Exception as e:
    st.error(f"Unable to generate analytics: {e}")

