import streamlit as st
import pandas as pd
import calendar
from datetime import date, timedelta
import plotly.express as px
import plotly.graph_objects as go

from src.auth import signup_user, login_user, logout_user
from src.database import create_user_client

from src.services.budget_service import (
    get_budgets,
    add_budget,
    update_budget,
    delete_budget,
    get_budget_status
)

from src.services.expense_service import (
    add_expense_with_prediction,
    get_expenses,
    update_expense,
    delete_expense
)

from src.services.overall_budget_service import (
    add_overall_budget,
    get_overall_budgets,
    update_overall_budget,
    delete_overall_budget
)


st.set_page_config(
    page_title="Verdant | Expense Tracker",
    layout="wide"
)

header_col1, header_col2 = st.columns([3, 1])

with header_col1:
    st.title("Verdant")
    st.caption("PERSONAL FINANCE MANAGEMENT")

with header_col2:
    st.markdown(" ")
    st.markdown(" ")
    st.markdown("**AI-POWERED FINANCE**")
    st.caption("Track • Manage • Grow")

st.divider()

# Check whether user is logged in
if "user" in st.session_state:

    user = st.session_state["user"]

    with st.sidebar:
        st.divider()

        if st.button("Log out", use_container_width=True):
            logout_user(st.session_state["user_client"])

            del st.session_state["user"]
            del st.session_state["user_client"]

            st.rerun()

    client = st.session_state["user_client"]
        # Fetch user's expenses from Supabase
    expenses = get_expenses(client, user.id)

    # Convert expenses into DataFrame
    df = pd.DataFrame(
        expenses,
        columns=[
            "id",
            "description",
            "amount",
            "category",
            "expense_date",
            "payment_method",
            "notes"
        ]
    )

        # Prepare data for dashboard
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount", "expense_date", "category"]
    )
    
    st.success("Login successful!")

    welcome_col1, welcome_col2 = st.columns([3, 1])

    with welcome_col1:
        st.subheader(
            f"Welcome back, {user.user_metadata.get('full_name', 'User')}!"
        )
        st.caption("Your financial dashboard is ready.")

    with welcome_col2:
        st.caption("YOUR FINANCES")
    st.markdown("**All in one place.**")


    # Dashboard Summary
    st.divider()
    st.subheader("Your Spending Overview")
    st.caption("A quick snapshot of your financial activity.")

    today = date.today()

    if not df.empty:

        total_expenses = df["amount"].sum()

        current_month_expenses = df[
            (df["expense_date"].dt.month == today.month) &
            (df["expense_date"].dt.year == today.year)
        ]

        monthly_spending = current_month_expenses["amount"].sum()

        transaction_count = len(df)

        category_totals = (
            df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        highest_category = category_totals.index[0]

    else:
        total_expenses = 0
        monthly_spending = 0
        transaction_count = 0
        highest_category = "No expenses yet"

    
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(
        4,
        gap="medium"
    )

    with metric_col1:
        with st.container(border=True):
            st.caption("TOTAL EXPENSES")
            st.markdown(
                "<h2 style='color:#263B2E; margin:0;'>"
                f"₹{total_expenses:,.2f}"
                "</h2>",
                unsafe_allow_html=True
            )
            st.caption("All recorded transactions")

    with metric_col2:
        with st.container(border=True):
            st.caption("THIS MONTH")
            st.markdown(
                "<h2 style='color:#527A60; margin:0;'>"
                f"₹{monthly_spending:,.2f}"
                "</h2>",
                unsafe_allow_html=True
            )
            st.caption("Current month spending")

    with metric_col3:
        with st.container(border=True):
            st.caption("TRANSACTIONS")
            st.markdown(
                "<h2 style='color:#263B2E; margin:0;'>"
                f"{transaction_count}"
                "</h2>",
                unsafe_allow_html=True
            )
            st.caption("Total transactions recorded")

    with metric_col4:
        with st.container(border=True):
            st.caption("TOP CATEGORY")
            st.markdown(
                "<h2 style='color:#527A60; margin:0;'>"
                f"{highest_category}"
                "</h2>",
                unsafe_allow_html=True
            )
            st.caption("Highest spending category")

    st.divider()



    
    # Spending Analytics
    chart_col1, chart_col2 = st.columns(2, gap="large")

    # Category-wise Donut Chart
    with chart_col1:

        st.subheader("Spending by Category")
        st.caption("Understand where your money goes.")

        if not df.empty:

            category_data = (
                df.groupby("category")["amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                hole=0.65,
                color_discrete_sequence=[
                    "#527A60",
                    "#8EAD96",
                    "#B7CDBB",
                    "#D5E3D7",
                    "#789B83",
                    "#365B43"
                ]
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                hole=0.65
            )

            fig.update_layout(
                height=340,
                showlegend=True,
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(t=25, b=20, l=10, r=10),
                legend=dict(
                    orientation="h",
                    y=-0.08,
                    x=0.5,
                    xanchor="center"
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Add your first expense to see category analytics.")

    # Monthly Spending Trend
    with chart_col2:

        st.subheader("Monthly Spending Trend")
        st.caption("Track how your expenses change over time.")

        if not df.empty:

            monthly_data = df.copy()

            monthly_data["month"] = (
                monthly_data["expense_date"].dt.to_period("M")
            )

            monthly_data = (
                monthly_data.groupby("month")["amount"]
                .sum()
                .reset_index()
            )

            monthly_data["month"] = (
                monthly_data["month"].astype(str)
            )

            fig = px.line(
                monthly_data,
                x="month",
                y="amount",
                markers=True,
                labels={
                    "month": "Month",
                    "amount": "Spending (₹)"
                }
            )

            fig.update_traces(
                line=dict(
                    color="#527A60",
                    width=3
                ),
                marker=dict(size=8),
                fill="tozeroy",
                fillcolor="rgba(82,122,96,0.10)"
            )

            fig.update_layout(
                height=340,
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(t=25, b=35, l=20, r=15),
                xaxis_title="Month",
                yaxis_title="Amount (₹)",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Add expenses to see your monthly spending trend.")

    st.divider()

    
    # Budget Planning
    st.subheader("Budget Planning")
    st.caption("Set spending limits and stay in control of your finances.")

    today = date.today()
    month_start = date(today.year, today.month, 1)

    budget_form_col1, budget_form_col2 = st.columns(2, gap="large")

    # Overall Monthly Budget
    with budget_form_col1:

        with st.container(border=True):

            st.markdown("#### Overall Monthly Budget")
            st.caption("Set one spending limit across all categories.")

            with st.form("overall_budget_form"):

                overall_limit = st.number_input(
                    "Total Monthly Budget (₹)",
                    min_value=1.0,
                    step=500.0,
                    key="overall_limit"
                )

                submit_overall_budget = st.form_submit_button(
                    "Save Overall Budget",
                    use_container_width=True
                )

            if submit_overall_budget:

                try:
                    existing_overall_budgets = get_overall_budgets(
                        client, user.id
                    )

                    already_exists = any(
                        pd.to_datetime(budget["month_start"]).date()
                        == month_start
                        for budget in existing_overall_budgets
                    )
                    
                    if already_exists:
                        current_budget = next(
                            budget for budget in existing_overall_budgets
                            if pd.to_datetime(budget["month_start"]).date()
                            == month_start
                        )

                        update_overall_budget(
                            client=client,
                            budget_id=current_budget["id"],
                            monthly_limit=overall_limit
                        )

                        st.success("Overall monthly budget updated!")
                        st.rerun()

                    else:
                        add_overall_budget(
                            client=client,
                            user_id=user.id,
                            monthly_limit=overall_limit,
                            month_start=month_start
                        )

                        st.success("Overall monthly budget saved!")
                        st.rerun()


                except Exception as e:
                    st.error(f"Unable to save budget: {e}")

    # Category-wise Monthly Budget
    with budget_form_col2:

        with st.container(border=True):

            st.markdown("#### Category-wise Budget")
            st.caption("Set separate spending limits for individual categories.")

            with st.form("budget_form"):

                budget_category = st.selectbox(
                    "Select Category",
                    [
                        "Bills",
                        "Entertainment",
                        "Food",
                        "Health",
                        "Shopping",
                        "Travel"
                    ]
                )

                monthly_limit = st.number_input(
                    "Monthly Budget Limit (₹)",
                    min_value=1.0,
                    step=100.0
                )

                submit_budget = st.form_submit_button(
                    "Save Category Budget",
                    use_container_width=True
                )

            if submit_budget:

                try:
                    existing_budgets = get_budgets(client, user.id)

                    duplicate_budget = any(
                        budget["category"] == budget_category
                        and pd.to_datetime(budget["month_start"]).date()
                        == month_start
                        for budget in existing_budgets
                    )

                    if duplicate_budget:
                        current_budget = next(
                            budget for budget in existing_budgets
                            if budget["category"] == budget_category
                            and pd.to_datetime(budget["month_start"]).date()
                            == month_start
                        )

                        update_budget(
                            client=client,
                            user_id=user.id,
                            budget_id=current_budget["id"],
                            updated_data={
                                "monthly_limit": monthly_limit
                            }
                        )

                        st.success(
                            f"Monthly budget updated for {budget_category}!"
                        )

                        st.rerun()

                    else:
                        add_budget(
                            client=client,
                            user_id=user.id,
                            category=budget_category,
                            monthly_limit=monthly_limit,
                            month_start=month_start
                        )

                        st.success(
                            f"Monthly budget saved for {budget_category}!"
                        )

                        st.rerun()

                except Exception as e:
                    st.error(f"Unable to save budget: {e}")

    st.divider()



    
    # Spending Breakdown
    chart_col3, chart_col4 = st.columns(2, gap="large")

    # Category-wise Spending
    with chart_col3:

        st.subheader("Category-wise Spending")
        st.caption("Compare expenses across different categories.")

        if not df.empty:

            category_bar_data = (
                df.groupby("category")["amount"]
                .sum()
                .reset_index()
                .sort_values("amount", ascending=True)
            )

            fig = px.bar(
                category_bar_data,
                x="amount",
                y="category",
                orientation="h",
                text="amount",
                labels={
                    "amount": "Spending (₹)",
                    "category": "Category"
                }
            )

            fig.update_traces(
                marker_color="#527A60",
                texttemplate="₹%{x:,.0f}",
                textposition="outside"
            )

            fig.update_layout(
                height=340,
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(t=25, b=20, l=10, r=50),
                xaxis_title="Amount (₹)",
                yaxis_title="",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Add expenses to see category-wise spending.")

    # Weekly Spending
    with chart_col4:

        st.subheader("Last 7 Days Spending")
        st.caption("Review your spending activity over the past week.")

        if not df.empty:

            today = pd.Timestamp(date.today())

            last_7_days = pd.date_range(
                end=today,
                periods=7,
                freq="D"
            )

            weekly_data = df.copy()

            weekly_data["day"] = (
                weekly_data["expense_date"].dt.normalize()
            )

            weekly_data = (
                weekly_data[
                    weekly_data["day"].isin(last_7_days)
                ]
                .groupby("day")["amount"]
                .sum()
                .reindex(last_7_days, fill_value=0)
                .reset_index()
            )

            weekly_data.columns = ["day", "amount"]

            fig = px.bar(
                weekly_data,
                x="day",
                y="amount",
                labels={
                    "day": "Date",
                    "amount": "Spending (₹)"
                }
            )

            fig.update_traces(
                marker_color="#8EAD96",
                texttemplate="₹%{y:,.0f}",
                textposition="outside"
            )

            fig.update_layout(
                height=340,
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(t=25, b=30, l=20, r=20),
                xaxis_title="Date",
                yaxis_title="Amount (₹)",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Add expenses to see weekly spending.")

    st.divider()


    
    # Budget Progress Overview
    st.subheader("Budget Progress")
    st.caption("Monitor your monthly budget and track how much you have spent.")

    progress_col1, progress_col2 = st.columns(2, gap="large")

    # Overall Monthly Budget
    with progress_col1:
        with st.container(border=True):

            st.markdown("#### Overall Monthly Budget")
            st.caption("Spending across all categories.")

            overall_budgets = get_overall_budgets(client, user.id)

            overall_today = date.today()
            overall_month_start = date(
                overall_today.year,
                overall_today.month,
                1
            )

            current_overall_budgets = [
                budget for budget in overall_budgets
                if pd.to_datetime(budget["month_start"]).date()
                == overall_month_start
            ]

            if current_overall_budgets:

                overall_total_budget = float(
                    current_overall_budgets[0]["monthly_limit"]
                )

                overall_month_df = df[
                    (df["expense_date"].dt.month == overall_today.month) &
                    (df["expense_date"].dt.year == overall_today.year)
                ]

                overall_total_spent = overall_month_df["amount"].sum()

                overall_remaining = max(
                    overall_total_budget - overall_total_spent,
                    0
                )

                overall_percentage = (
                    overall_total_spent / overall_total_budget * 100
                )

                metric_col1, metric_col2 = st.columns(2)

                with metric_col1:
                    st.metric(
                        "Monthly Budget",
                        f"₹{overall_total_budget:,.2f}"
                    )
                    st.metric(
                        "Total Spent",
                        f"₹{overall_total_spent:,.2f}"
                    )

                with metric_col2:
                    st.metric(
                        "Remaining",
                        f"₹{overall_remaining:,.2f}"
                    )
                    st.metric(
                        "Budget Used",
                        f"{overall_percentage:.1f}%"
                    )

                with st.popover("⋮"):
                    if st.button(
                        "Delete",
                        key="delete_overall_budget",
                        use_container_width=True
                    ):
                        try:
                            delete_overall_budget(
                                client,
                                current_overall_budgets[0]["id"]
                            )
                            st.success("Overall budget deleted successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Unable to delete budget: {e}")

                overall_fig = go.Figure(
                    data=[
                        go.Pie(
                            values=[
                                min(overall_total_spent, overall_total_budget),
                                overall_remaining
                            ],
                            labels=["Spent", "Remaining"],
                            hole=0.72,
                            marker=dict(
                                colors=["#527A60", "#E8F0EB"]
                            ),
                            textinfo="none",
                            showlegend=False
                        )
                    ]
                )

                overall_fig.update_layout(
                    height=260,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    annotations=[
                        dict(
                            text=f"{overall_percentage:.1f}%",
                            x=0.5,
                            y=0.5,
                            font=dict(size=23, color="#263B2E"),
                            showarrow=False
                        )
                    ],
                    margin=dict(t=5, b=5, l=5, r=5)
                )

                st.plotly_chart(
                    overall_fig,
                    use_container_width=True
                )

                if overall_percentage >= 100:
                    st.warning("You have exceeded your overall monthly budget!")
                elif overall_percentage >= 80:
                    st.warning("You have used 80% or more of your overall budget.")
                else:
                    st.success("You are within your overall monthly budget!")

            else:
                st.info("No overall budget set for this month.")

    # Category-wise Monthly Budget
    with progress_col2:
        with st.container(border=True):

            st.markdown("#### Category-wise Budget")
            st.caption("Spending across your budgeted categories.")

            budgets = get_budgets(client, user.id)

            today = date.today()
            current_month_start = date(today.year, today.month, 1)

            current_month_budgets = [
                budget for budget in budgets
                if pd.to_datetime(budget["month_start"]).date()
                == current_month_start
            ]

            if current_month_budgets:

                total_budget = sum(
                    float(budget["monthly_limit"])
                    for budget in current_month_budgets
                )

                budget_categories = [
                    budget["category"]
                    for budget in current_month_budgets
                ]

                current_month_df = df[
                    (df["expense_date"].dt.month == today.month) &
                    (df["expense_date"].dt.year == today.year) &
                    (df["category"].isin(budget_categories))
                ]

                total_spent = current_month_df["amount"].sum()

                remaining = max(total_budget - total_spent, 0)

                percentage = (
                    total_spent / total_budget * 100
                    if total_budget > 0 else 0
                )

                metric_col1, metric_col2 = st.columns(2)

                with metric_col1:
                    st.metric(
                        "Monthly Budget",
                        f"₹{total_budget:,.2f}"
                    )
                    st.metric(
                        "Total Spent",
                        f"₹{total_spent:,.2f}"
                    )

                with metric_col2:
                    st.metric(
                        "Remaining",
                        f"₹{remaining:,.2f}"
                    )
                    st.metric(
                        "Budget Used",
                        f"{percentage:.1f}%"
                    )

                
                st.caption("Manage your category-wise budgets")

                for budget in current_month_budgets:

                    budget_col1, budget_col2, budget_col3 = st.columns(
                        [3, 1.5, 0.5],
                        vertical_alignment="center"
                    )

                    with budget_col1:
                        st.markdown(f"**{budget['category']}**")

                    with budget_col2:
                        st.write(
                            f"₹{float(budget['monthly_limit']):,.2f}"
                        )

                    with budget_col3:
                        with st.popover("⋮"):

                            if st.button(
                                "Edit",
                                key=f"edit_budget_{budget['id']}",
                                use_container_width=True
                            ):
                                st.session_state["edit_budget_id"] = budget["id"]
                                st.rerun()

                            if st.button(
                                "Delete",
                                key=f"delete_budget_{budget['id']}",
                                use_container_width=True
                            ):
                                try:
                                    delete_budget(
                                        client,
                                        user.id,
                                        budget["id"]
                                    )

                                    st.success(
                                        f"{budget['category']} budget deleted!"
                                    )
                                    st.rerun()

                                except Exception as e:
                                    st.error(
                                        f"Unable to delete budget: {e}"
                                    )


                # Edit Category Budget Form
                if "edit_budget_id" in st.session_state:

                    selected_budget = next(
                        (
                            budget for budget in current_month_budgets
                            if budget["id"] == st.session_state["edit_budget_id"]
                        ),
                        None
                    )

                    if selected_budget:

                        st.markdown("#### Edit Category Budget")

                        with st.form("edit_category_budget_form"):

                            st.text_input(
                                "Category",
                                value=selected_budget["category"],
                                disabled=True
                            )

                            updated_limit = st.number_input(
                                "New Monthly Budget Limit (₹)",
                                min_value=1.0,
                                value=float(selected_budget["monthly_limit"]),
                                step=100.0
                            )

                            save_budget_changes = st.form_submit_button(
                                "Save Changes",
                                use_container_width=True
                            )

                            cancel_budget_edit = st.form_submit_button(
                                "Cancel",
                                use_container_width=True
                            )

                        if save_budget_changes:
                            try:
                                update_budget(
                                    client=client,
                                    user_id=user.id,
                                    budget_id=selected_budget["id"],
                                    updated_data={
                                        "monthly_limit": updated_limit
                                    }
                                )

                                del st.session_state["edit_budget_id"]
                                st.success("Category budget updated!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Unable to update budget: {e}")

                        if cancel_budget_edit:
                            del st.session_state["edit_budget_id"]
                            st.rerun()

                budget_fig = go.Figure(
                    data=[
                        go.Pie(
                            values=[
                                min(total_spent, total_budget),
                                remaining
                            ],
                            labels=["Spent", "Remaining"],
                            hole=0.72,
                            marker=dict(
                                colors=["#527A60", "#E8F0EB"]
                            ),
                            textinfo="none",
                            showlegend=False
                        )
                    ]
                )

                budget_fig.update_layout(
                    height=260,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    annotations=[
                        dict(
                            text=f"{percentage:.1f}%",
                            x=0.5,
                            y=0.5,
                            font=dict(size=23, color="#263B2E"),
                            showarrow=False
                        )
                    ],
                    margin=dict(t=5, b=5, l=5, r=5)
                )

                st.plotly_chart(
                    budget_fig,
                    use_container_width=True
                )

                if percentage >= 100:
                    st.warning("You have exceeded your category-wise budget!")
                elif percentage >= 80:
                    st.warning("You have used 80% or more of your category budget.")
                else:
                    st.success("You are within your category-wise budget!")

            else:
                st.info(
                    "No category-wise budget set for this month. "
                    "Create a category budget to see your progress."
                )

    st.divider()


    
    
    # Add Expense Form
    st.subheader("Add New Expense")
    st.caption("Enter your transaction details and let AI categorize your expense.")

    with st.container(border=True):

        expense_col1, expense_col2 = st.columns(2, gap="large")

        with expense_col1:

            description = st.text_input(
                "Expense Description",
                placeholder="e.g. Swiggy food order"
            )

            amount = st.number_input(
                "Total Amount (₹)",
                min_value=1.0,
                step=10.0
            )

            split_enabled = st.checkbox(
                "Split this expense",
                value=False
            )

            expense_share = amount
            split_type = "none"
            split_details = None

            if split_enabled:

                selected_split = st.radio(
                    "Choose Split Type",
                    ["Equal Split", "Custom Split"],
                    horizontal=True
                )

                total_amount = amount

                if selected_split == "Equal Split":

                    number_of_people = st.number_input(
                        "Total Number of People (Including You)",
                        min_value=2,
                        value=2,
                        step=1
                    )

                    expense_share = round(
                        total_amount / number_of_people,
                        2
                    )

                    split_type = "equal"

                    split_details = {
                        "number_of_people": int(number_of_people),
                        "your_share": expense_share,
                        "split_type": "equal"
                    }

                    st.info(
                        f"Your Share: ₹{expense_share:,.2f}"
                    )

                else:

                    expense_share = st.number_input(
                        "Enter Your Share (₹)",
                        min_value=0.01,
                        max_value=float(total_amount),
                        value=float(total_amount),
                        step=10.0
                    )

                    expense_share = round(expense_share, 2)

                    others_share = round(
                        total_amount - expense_share,
                        2
                    )

                    split_type = "custom"

                    split_details = {
                        "your_share": expense_share,
                        "others_share": others_share,
                        "split_type": "custom"
                    }

                    st.info(
                        f"Your Share: ₹{expense_share:,.2f}"
                    )

                    st.caption(
                        f"Others' Share: ₹{others_share:,.2f}"
                    )

            expense_date = st.date_input(
                "Expense Date",
                value=date.today()
            )

        with expense_col2:

            payment_method = st.selectbox(
                "Payment Method",
                ["Cash", "UPI", "Debit Card", "Credit Card", "Net Banking"]
            )

            notes = st.text_area(
                "Notes (Optional)",
                placeholder="Add any additional details...",
                height=155
            )

        st.divider()

        submit_expense = st.button(
            "Save Expense",
            use_container_width=True
        )

    if submit_expense:

        if not description.strip():
            st.warning("Please enter an expense description.")

        else:
            try:

                response, category = add_expense_with_prediction(
                    client=client,
                    user_id=user.id,
                    description=description,
                    amount=expense_share,
                    expense_date=expense_date,
                    payment_method=payment_method,
                    notes=notes if notes else None,
                    total_amount=amount if split_enabled else None,
                    split_type=split_type,
                    split_details=split_details
                )

                st.success(
                    f"Expense saved successfully! "
                    f"AI Predicted Category: {category}"
                )

                st.rerun()

            except Exception as e:
                st.error(f"Unable to save expense: {e}")

    
    # Expense History
    st.divider()
    st.subheader("Expense History")
    st.caption("View and manage your saved transactions.")

    expenses = get_expenses(client, user.id)

    if expenses:

        for expense in expenses:

            with st.container(border=True):

                col1, col2, col3 = st.columns(
                    [3, 1.5, 0.5],
                    vertical_alignment="center"
                )

                with col1:
                    st.markdown(f"**{expense['description']}**")

                    st.caption(
                        f"{expense['category']}  |  "
                        f"{pd.to_datetime(expense['expense_date']).strftime('%d %b %Y')}"
                    )

                    st.caption(
                        f"Payment: {expense['payment_method']}"
                    )

                with col2:

                    if expense.get("split_type") in ["equal", "custom"]:

                        st.caption("TOTAL BILL")

                        st.markdown(
                            f"₹{float(expense.get('total_amount') or 0):,.2f}"
                        )

                        st.caption("YOUR SHARE")

                        st.markdown(
                            f"**₹{float(expense['amount']):,.2f}**"
                        )

                    else:

                        st.markdown(
                            f"**₹{float(expense['amount']):,.2f}**"
                        )

                with col3:
                    with st.popover("⋮"):

                        if st.button(
                            "Edit",
                            key=f"edit_{expense['id']}",
                            use_container_width=True
                        ):
                            st.session_state["edit_expense_id"] = expense["id"]
                            st.rerun()

                        if st.button(
                            "Delete",
                            key=f"delete_{expense['id']}",
                            use_container_width=True
                        ):
                            try:
                                delete_expense(
                                    client,
                                    user.id,
                                    expense["id"]
                                )

                                st.success("Expense deleted successfully!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Delete failed: {e}")

    else:
        st.info("No expenses added yet.")


    # Edit Expense Form
    if "edit_expense_id" in st.session_state:

        selected_expense = next(
            (
                expense for expense in expenses
                if expense["id"] == st.session_state["edit_expense_id"]
            ),
            None
        )

        if selected_expense:

            st.divider()
            st.subheader("Edit Expense")

            with st.container(border=True):

                with st.form("edit_expense_form"):

                    updated_description = st.text_input(
                        "Expense Description",
                        value=selected_expense["description"]
                    )

                    
                    updated_split_type = selected_expense.get("split_type") or "none"

                    updated_split_enabled = st.checkbox(
                        "Split this expense",
                        value=updated_split_type in ["equal", "custom"],
                        key=f"edit_split_{selected_expense['id']}"
                    )

                    updated_total_amount = st.number_input(
                        "Total Amount (₹)",
                        min_value=1.0,
                        value=float(
                            selected_expense.get("total_amount")
                            or selected_expense["amount"]
                        ),
                        step=10.0
                    )

                    updated_amount = updated_total_amount
                    updated_split_details = None
                    updated_split_type = "none"

                    if updated_split_enabled:

                        split_options = ["Equal Split", "Custom Split"]

                        default_split_index = (
                            0 if selected_expense.get("split_type") == "equal"
                            else 1
                        )

                        selected_updated_split = st.radio(
                            "Choose Split Type",
                            split_options,
                            index=default_split_index,
                            horizontal=True,
                            key=f"edit_split_type_{selected_expense['id']}"
                        )

                        if selected_updated_split == "Equal Split":

                            updated_people = st.number_input(
                                "Total Number of People (Including You)",
                                min_value=2,
                                value=int(
                                    (selected_expense.get("split_details") or {}).get(
                                        "number_of_people", 2
                                    )
                                ),
                                step=1
                            )

                            updated_amount = round(
                                updated_total_amount / updated_people, 2
                            )

                            updated_split_type = "equal"

                            updated_split_details = {
                                "number_of_people": int(updated_people),
                                "your_share": updated_amount,
                                "split_type": "equal"
                            }

                        else:

                            previous_share = float(selected_expense["amount"])

                            updated_amount = st.number_input(
                                "Enter Your Share (₹)",
                                min_value=0.01,
                                max_value=float(updated_total_amount),
                                value=min(
                                    previous_share,
                                    float(updated_total_amount)
                                ),
                                step=10.0
                            )

                            updated_amount = round(updated_amount, 2)

                            updated_split_type = "custom"

                            updated_split_details = {
                                "your_share": updated_amount,
                                "others_share": round(
                                    updated_total_amount - updated_amount, 2
                                ),
                                "split_type": "custom"
                            }

                        st.info(f"Your Share: ₹{updated_amount:,.2f}")

                    updated_date = st.date_input(
                        "Expense Date",
                        value=pd.to_datetime(
                            selected_expense["expense_date"]
                        ).date()
                    )

                    updated_payment = st.selectbox(
                        "Payment Method",
                        ["Cash", "UPI", "Debit Card", "Credit Card", "Net Banking"],
                        index=[
                            "Cash", "UPI", "Debit Card",
                            "Credit Card", "Net Banking"
                        ].index(selected_expense["payment_method"])
                        if selected_expense["payment_method"] in [
                            "Cash", "UPI", "Debit Card",
                            "Credit Card", "Net Banking"
                        ] else 0
                    )

                    updated_notes = st.text_area(
                        "Notes",
                        value=selected_expense["notes"] or ""
                    )

                    save_changes = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True
                    )

                    cancel_edit = st.form_submit_button(
                        "Cancel",
                        use_container_width=True
                    )

                if save_changes:

                    if not updated_description.strip():
                        st.warning("Please enter an expense description.")

                    else:
                        try:
                            update_expense(
                                client=client,
                                user_id=user.id,
                                expense_id=selected_expense["id"],
                                updated_data={
                                    "description": updated_description,
                                    "amount": updated_amount,
                                    "category": selected_expense["category"],
                                    "expense_date": str(updated_date),
                                    "payment_method": updated_payment,
                                    "notes": updated_notes or None,
                                    "total_amount": updated_total_amount if updated_split_enabled else None,
                                    "split_type": updated_split_type,
                                    "split_details": updated_split_details
                                }
                            )

                            del st.session_state["edit_expense_id"]
                            st.success("Expense updated successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Update failed: {e}")

                if cancel_edit:
                    del st.session_state["edit_expense_id"]
                    st.rerun()

    st.stop()


# Login and Signup options
login_tab, signup_tab = st.tabs(["Login", "Create Account"])

# LOGIN FORM
with login_tab:
    st.subheader("Welcome Back!")

    with st.form("login_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_button:
        if not email or not password:
            st.warning("Please enter your email and password.")
        else:
            try:
                client = create_user_client()

                response = client.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                st.session_state["user_client"] = client
                st.session_state["user"] = response.user

                st.success("Login successful!")
                st.rerun()

            except Exception as e:
                st.error(f"Login failed: {e}")


# SIGNUP FORM
with signup_tab:
    st.subheader("Create Your Account")

    with st.form("signup_form"):
        full_name = st.text_input("Full Name")
        new_email = st.text_input("Email Address")
        new_password = st.text_input(
            "Create Password",
            type="password"
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        signup_button = st.form_submit_button(
            "Create Account",
            use_container_width=True
        )

    if signup_button:
        if not full_name or not new_email or not new_password:
            st.warning("Please fill in all required fields.")

        elif new_password != confirm_password:
            st.error("Passwords do not match.")

        elif len(new_password) < 6:
            st.warning("Password must contain at least 6 characters.")

        else:
            try:
                response = signup_user(
                    new_email,
                    new_password,
                    full_name
                )

                st.success(
                    "Account created! Please check your email "
                    "for verification before logging in."
                )

            except Exception as e:
                st.error(f"Signup failed: {e}")

