
def add_overall_budget(client, user_id, monthly_limit, month_start):
    response = client.table("overall_budgets").insert({
        "user_id": user_id,
        "monthly_limit": monthly_limit,
        "month_start": str(month_start)
    }).execute()

    return response.data


def get_overall_budgets(client, user_id):
    response = (
        client.table("overall_budgets")
        .select("*")
        .eq("user_id", user_id)
        .order("month_start", desc=True)
        .execute()
    )

    return response.data


def update_overall_budget(client, budget_id, monthly_limit):
    response = (
        client.table("overall_budgets")
        .update({"monthly_limit": monthly_limit})
        .eq("id", budget_id)
        .execute()
    )

    return response.data


def delete_overall_budget(client, budget_id):
    response = (
        client.table("overall_budgets")
        .delete()
        .eq("id", budget_id)
        .execute()
    )

    return response.data

