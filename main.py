
import bcrypt
import json

class Interviewer:
    def __init__(self, name, email, password, is_hashed=False):
        self.name = name
        self.email = email
        if is_hashed:
            self.password = password
        else:
            self.password = self._hash_password(password)

    def _hash_password(self, password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password)

    def to_dict(self):
        return {
            "name": self.name,
            "email": self.email,
            "password": self.password.decode('utf-8')
        }

class InterviewerService:
    def __init__(self, storage_file='interviewers.json'):
        self.storage_file = storage_file
        self.interviewers = self._load_interviewers()

    def _load_interviewers(self):
        try:
            with open(self.storage_file, 'r') as f:
                data = json.load(f)
                return [Interviewer(i['name'], i['email'], i['password'].encode('utf-8'), is_hashed=True) for i in data]
        except FileNotFoundError:
            return []

    def _save_interviewers(self):
        with open(self.storage_file, 'w') as f:
            json.dump([i.to_dict() for i in self.interviewers], f, indent=4)

    def create_interviewer(self, name, email, password):
        if self.find_interviewer_by_email(email):
            return None # Interviewer already exists
        interviewer = Interviewer(name, email, password)
        self.interviewers.append(interviewer)
        self._save_interviewers()
        return interviewer

    def find_interviewer_by_email(self, email):
        for interviewer in self.interviewers:
            if interviewer.email == email:
                return interviewer
        return None

def main():
    interviewer_service = InterviewerService()
    # Clear previous data for a clean run
    with open(interviewer_service.storage_file, 'w') as f:
        json.dump([], f)

    print("Creating a test interviewer...")
    interviewer_service.create_interviewer("Test User", "test@example.com", "password123")
    print("Interviewer created.")

    # Simulate login with correct password
    print("\nAttempting login with correct password...")
    interviewer = interviewer_service.find_interviewer_by_email("test@example.com")
    if interviewer and interviewer.check_password("password123"):
        print(f"Login successful! Welcome, {interviewer.name}")
    else:
        print("Login failed! Incorrect email or password.")

    # Simulate login with incorrect password
    print("\nAttempting login with incorrect password...")
    interviewer = interviewer_service.find_interviewer_by_email("test@example.com")
    if interviewer and interviewer.check_password("wrongpassword"):
        print(f"Login successful! Welcome, {interviewer.name}")
    else:
        print("Login failed! Incorrect email or password.")

if __name__ == "__main__":
    main()
