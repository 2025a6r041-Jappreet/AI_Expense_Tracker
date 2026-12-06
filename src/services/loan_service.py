def add_loan(
    client,
    user_id,
    person_name,
    loan_type,
    amount,
    loan_date,
    due_date=None,
    notes=None
):
    loan_data = {
        "user_id": user_id,
        "person_name": person_name,
        "loan_type": loan_type,
        "amount": amount,
        "loan_date": str(loan_date),
        "due_date": str(due_date) if due_date else None,
        "notes": notes
    }

    response = (
        client.table("loans")
        .insert(loan_data)
        .execute()
    )

    return response


def get_loans(client, user_id):
    response = (
        client.table("loans")
        .select("*")
        .eq("user_id", user_id)
        .order("loan_date", desc=True)
        .execute()
    )

    return response.data


def update_loan(client, user_id, loan_id, updated_data):
    response = (
        client.table("loans")
        .update(updated_data)
        .eq("id", loan_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response


def delete_loan(client, user_id, loan_id):
    response = (
        client.table("loans")
        .delete()
        .eq("id", loan_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response

def add_repayment(
    client,
    user_id,
    loan_id,
    amount,
    repayment_date,
    notes=None
):
    # Get original loan
    loan_response = (
        client.table("loans")
        .select("amount")
        .eq("id", loan_id)
        .eq("user_id", user_id)
        .single()
        .execute()
    )

    loan_amount = float(loan_response.data["amount"])

    # Get previous repayments
    repayment_response = (
        client.table("repayments")
        .select("amount")
        .eq("loan_id", loan_id)
        .eq("user_id", user_id)
        .execute()
    )

    total_paid = sum(
        float(item["amount"])
        for item in repayment_response.data
    )

    remaining = loan_amount - total_paid

    if amount <= 0:
        raise ValueError("Repayment must be greater than zero.")

    if amount > remaining:
        raise ValueError("Repayment exceeds the remaining balance.")

    repayment_data = {
        "loan_id": loan_id,
        "user_id": user_id,
        "amount": amount,
        "repayment_date": str(repayment_date),
        "notes": notes
    }

    response = (
        client.table("repayments")
        .insert(repayment_data)
        .execute()
    )

    return response


def get_repayments(client, user_id, loan_id):
    response = (
        client.table("repayments")
        .select("*")
        .eq("user_id", user_id)
        .eq("loan_id", loan_id)
        .order("repayment_date", desc=True)
        .execute()
    )

    return response.data


def get_remaining_balance(client, user_id, loan_id):

    loan_response = (
        client.table("loans")
        .select("amount")
        .eq("id", loan_id)
        .eq("user_id", user_id)
        .single()
        .execute()
    )

    loan_amount = float(loan_response.data["amount"])

    repayments = get_repayments(
        client,
        user_id,
        loan_id
    )

    total_paid = sum(
        float(item["amount"])
        for item in repayments
    )

    return max(loan_amount - total_paid, 0)