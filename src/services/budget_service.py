def add_budget(
    client,
    user_id,
    category,
    monthly_limit,
    month_start
):
    budget_data = {
        "user_id": user_id,
        "category": category,
        "monthly_limit": monthly_limit,
        "month_start": str(month_start)
    }

    response = (
        client.table("budgets")
        .insert(budget_data)
        .execute()
    )

    return response


def get_budgets(client, user_id):
    response = (
        client.table("budgets")
        .select("*")
        .eq("user_id", user_id)
        .order("month_start", desc=True)
        .execute()
    )

    return response.data

def update_budget(
    client,
    user_id,
    budget_id,
    updated_data
):
    response = (
        client.table("budgets")
        .update(updated_data)
        .eq("id", budget_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response


def delete_budget(client, user_id, budget_id):
    response = (
        client.table("budgets")
        .delete()
        .eq("id", budget_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response

def get_category_spending(
    client,
    user_id,
    category,
    month_start,
    next_month_start
):
    response = (
        client.table("expenses")
        .select("amount")
        .eq("user_id", user_id)
        .eq("category", category)
        .gte("expense_date", str(month_start))
        .lt("expense_date", str(next_month_start))
        .execute()
    )

    total_spending = sum(
        float(expense["amount"])
        for expense in response.data
    )

    return total_spending

def get_budget_status(monthly_limit, total_spending):

    percentage = (
        total_spending / monthly_limit
    ) * 100

    if percentage >= 100:
        status = "exceeded"
        message = "⚠️ Budget exceeded!"

    elif percentage >= 80:
        status = "warning"
        message = "⚡ You have used 80% or more of your budget."

    else:
        status = "normal"
        message = "✅ You are within your budget."

    remaining = monthly_limit - total_spending

    return {
        "percentage": percentage,
        "status": status,
        "message": message,
        "remaining": remaining
    }