
def add_transaction(
    client,
    user_id,
    description,
    amount,
    transaction_type,
    payment_method,
    transaction_date,
    counterparty=None,
    transaction_reference=None,
    notes=None
):
    transaction_data = {
        "user_id": user_id,
        "description": description,
        "amount": amount,
        "transaction_type": transaction_type,
        "payment_method": payment_method,
        "transaction_date": str(transaction_date),
        "counterparty": counterparty,
        "transaction_reference": transaction_reference,
        "notes": notes
    }

    response = (
        client.table("digital_transactions")
        .insert(transaction_data)
        .execute()
    )

    return response


def get_transactions(client, user_id):
    response = (
        client.table("digital_transactions")
        .select("*")
        .eq("user_id", user_id)
        .order("transaction_date", desc=True)
        .execute()
    )

    return response.data


def update_transaction(
    client,
    user_id,
    transaction_id,
    updated_data
):
    response = (
        client.table("digital_transactions")
        .update(updated_data)
        .eq("id", transaction_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response


def delete_transaction(client, user_id, transaction_id):
    response = (
        client.table("digital_transactions")
        .delete()
        .eq("id", transaction_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response
