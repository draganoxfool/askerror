import askerror
from askerror import explain

askerror.install()

users = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
    {"id": 3, "name": "Charlie"},
]

@explain
def send_email(user_id):
    user = next(u for u in users if u["id"] == user_id)
    print(f"Sending to: {user['email']}")

@explain
def calculate_average(scores):
    total = sum(scores)
    return total / len(scores)

if __name__ == "__main__":
    send_email(3)
