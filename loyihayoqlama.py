import psycopg2
from datetime import date

class DataConnect:
    def __init__(self, dbname, user, password='123', host='localhost', port=5432):
        self.connection = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.cursor = self.connection.cursor()

    def commit(self):
        self.connection.commit()

    def close(self):
        self.cursor.close()
        self.connection.close()


#  Attendance tizimi
class AttendanceSystem:
    def __init__(self, db: DataConnect):
        self.db = db

    def create_tables(self):
        self.db.cursor.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            );
        """)

        self.db.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                group_name VARCHAR(50) NOT NULL
            );
        """)

        self.db.cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id SERIAL PRIMARY KEY,
                student_id INT REFERENCES students(id) ON DELETE CASCADE,
                teacher_id INT REFERENCES teachers(id) ON DELETE CASCADE,
                date DATE NOT NULL,
                status BOOLEAN NOT NULL
            );
        """)

        # default teacher
        self.db.cursor.execute("""
            INSERT INTO teachers (username, password)
            VALUES ('teacher1', '12345')
            ON CONFLICT (username) DO NOTHING;
        """)

        # default students
        students = [
            ("Ali Valiyev", "Group A"),
            ("Hasan Husanov", "Group A"),
            ("Gulnora Karimova", "Group B")
        ]
        for s in students:
            self.db.cursor.execute("""
                INSERT INTO students (full_name, group_name)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING;
            """, s)

        self.db.commit()
        print(" Jadval va default ma’lumotlar yaratildi.")

    def login(self, username, password):
        self.db.cursor.execute(
            "SELECT * FROM teachers WHERE username=%s AND password=%s", (username, password)
        )
        return self.db.cursor.fetchone()

    def add_student(self, full_name, group_name):
        self.db.cursor.execute(
            "INSERT INTO students (full_name, group_name) VALUES (%s, %s)",
            (full_name, group_name)
        )
        self.db.commit()

    def get_students(self):
        self.db.cursor.execute("SELECT * FROM students")
        return self.db.cursor.fetchall()

    def mark_attendance(self, student_id, teacher_id, status):
        self.db.cursor.execute("""
            INSERT INTO attendance (student_id, teacher_id, date, status)
            VALUES (%s, %s, %s, %s)
        """, (student_id, teacher_id, date.today(), status))
        self.db.commit()


#  Main
if __name__ == "__main__":
    db = DataConnect(dbname="yoqlamaloyiha", user="postgres", password="123")
    system = AttendanceSystem(db)

    system.create_tables()

    username = input("Login: ")
    password = input("Password: ")
    teacher = system.login(username, password)

    if teacher:
        print(" Login muvaffaqiyatli!")
        while True:
            print("\n1. Student qo'shish\n2. Studentlar ro'yxati\n3. Yo'qlama qilish\n4. Chiqish")
            choice = input("Tanlang: ")

            if choice == "1":
                name = input("Full name: ")
                group = input("Group: ")
                system.add_student(name, group)
                print("Student qo'shildi!")

            elif choice == "2":
                students = system.get_students()
                for s in students:
                    print(f"{s[0]} - {s[1]} ({s[2]})")

            elif choice == "3":
                students = system.get_students()
                for s in students:
                    print(f"{s[0]} - {s[1]} ({s[2]})")
                sid = int(input("Student ID: "))
                status = input("Bor (y/n): ").lower() == "y"
                system.mark_attendance(sid, teacher[0], status)
                print("Yo‘qlama saqlandi!")

            elif choice == "4":
                print("Dasturdan chiqildi.")
                break
            else:
                print(" Noto‘g‘ri tanlov!")
    else:
        print(" Login xato!")

    db.close()
