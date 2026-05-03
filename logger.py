from datetime import datetime

def log_unauthorized_access(user, required_role):
    with open("security.log", "a") as f:
        f.write(
            f"{datetime.utcnow()} | USER: {user['username']} | REQUIRED ROLE: {required_role}\n"
        )