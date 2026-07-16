from askerror import explain

@explain
def process_data():
    data = {"users": [{"name": "Alice"}]}
    user = data["users"][5]
    print(user)

@explain
def calculate():
    result = 10 / 0
    print(result)

if __name__ == "__main__":
    process_data()
