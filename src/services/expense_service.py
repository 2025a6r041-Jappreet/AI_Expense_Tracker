
def add_expense(
    client,
    user_id,
    description,
    amount,
    category,
    expense_date,
    payment_method="Cash",
    notes=None,
    total_amount=None,
    split_type="none",
    split_details=None
):
    expense_data = {
        "user_id": user_id,
        "description": description,
        "amount": amount,
        "category": category,
        "expense_date": str(expense_date),
        "payment_method": payment_method,
        "notes": notes,
        "total_amount": total_amount,
        "split_type": split_type,
        "split_details": split_details
    }

    response = (
        client.table("expenses")
        .insert(expense_data)
        .execute()
    )

    return response



def get_expenses(client, user_id):
    response = (
        client.table("expenses")
        .select("*")
        .eq("user_id", user_id)
        .order("expense_date", desc=True)
        .execute()
    )

    return response.data


def update_expense(
    client,
    user_id,
    expense_id,
    updated_data
):
    response = (
        client.table("expenses")
        .update(updated_data)
        .eq("id", expense_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response


def delete_expense(client, user_id, expense_id):
    response = (
        client.table("expenses")
        .delete()
        .eq("id", expense_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response



def add_expense_with_prediction(
    client,
    user_id,
    description,
    amount,
    expense_date,
    payment_method="Cash",
    notes=None,
    total_amount=None,
    split_type="none",
    split_details=None
):
    # Import AI prediction function
    from src.ml.predictor import predict_category

    # Predict expense category using AI
    category = predict_category(description)

    # Save expense with predicted category
    response = add_expense(
        client=client,
        user_id=user_id,
        description=description,
        amount=amount,
        category=category,
        expense_date=expense_date,
        payment_method=payment_method,
        notes=notes,
        total_amount=total_amount,
        split_type=split_type,
        split_details=split_details
    )

    return response, category
