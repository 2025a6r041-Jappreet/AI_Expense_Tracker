import streamlit as st

from src.services.expense_service import add_expense

from src.services.receipt_service import (
    extract_receipt_text,
    extract_receipt_details,
    upload_receipt,
    save_extracted_text
)

st.set_page_config(
    page_title="Receipt Scanner | Verdant",
    page_icon="🌿",
    layout="wide"
)

st.title("🧾 Receipt Scanner")
st.write("Upload receipts and extract transaction details using OCR.")

if "user" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

user = st.session_state["user"]
client = st.session_state["user_client"]

st.divider()
st.subheader("Upload Your Receipt")

uploaded_file = st.file_uploader(
    "Choose a receipt image or PDF",
    type=["jpg", "jpeg", "png", "webp", "pdf"]
)

if uploaded_file:

    st.write(f"**File:** {uploaded_file.name}")

    if uploaded_file.size > 10 * 1024 * 1024:
        st.error("File size must not exceed 10 MB.")

    else:

        if uploaded_file.type != "application/pdf":
            st.image(uploaded_file, caption="Uploaded Receipt")

        if st.button("Scan Receipt", use_container_width=True):

            receipt_id = None

            try:
                with st.spinner("Uploading receipt..."):

                    receipt_data = upload_receipt(
                        client,
                        user.id,
                        uploaded_file
                    )

                    receipt_id = receipt_data[0]["id"]

                with st.spinner("Extracting text using OCR..."):

                    extracted_text = extract_receipt_text(
                        uploaded_file
                    )

                details = extract_receipt_details(extracted_text)
                st.session_state["receipt_details"] = details
                st.session_state["receipt_text"] = extracted_text
                st.session_state["receipt_id"] = receipt_id

                save_extracted_text(
                    client,
                    user.id,
                    receipt_id,
                    extracted_text,
                    details
                )

                st.success("Receipt scanned successfully!")

                st.subheader("Extracted Receipt Details")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Merchant",
                        details["merchant"] or "Not detected"
                    )

                with col2:
                    st.metric(
                        "Amount",
                        f"₹{details['amount']:.2f}"
                        if details["amount"] is not None
                        else "Not detected"
                    )

                with col3:
                    st.metric(
                        "Date",
                        details["date"] or "Not detected"
                    )

                st.subheader("Complete Extracted Text")

                if extracted_text.strip():
                    st.text_area(
                        "Review extracted information",
                        value=extracted_text,
                        height=250
                    )
                else:
                    st.warning(
                        "No readable text found. "
                        "Try a clearer receipt image."
                    )

            except Exception as e:

                if receipt_id:
                    try:
                        client.table("receipts").update({
                            "processing_status": "failed"
                        }).eq(
                            "id", receipt_id
                        ).eq(
                            "user_id", user.id
                        ).execute()

                    except Exception:
                        pass

                st.error(f"Receipt scanning failed: {e}")

st.caption(
    "Supported formats: JPG, JPEG, PNG, WEBP and PDF. "
    "Maximum size: 10 MB."
)

if "receipt_details" in st.session_state:

    details = st.session_state["receipt_details"]

    st.divider()
    st.subheader("✏️ Verify Receipt Details")

    with st.form("confirm_receipt_form"):

        merchant = st.text_input(
            "Merchant Name",
            value=details["merchant"] or ""
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            value=float(details["amount"] or 0.0),
            step=1.0
        )

        expense_date = st.date_input(
            "Expense Date",
            value=(
                __import__("datetime").date.fromisoformat(details["date"])
                if details["date"]
                else __import__("datetime").date.today()
            )
        )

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

        confirm = st.form_submit_button(
            "Confirm & Save Expense",
            use_container_width=True
        )
        if confirm:

            if not merchant.strip():
                st.error("Please enter merchant name.")

            elif amount <= 0:
                st.error("Amount must be greater than zero.")

            else:
                try:
                    expense_data = {
                        "user_id": user.id,
                        "description": merchant.strip(),
                        "amount": amount,
                        "category": category,
                        "date": str(expense_date),
                        "notes": "Added through Receipt Scanner"
                    }

                    response = (
                        client.table("expenses")
                        .insert(expense_data)
                        .execute()
                    )

                    st.session_state.pop("receipt_details", None)
                    st.session_state.pop("receipt_text", None)
                    st.session_state.pop("receipt_id", None)

                    st.success("Expense saved successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Could not save expense: {e}")
