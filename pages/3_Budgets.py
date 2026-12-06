import streamlit as st
from datetime import date

from src.services.budget_service import (
    add_budget,
    get_budgets,
    update_budget,
    delete_budget,
    get_category_spending,
    get_budget_status
)

st.set_page_config(
    page_title="Budgets | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("🎯 Budget Management")
st.write("Set and manage your monthly spending limits.")

# Check login
if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()

st.subheader("Set Monthly Budget")

with st.form("add_budget_form"):

    category = st.selectbox(
        "Expense Category",
        [
            "Food",
            "Shopping",
            "Travel",
            "Entertainment",
            "Bills",
            "Education",
            "Other"
        ]
    )

    monthly_limit = st.number_input(
        "Monthly Budget (₹)",
        min_value=0.0,
        step=100.0
    )

    month_start = st.date_input(
        "Select Month",
        value=date.today().replace(day=1)
    )

    submit = st.form_submit_button(
        "Save Budget",
        use_container_width=True
    )

if submit:

    if monthly_limit <= 0:
        st.warning("Budget must be greater than zero.")

    elif month_start.day != 1:
        st.warning("Please select the first day of the month.")

    else:
        try:
            add_budget(
                client=client,
                user_id=user.id,
                category=category,
                monthly_limit=monthly_limit,
                month_start=month_start
            )

            st.success("Monthly budget saved successfully! 🌿")

        except Exception as e:
            st.error(f"Unable to save budget: {e}")

st.divider()

st.subheader("Your Saved Budgets")

try:
    budgets = get_budgets(
        client=client,
        user_id=user.id
    )

    if budgets:

        for budget in budgets:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**{budget['category']}**")
                    st.caption(
                        f"Month: {budget['month_start']}"
                    )

                with col2:
                    st.metric(
                        "Monthly Limit",
                        f"₹{float(budget['monthly_limit']):,.2f}"
                    )
                # Calculate actual monthly spending
                budget_month = date.fromisoformat(
                    budget["month_start"]
                )

                next_month = date(
                    budget_month.year + (budget_month.month == 12),
                    budget_month.month % 12 + 1,
                    1
                )

                total_spending = get_category_spending(
                    client,
                    user.id,
                    budget["category"],
                    budget_month,
                    next_month
                )

                monthly_limit = float(budget["monthly_limit"])

                budget_status = get_budget_status(
                    monthly_limit,
                    total_spending
                )

                st.write("**Monthly Spending Progress**")

                st.progress(
                    min(budget_status["percentage"] / 100, 1.0)
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Spent",
                        f"₹{total_spending:,.2f}"
                    )

                with col2:
                    st.metric(
                        "Remaining",
                        f"₹{budget_status['remaining']:,.2f}"
                    )

                if budget_status["status"] == "exceeded":
                    st.error(budget_status["message"])

                elif budget_status["status"] == "warning":
                    st.warning(budget_status["message"])

                else:
                    st.success(budget_status["message"])

                st.caption(
                    f"Budget used: {budget_status['percentage']:.1f}%"
                )

                with st.expander("Edit or Delete Budget"):

                    with st.form(f"edit_budget_{budget['id']}"):

                        new_limit = st.number_input(
                            "Monthly Budget (₹)",
                            min_value=0.01,
                            value=float(budget["monthly_limit"]),
                            step=100.0,
                            key=f"budget_limit_{budget['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Update Budget"
                        )

                    if update_button:
                        try:
                            update_budget(
                                client,
                                user.id,
                                budget["id"],
                                {
                                    "monthly_limit": new_limit
                                }
                            )

                            st.success("Budget updated successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Update failed: {e}")

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this budget",
                        key=f"confirm_budget_{budget['id']}"
                    )

                    if st.button(
                        "Delete Budget",
                        key=f"delete_budget_{budget['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            delete_budget(
                                client,
                                user.id,
                                budget["id"]
                            )

                            st.success("Budget deleted successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Delete failed: {e}")

    else:
        st.info("No budgets found. Set your first monthly budget!")

except Exception as e:
    st.error(f"Unable to load budgets: {e}")