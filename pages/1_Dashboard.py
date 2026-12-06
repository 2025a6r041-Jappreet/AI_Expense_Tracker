
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from src.services.income_service import get_income
from src.services.expense_service import get_expenses

st.set_page_config(
    page_title="Dashboard | Verdant",
    layout="wide"
)

# Login check
if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

# Page heading
st.title("Financial Overview")
st.caption("A complete overview of your personal finances.")

st.divider()

# Fetch data
try:
    incomes = get_income(client, user.id)
    expenses = get_expenses(client, user.id)

    income_df = pd.DataFrame(incomes or [])
    expense_df = pd.DataFrame(expenses or [])

    total_income = (
        income_df["amount"].astype(float).sum()
        if not income_df.empty else 0
    )

    total_expenses = (
        expense_df["amount"].astype(float).sum()
        if not expense_df.empty else 0
    )

    balance = total_income - total_expenses

    total_transactions = len(incomes or []) + len(expenses or [])

    savings_rate = (
        (balance / total_income) * 100
        if total_income > 0 else 0
    )

    # Summary cards
    st.subheader("Financial Summary")

    col1, col2, col3, col4 = st.columns(4)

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
            st.caption("Available Balance")

            balance_color = "#527A60" if balance >= 0 else "#DC5555"

            st.markdown(
                f"""
                <h3 style="color:{balance_color}; margin:0;">
                    ₹{balance:,.2f}
                </h3>
                """,
                unsafe_allow_html=True
            )

    with col4:
        with st.container(border=True):
            st.caption("Savings Rate")

            savings_text = (
                f"{savings_rate:.1f}%"
                if total_income > 0 else "N/A"
            )

            st.subheader(savings_text)


    st.caption(f"Total Transactions: {total_transactions}")

    st.divider()

    # Prepare transaction data
    if not income_df.empty:
        income_df["Date"] = pd.to_datetime(
            income_df["income_date"], errors="coerce"
        )
        income_df["Type"] = "Income"

    if not expense_df.empty:
        expense_df["Date"] = pd.to_datetime(
            expense_df["expense_date"], errors="coerce"
        )
        expense_df["Type"] = "Expense"

    
    # Monthly Income vs Expense and Category Spending
    chart_col1, chart_col2 = st.columns(2, gap="large")

    with chart_col1:

        st.subheader("Monthly Income vs Expenses")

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
            monthly_df = pd.concat(monthly_data, axis=1).fillna(0)
            monthly_df = monthly_df.sort_index().tail(6)
            monthly_df.index.name = "Month"

            chart_df = monthly_df.reset_index().melt(
                id_vars="Month",
                var_name="Type",
                value_name="Amount"
            )

            fig = px.bar(
                chart_df,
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
                yaxis_title="Amount (₹)",
                xaxis_title="",
                legend_title="",
                margin=dict(t=25, b=20)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Add income or expenses to view monthly chart.")

    with chart_col2:

        st.subheader("Category-wise Spending")

        if not expense_df.empty:

            category_data = (
                expense_df.groupby("category")["amount"]
                .sum()
                .reset_index()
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
                margin=dict(t=20, b=20),
                legend_title=""
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No expense records available yet.")

    st.divider()

    
    # Recent Transactions
    st.subheader("Recent Transactions")
    st.caption("Your latest income and expenses.")

    transaction_frames = []

    if not income_df.empty:
        temp = income_df.copy()
        temp["Description"] = temp["description"]
        temp["Category"] = temp["category"]
        temp["Amount"] = temp["amount"].astype(float)
        temp["Transaction Type"] = "Income"

        transaction_frames.append(
            temp[["Date", "Description", "Category", "Amount", "Transaction Type"]]
        )

    if not expense_df.empty:
        temp = expense_df.copy()
        temp["Description"] = temp["description"]
        temp["Category"] = temp["category"]
        temp["Amount"] = temp["amount"].astype(float)
        temp["Transaction Type"] = "Expense"

        transaction_frames.append(
            temp[["Date", "Description", "Category", "Amount", "Transaction Type"]]
        )

    if transaction_frames:

        recent_df = pd.concat(transaction_frames, ignore_index=True)
        recent_df = recent_df.dropna(subset=["Date"])
        recent_df = recent_df.sort_values(
            "Date", ascending=False
        ).head(10)

        for _, transaction in recent_df.iterrows():

            with st.container(border=True):

                col1, col2, col3 = st.columns([3, 2, 2])

                with col1:
                    st.markdown(
                        f"**{transaction['Description']}**"
                    )
                    st.caption(transaction["Category"])

                with col2:
                    st.caption("Transaction Date")
                    st.write(
                        transaction["Date"].strftime("%d %b %Y")
                    )

                with col3:
                    if transaction["Transaction Type"] == "Income":
                        st.markdown(
                            f"<h4 style='color:#527A60; text-align:right;'>+ ₹{transaction['Amount']:,.2f}</h4>",
                            unsafe_allow_html=True
                        )
                        st.caption("Income")

                    else:
                        st.markdown(
                            f"<h4 style='color:#DC5555; text-align:right;'>− ₹{transaction['Amount']:,.2f}</h4>",
                            unsafe_allow_html=True
                        )
                        st.caption("Expense")

    else:
        st.info("No transactions found. Start by adding income or expenses.")

except Exception as e:
    st.error(f"Unable to load dashboard: {e}")
