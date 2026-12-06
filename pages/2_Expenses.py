
import streamlit as st
from datetime import date
from src.services.expense_service import (
    add_expense,
    get_expenses,
    update_expense,
    delete_expense
)

st.set_page_config(
    page_title="Expenses | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("💸 Expense Management")
st.write("Add and manage your daily expenses.")

# Check login
if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()

st.subheader("Add New Expense")

with st.form("add_expense_form"):

    description = st.text_input("Expense Description")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    category = st.selectbox(
        "Category",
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

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    payment_method = st.selectbox(
        "Payment Method",
        [
            "Cash",
            "UPI",
            "Debit Card",
            "Credit Card",
            "Net Banking"
        ]
    )

    notes = st.text_area("Additional Notes (Optional)")

    submit = st.form_submit_button(
        "Save Expense",
        use_container_width=True
    )

if submit:

    if not description.strip():
        st.warning("Please enter an expense description.")

    elif amount <= 0:
        st.warning("Amount must be greater than zero.")

    else:
        try:
            add_expense(
                client=client,
                user_id=user.id,
                description=description.strip(),
                amount=amount,
                category=category,
                expense_date=expense_date,
                payment_method=payment_method,
                notes=notes.strip() or None
            )

            st.success("Expense saved successfully! 🌿")

        except Exception as e:
            st.error(f"Unable to save expense: {e}")



from src.services.expense_service import get_expenses

st.divider()


st.subheader("Your Expense History")

try:
    expenses = get_expenses(
        client=client,
        user_id=user.id
    )

    if expenses:

        # Search by description
        search_query = st.text_input(
            "🔍 Search Expenses",
            placeholder="Search by description..."
        )

        # Filter by category
        categories = ["All"] + sorted(
            set(expense["category"] for expense in expenses)
        )

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

        # Filter by payment method
        payment_methods = ["All"] + sorted(
            set(expense["payment_method"] for expense in expenses)
        )

        selected_payment = st.selectbox(
            "Filter by Payment Method",
            payment_methods
        )

        # Apply filters
        filtered_expenses = expenses

        if search_query:
            filtered_expenses = [
                expense for expense in filtered_expenses
                if search_query.lower() in expense["description"].lower()
            ]

        if selected_category != "All":
            filtered_expenses = [
                expense for expense in filtered_expenses
                if expense["category"] == selected_category
            ]

        if selected_payment != "All":
            filtered_expenses = [
                expense for expense in filtered_expenses
                if expense["payment_method"] == selected_payment
            ]

        st.write(f"Showing {len(filtered_expenses)} expenses")

        # Expense Summary
        total_expense = sum(
            float(expense["amount"])
            for expense in filtered_expenses
        )

        st.divider()
        st.subheader("Expense Summary")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total Expenses",
                f"₹{total_expense:,.2f}"
            )

        with col2:
            st.metric(
                "Number of Records",
                len(filtered_expenses)
            )

        st.divider()

        for expense in filtered_expenses:
            if expenses:
                st.write(f"Total Records: {len(expenses)}")

        for expense in expenses:
            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**{expense['description']}**")
                    st.caption(
                        f"{expense['category']} | "
                        f"{expense['expense_date']} | "
                        f"{expense['payment_method']}"
                    )

                with col2:
                    st.write(f"### ₹{expense['amount']}")

                if expense.get("notes"):
                    st.caption(f"Notes: {expense['notes']}")

                with st.expander("Edit or Delete Expense"):

                    with st.form(f"edit_{expense['id']}"):

                        new_description = st.text_input(
                            "Description",
                            value=expense["description"]
                        )

                        new_amount = st.number_input(
                            "Amount",
                            min_value=0.01,
                            value=float(expense["amount"]),
                            step=10.0,
                            key=f"amount_{expense['id']}"
                        )

                        new_category = st.selectbox(
                            "Category",
                            [
                                "Food",
                                "Shopping",
                                "Travel",
                                "Entertainment",
                                "Bills",
                                "Education",
                                "Other"
                            ],
                            index=[
                                "Food",
                                "Shopping",
                                "Travel",
                                "Entertainment",
                                "Bills",
                                "Education",
                                "Other"
                            ].index(expense["category"])
                            if expense["category"] in [
                                "Food",
                                "Shopping",
                                "Travel",
                                "Entertainment",
                                "Bills",
                                "Education",
                                "Other"
                            ] else 6,
                            key=f"category_{expense['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Update Expense"
                        )

                    if update_button:
                        if not new_description.strip():
                            st.warning("Description cannot be empty.")
                        else:
                            try:
                                update_expense(
                                    client,
                                    user.id,
                                    expense["id"],
                                    {
                                        "description": new_description.strip(),
                                        "amount": new_amount,
                                        "category": new_category
                                    }
                                )

                                st.success("Expense updated!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Update failed: {e}")

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this expense",
                        key=f"confirm_{expense['id']}"
                    )

                    if st.button(
                        "Delete Expense",
                        key=f"delete_{expense['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            delete_expense(
                                client,
                                user.id,
                                expense["id"]
                            )

                            st.success("Expense deleted!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Delete failed: {e}")


    else:
        st.info("No expenses found. Add your first expense!")

except Exception as e:
    st.error(f"Unable to load expenses: {e}")
