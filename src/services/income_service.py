
def add_income(
    client,
    user_id,
    description,
    amount,
    category,
    income_date,
    payment_method="Cash",
    notes=None
):
    income_data = {
        "user_id": user_id,
        "description": description,
        "amount": amount,
        "category": category,
        "income_date": str(income_date),
        "payment_method": payment_method,
        "notes": notes
    }

    response = (
        client.table("income")
        .insert(income_data)
        .execute()
    )

    return response


def get_income(client, user_id):
    response = (
        client.table("income")
        .select("*")
        .eq("user_id", user_id)
        .order("income_date", desc=True)
        .execute()
    )

    return response.data


def update_income(
    client,
    user_id,
    income_id,
    updated_data
):
    response = (
        client.table("income")
        .update(updated_data)
        .eq("id", income_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response


def delete_income(client, user_id, income_id):
    response = (
        client.table("income")
        .delete()
        .eq("id", income_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response
