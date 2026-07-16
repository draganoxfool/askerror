import askerror
askerror.install()

def fetch_user(user_id):
    db = {"users": {1: {"name": "Alice"}, 2: {"name": "Bob"}}}
    return db["users"][user_id]

def process_user(user_id):
    user = fetch_user(user_id)
    print(f"Name: {user['name']}")
    print(f"Email: {user['email']}")

if __name__ == "__main__":
    process_user(1)
