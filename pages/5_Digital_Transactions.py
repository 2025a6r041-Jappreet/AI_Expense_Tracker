
import streamlit as st
from datetime import date

from src.services.transaction_service import (
    add_transaction,
    get_transactions,
    update_transaction,
    delete_transaction
)

st.set_page_config(
    page_title="Digital Transactions | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("💳 Digital Transactions")
st.write("Record and manage your digital payments.")

if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()
st.subheader("Add New Transaction")

with st.form("add_transaction_form"):

    description = st.text_input("Transaction Description")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=100.0
    )

    transaction_type = st.selectbox(
        "Transaction Type",
        ["sent", "received"],
        format_func=lambda x: "Money Sent" if x == "sent" else "Money Received"
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["UPI", "Debit Card", "Credit Card", "Net Banking", "Cash"]
    )

    counterparty = st.text_input(
        "Paid To / Received From (Optional)"
    )

    transaction_reference = st.text_input(
        "Transaction ID / Reference (Optional)"
    )

    transaction_date = st.date_input(
        "Transaction Date",
        value=date.today()
    )

    notes = st.text_area("Notes (Optional)")

    submit = st.form_submit_button(
        "Save Transaction",
        use_container_width=True
    )

if submit:

    if not description.strip():
        st.warning("Please enter a description.")

    elif amount <= 0:
        st.warning("Amount must be greater than zero.")

    else:
        try:
            add_transaction(
                client,
                user.id,
                description.strip(),
                amount,
                transaction_type,
                payment_method,
                transaction_date,
                counterparty.strip() or None,
                transaction_reference.strip() or None,
                notes.strip() or None
            )

            st.success("Transaction saved successfully!")
            st.rerun()

        except Exception as e:
            st.error(f"Unable to save transaction: {e}")


st.divider()
st.subheader("Transaction History")

try:
    transactions = get_transactions(client, user.id)

    if transactions:

        for transaction in transactions:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**{transaction['description']}**")

                    st.caption(
                        f"{transaction['payment_method']} | "
                        f"{transaction['transaction_date']}"
                    )

                    st.caption(
                        "Money Sent"
                        if transaction["transaction_type"] == "sent"
                        else "Money Received"
                    )

                    if transaction.get("counterparty"):
                        st.caption(
                            f"Person: {transaction['counterparty']}"
                        )

                    if transaction.get("transaction_reference"):
                        st.caption(
                            f"Reference: {transaction['transaction_reference']}"
                        )

                with col2:
                    st.metric(
                        "Amount",
                        f"₹{float(transaction['amount']):,.2f}"
                    )

                if transaction.get("notes"):
                    st.caption(f"Notes: {transaction['notes']}")

                with st.expander("Edit or Delete Transaction"):

                    with st.form(f"edit_transaction_{transaction['id']}"):

                        new_description = st.text_input(
                            "Description",
                            value=transaction["description"]
                        )

                        new_amount = st.number_input(
                            "Amount (₹)",
                            min_value=0.01,
                            value=float(transaction["amount"]),
                            step=100.0,
                            key=f"transaction_amount_{transaction['id']}"
                        )

                        new_method = st.selectbox(
                            "Payment Method",
                            ["UPI", "Debit Card", "Credit Card", "Net Banking", "Cash"],
                            index=["UPI", "Debit Card", "Credit Card", "Net Banking", "Cash"].index(
                                transaction["payment_method"]
                            ),
                            key=f"transaction_method_{transaction['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Update Transaction"
                        )

                    if update_button:

                        if not new_description.strip():
                            st.warning("Description cannot be empty.")

                        else:
                            try:
                                update_transaction(
                                    client,
                                    user.id,
                                    transaction["id"],
                                    {
                                        "description": new_description.strip(),
                                        "amount": new_amount,
                                        "payment_method": new_method
                                    }
                                )

                                st.success("Transaction updated!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Update failed: {e}")

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this transaction",
                        key=f"confirm_transaction_{transaction['id']}"
                    )

                    if st.button(
                        "Delete Transaction",
                        key=f"delete_transaction_{transaction['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            delete_transaction(
                                client,
                                user.id,
                                transaction["id"]
                            )

                            st.success("Transaction deleted!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Delete failed: {e}")

    else:
        st.info("No transactions found. Add your first transaction!")

except Exception as e:
    st.error(f"Unable to load transactions: {e}")
