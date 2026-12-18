
from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Student Management API"}


# Database connection function
def get_connection():
    return psycopg2.connect(
        host="localhost",
        port="5432",
        database="postgres",
        user="postgres",
        password="prince"
    )

connection = get_connection()

class Student(BaseModel):
    id: int
    name: str
    course: str


# Get all students
@app.get("/students")
def get_all_students():
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()

        result = []

        for row in rows:
            result.append({
                "id": row[0],
                "name": row[1],
                "course": row[2]
            })

        return result

    finally:
        cursor.close()
        connection.close()


# Get single student
@app.get("/students/{id}")
def get_single_student(id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (id,)
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        return {
            "id": row[0],
            "name": row[1],
            "course": row[2]
        }

    except:
        raise HTTPException(status_code=404, detail="Student not found")

#create student record
@app.post("/students")
def create_student_record(student: Student):

    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO students (id, name, course) VALUES (%s, %s, %s)",
            (student.id, student.name, student.course)
        )
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student record created successfully")

    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exists")

#update student record
@app.put("/students/{id}")
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s",
            (student.id, student.name, student.course, id)
        )
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student record updated successfully")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exists")
