
import streamlit as st
from datetime import date

from src.services.income_service import (
    add_income,
    get_income,
    update_income,
    delete_income
)

st.set_page_config(
    page_title="Income | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("💰 Income Management")
st.write("Track and manage your income sources.")

# Check login
if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()

st.subheader("Add New Income")

with st.form("add_income_form"):

    description = st.text_input("Income Description")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=100.0
    )

    category = st.selectbox(
        "Income Category",
        [
            "Salary",
            "Freelance",
            "Business",
            "Investment",
            "Gift",
            "Other"
        ]
    )

    income_date = st.date_input(
        "Income Date",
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
        "Save Income",
        use_container_width=True
    )

if submit:

    if not description.strip():
        st.warning("Please enter an income description.")

    elif amount <= 0:
        st.warning("Amount must be greater than zero.")

    else:
        try:
            add_income(
                client=client,
                user_id=user.id,
                description=description.strip(),
                amount=amount,
                category=category,
                income_date=income_date,
                payment_method=payment_method,
                notes=notes.strip() or None
            )

            st.success("Income saved successfully! 🌿")

        except Exception as e:
            st.error(f"Unable to save income: {e}")


st.divider()

st.subheader("Your Income History")

try:
    incomes = get_income(
        client=client,
        user_id=user.id
    )

    if incomes:
        total_income = sum(
            float(income["amount"])
            for income in incomes
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Income", f"₹{total_income:,.2f}")

        with col2:
            st.metric("Income Records", len(incomes))

        st.divider()

        for income in incomes:
            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**{income['description']}**")
                    st.caption(
                        f"{income['category']} | "
                        f"{income['income_date']} | "
                        f"{income['payment_method']}"
                    )

                with col2:
                    st.write(f"### ₹{income['amount']}")

                if income.get("notes"):
                    st.caption(f"Notes: {income['notes']}")
                with st.expander("Edit or Delete Income"):

                    with st.form(f"edit_income_{income['id']}"):

                        new_description = st.text_input(
                            "Income Description",
                            value=income["description"]
                        )

                        new_amount = st.number_input(
                            "Amount (₹)",
                            min_value=0.01,
                            value=float(income["amount"]),
                            step=100.0,
                            key=f"income_amount_{income['id']}"
                        )

                        new_category = st.selectbox(
                            "Income Category",
                            [
                                "Salary",
                                "Freelance",
                                "Business",
                                "Investment",
                                "Gift",
                                "Other"
                            ],
                            index=[
                                "Salary",
                                "Freelance",
                                "Business",
                                "Investment",
                                "Gift",
                                "Other"
                            ].index(income["category"])
                            if income["category"] in [
                                "Salary",
                                "Freelance",
                                "Business",
                                "Investment",
                                "Gift",
                                "Other"
                            ] else 5,
                            key=f"income_category_{income['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Update Income"
                        )

                    if update_button:
                        if not new_description.strip():
                            st.warning("Description cannot be empty.")

                        else:
                            try:
                                update_income(
                                    client,
                                    user.id,
                                    income["id"],
                                    {
                                        "description": new_description.strip(),
                                        "amount": new_amount,
                                        "category": new_category
                                    }
                                )

                                st.success("Income updated successfully!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Update failed: {e}")

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this income",
                        key=f"confirm_income_{income['id']}"
                    )

                    if st.button(
                        "Delete Income",
                        key=f"delete_income_{income['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            delete_income(
                                client,
                                user.id,
                                income["id"]
                            )

                            st.success("Income deleted successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Delete failed: {e}")

    else:
        st.info("No income records found. Add your first income!")

except Exception as e:
    st.error(f"Unable to load income history: {e}")
