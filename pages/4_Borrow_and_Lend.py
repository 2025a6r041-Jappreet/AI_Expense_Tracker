
import streamlit as st
from datetime import date

from src.services.loan_service import (
    add_loan,
    get_loans,
    update_loan,
    delete_loan,
    add_repayment,
    get_repayments,
    get_remaining_balance
)

st.set_page_config(
    page_title="Borrow & Lend | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("🤝 Borrow & Lend Management")
st.write("Track borrowed money, lent money and repayments.")

if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()
st.subheader("Add Borrow / Lend Record")

with st.form("add_loan_form"):

    person_name = st.text_input("Person's Name")

    loan_type = st.selectbox(
        "Record Type",
        ["borrowed", "lent"],
        format_func=lambda x: "Borrowed Money" if x == "borrowed" else "Lent Money"
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=100.0
    )

    loan_date = st.date_input("Date", value=date.today())

    due_date = st.date_input(
        "Due Date (Optional)",
        value=None
    )

    notes = st.text_area("Notes (Optional)")

    submit = st.form_submit_button(
        "Save Record",
        use_container_width=True
    )

if submit:
    if not person_name.strip():
        st.warning("Please enter the person's name.")

    elif amount <= 0:
        st.warning("Amount must be greater than zero.")

    elif due_date and due_date < loan_date:
        st.warning("Due date cannot be before the loan date.")

    else:
        try:
            add_loan(
                client,
                user.id,
                person_name.strip(),
                loan_type,
                amount,
                loan_date,
                due_date,
                notes.strip() or None
            )

            st.success("Record saved successfully!")
            st.rerun()

        except Exception as e:
            st.error(f"Unable to save record: {e}")


st.divider()
st.subheader("Borrow & Lend History")

try:
    loans = get_loans(client, user.id)

    if loans:
        for loan in loans:

            with st.container(border=True):

                st.write(f"**{loan['person_name']}**")

                if loan["loan_type"] == "borrowed":
                    st.caption("Money Borrowed")
                else:
                    st.caption("Money Lent")

                remaining = get_remaining_balance(
                    client,
                    user.id,
                    loan["id"]
                )

                original_amount = float(loan["amount"])
                repaid = original_amount - remaining

                col1, col2, col3 = st.columns(3)

                col1.metric("Original Amount", f"₹{original_amount:,.2f}")
                col2.metric("Repaid", f"₹{repaid:,.2f}")
                col3.metric("Remaining", f"₹{remaining:,.2f}")

                st.caption(f"Date: {loan['loan_date']}")

                if loan.get("due_date"):
                    st.caption(f"Due Date: {loan['due_date']}")

                if loan.get("notes"):
                    st.caption(f"Notes: {loan['notes']}")
                with st.expander("Edit or Delete Record"):

                    with st.form(f"edit_loan_{loan['id']}"):

                        new_person = st.text_input(
                            "Person's Name",
                            value=loan["person_name"]
                        )

                        new_due_date = st.date_input(
                            "Due Date",
                            value=date.fromisoformat(loan["due_date"])
                            if loan.get("due_date") else None,
                            key=f"due_{loan['id']}"
                        )

                        new_notes = st.text_area(
                            "Notes",
                            value=loan.get("notes") or "",
                            key=f"notes_{loan['id']}"
                        )

                        update_button = st.form_submit_button(
                            "Update Record"
                        )

                    if update_button:
                        if not new_person.strip():
                            st.warning("Person's name cannot be empty.")

                        else:
                            try:
                                update_loan(
                                    client,
                                    user.id,
                                    loan["id"],
                                    {
                                        "person_name": new_person.strip(),
                                        "due_date": str(new_due_date)
                                        if new_due_date else None,
                                        "notes": new_notes.strip() or None
                                    }
                                )

                                st.success("Record updated!")
                                st.rerun()

                            except Exception as e:
                                st.error(f"Update failed: {e}")

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this record",
                        key=f"confirm_loan_{loan['id']}"
                    )

                    if st.button(
                        "Delete Record",
                        key=f"delete_loan_{loan['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            delete_loan(
                                client,
                                user.id,
                                loan["id"]
                            )

                            st.success("Record deleted!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Delete failed: {e}")

                with st.expander("Add Repayment / View History"):

                    if remaining > 0:

                        with st.form(f"repayment_{loan['id']}"):

                            repayment_amount = st.number_input(
                                "Repayment Amount (₹)",
                                min_value=0.0,
                                max_value=remaining,
                                step=100.0,
                                key=f"repay_amount_{loan['id']}"
                            )

                            repayment_date = st.date_input(
                                "Repayment Date",
                                value=date.today(),
                                key=f"repay_date_{loan['id']}"
                            )

                            repayment_notes = st.text_input(
                                "Repayment Notes (Optional)",
                                key=f"repay_notes_{loan['id']}"
                            )

                            repay_button = st.form_submit_button(
                                "Save Repayment"
                            )

                        if repay_button:
                            if repayment_amount <= 0:
                                st.warning("Enter an amount greater than zero.")
                            else:
                                try:
                                    add_repayment(
                                        client,
                                        user.id,
                                        loan["id"],
                                        repayment_amount,
                                        repayment_date,
                                        repayment_notes.strip() or None
                                    )

                                    st.success("Repayment recorded!")
                                    st.rerun()

                                except Exception as e:
                                    st.error(f"Repayment failed: {e}")

                    else:
                        st.success("This record is fully settled!")

                    repayments = get_repayments(
                        client,
                        user.id,
                        loan["id"]
                    )

                    st.write("**Repayment History**")

                    if repayments:
                        for item in repayments:
                            st.write(
                                f"₹{float(item['amount']):,.2f} "
                                f"— {item['repayment_date']}"
                            )
                    else:
                        st.info("No repayments recorded yet.")

    else:
        st.info("No borrow or lend records found.")

except Exception as e:
    st.error(f"Unable to load records: {e}")
