def individual_student(student):
    return {
        "id": str(student.get("id")),
        "name": student.get("name", ""),
        "age": student.get("age", 0),
        "department": student.get("department", "")
    }


def all_students(students):
    return [individual_student(student) for student in students]
