
import bcrypt
import json
import datetime

class User:
    def __init__(self, name, email, password, role, is_hashed=False):
        self.name = name
        self.email = email
        self.role = role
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
            "password": self.password.decode('utf-8'),
            "role": self.role
        }

class UserService:
    def __init__(self, storage_file='users.json'):
        self.storage_file = storage_file
        self.users = self._load_users()

    def _load_users(self):
        try:
            with open(self.storage_file, 'r') as f:
                data = json.load(f)
                return [User(i['name'], i['email'], i['password'].encode('utf-8'), i['role'], is_hashed=True) for i in data]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_users(self):
        with open(self.storage_file, 'w') as f:
            json.dump([u.to_dict() for u in self.users], f, indent=4)

    def create_user(self, name, email, password, role):
        if self.find_user_by_email(email):
            return None # User already exists
        user = User(name, email, password, role)
        self.users.append(user)
        self._save_users()
        return user

    def find_user_by_email(self, email):
        for user in self.users:
            if user.email == email:
                return user
        return None

class Question:
    def __init__(self, text, category):
        self.text = text
        self.category = category

    def to_dict(self):
        return {"text": self.text, "category": self.category}

class Profile:
    def __init__(self, name, categories):
        self.name = name
        self.categories = categories

    def to_dict(self):
        return {"name": self.name, "categories": self.categories}

class ContentService:
    def __init__(self, storage_file='content.json'):
        self.storage_file = storage_file
        self.profiles, self.questions = self._load_content()

    def _load_content(self):
        try:
            with open(self.storage_file, 'r') as f:
                data = json.load(f)
                profiles = [Profile(p['name'], p['categories']) for p in data.get('profiles', [])]
                questions = [Question(q['text'], q['category']) for q in data.get('questions', [])]
                return profiles, questions
        except (FileNotFoundError, json.JSONDecodeError):
            return [], []

    def _save_content(self):
        with open(self.storage_file, 'w') as f:
            json.dump({"profiles": [p.to_dict() for p in self.profiles], "questions": [q.to_dict() for q in self.questions]}, f, indent=4)

    def add_profile(self, name, categories):
        if any(p.name == name for p in self.profiles):
            return None # Profile already exists
        profile = Profile(name, categories)
        self.profiles.append(profile)
        self._save_content()
        return profile

    def get_profile_by_name(self, name):
        for p in self.profiles:
            if p.name == name:
                return p
        return None

    def update_profile(self, name, new_categories):
        profile = self.get_profile_by_name(name)
        if profile:
            profile.categories = new_categories
            self._save_content()
            return profile
        return None

    def delete_profile(self, name):
        profile = self.get_profile_by_name(name)
        if profile:
            self.profiles.remove(profile)
            self._save_content()
            return True
        return False

    def add_question(self, text, category):
        question = Question(text, category)
        self.questions.append(question)
        self._save_content()
        return question

    def get_questions_for_profile(self, profile_name):
        profile = self.get_profile_by_name(profile_name)
        if not profile:
            return []
        return [q for q in self.questions if q.category in profile.categories]

class Screening:
    def __init__(self, candidate_name, interviewer_email, profile_name, date, status='scheduled', score=None, id=None):
        self.id = id or (datetime.datetime.now().strftime("%Y%m%d%H%M%S") + candidate_name)
        self.candidate_name = candidate_name
        self.interviewer_email = interviewer_email
        self.profile_name = profile_name
        self.date = date
        self.status = status
        self.score = score

    def to_dict(self):
        return {
            "id": self.id, 
            "candidate_name": self.candidate_name, 
            "interviewer_email": self.interviewer_email, 
            "profile_name": self.profile_name, 
            "date": self.date, 
            "status": self.status, 
            "score": self.score
        }

class ScreeningService:
    def __init__(self, user_service, content_service, storage_file='screenings.json'):
        self.storage_file = storage_file
        self.user_service = user_service
        self.content_service = content_service
        self.screenings = self._load_screenings()

    def _load_screenings(self):
        try:
            with open(self.storage_file, 'r') as f:
                return [Screening(**s) for s in json.load(f)]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_screenings(self):
        with open(self.storage_file, 'w') as f:
            json.dump([s.to_dict() for s in self.screenings], f, indent=4)

    def schedule_screening(self, candidate_name, interviewer_email, profile_name, date):
        interviewer = self.user_service.find_user_by_email(interviewer_email)
        if not interviewer or interviewer.role != 'interviewer':
            print(f"Error: Interviewer with email {interviewer_email} not found or is not an interviewer.")
            return None
        
        profile = self.content_service.get_profile_by_name(profile_name)
        if not profile:
            print(f"Error: Profile with name {profile_name} not found.")
            return None

        screening = Screening(candidate_name, interviewer_email, profile_name, date)
        self.screenings.append(screening)
        self._save_screenings()
        return screening

    def get_screening_by_id(self, screening_id):
        for s in self.screenings:
            if s.id == screening_id:
                return s
        return None

    def conduct_screening(self, screening_id, score):
        screening = self.get_screening_by_id(screening_id)
        if not screening:
            print(f"Error: Screening with id {screening_id} not found.")
            return None
        
        screening.score = score
        screening.status = 'completed'
        self._save_screenings()
        return screening

    def get_screenings_dashboard(self, email):
        today = datetime.date.today().isoformat()
        user_screenings = [s for s in self.screenings if s.interviewer_email == email]
        past_screenings = [s for s in user_screenings if s.date < today]
        future_screenings = [s for s in user_screenings if s.date >= today]
        return past_screenings, future_screenings

def main():
    # Setup
    open('users.json', 'w').write("[]")
    open('content.json', 'w').write('{ "profiles": [], "questions": [] }')
    open('screenings.json', 'w').write("[]")

    user_service = UserService()
    content_service = ContentService()
    screening_service = ScreeningService(user_service, content_service)

    # Create users and content
    interviewer_user = user_service.create_user("Interviewer User", "interviewer@example.com", "interviewer123", "interviewer")
    content_service.add_profile("Java Developer", ["Java", "Databases"])
    content_service.add_question("What are the main principles of OOP?", "Java")
    content_service.add_question("What is a primary key?", "Databases")
    today_str = datetime.date.today().isoformat()
    screening = screening_service.schedule_screening("John Doe", "interviewer@example.com", "Java Developer", today_str)

    print("--- INTERVIEWER SCREENING ---")
    if interviewer_user and interviewer_user.role == 'interviewer' and screening:
        questions = content_service.get_questions_for_profile(screening.profile_name)
        print(f"\nConducting screening for {screening.candidate_name} for the {screening.profile_name} profile.")
        print("\nQuestions:")
        for q in questions:
            print(f"- {q.text} (Category: {q.category})")
        
        # Simulate scoring
        score = 85
        print(f"\nScoring the interview with {score} points.")
        screening_service.conduct_screening(screening.id, score)

        # Verify status change
        updated_screening = screening_service.get_screening_by_id(screening.id)
        if updated_screening:
            print(f"\nScreening status: {updated_screening.status}, Score: {updated_screening.score}")


if __name__ == "__main__":
    main()
