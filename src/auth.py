from src.database import create_user_client

def signup_user(email, password, full_name):
    client = create_user_client()

    response = client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name
            }
        }
    })

    return response


def login_user(email, password):
    client = create_user_client()

    response = client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    return response


def logout_user(client):
    client.auth.sign_out()
