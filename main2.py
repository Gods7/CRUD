from fastapi import FastAPI, APIRouter, HTTPException, status
from configurations import collection, DB_STARTUP_PING_ERROR
from models import Student
from schemas import all_students
from bson.objectid import ObjectId
from bson.errors import InvalidId
from datetime import datetime

app = FastAPI(title="CRUD")


@app.get("/health/db", tags=["Health"])
async def db_health():
    try:
        # Ping the database to verify connectivity
        collection.database.client.admin.command("ping")
        return {"status": "ok", "startup_error": DB_STARTUP_PING_ERROR}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database not reachable: {e}")


@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to API"}


router = APIRouter()


@router.get("/", tags=["Student"])
async def get_all_students():
    try:
        data = collection.find({"_id": {"$ne": None}})
        return all_students(list(data))  # ✅ convert cursor to list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.post("/", status_code=status.HTTP_201_CREATED, tags=["Student"])
async def create_Student(new_Student: Student):
    try:
        student_dict = new_Student.dict()
        student_dict["creation"] = int(datetime.timestamp(datetime.now()))
        student_dict["updated_at"] = None

        resp = collection.insert_one(student_dict)
        return {"id": str(resp.inserted_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.put("/{student_id}", tags=["Student"])
async def update_student(student_id: str, updated_student: Student):
    try:
        try:
            oid = ObjectId(student_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid task ID format")

        existing_doc = collection.find_one({"_id": oid})
        if not existing_doc:
            raise HTTPException(status_code=404, detail="Student data does not exist")

        # Only update fields provided by the client; protect immutable/internal fields
        student_dict = updated_student.dict(exclude_unset=True)
        student_dict.pop("creation", None)
        student_dict.pop("is_deleted", None)
        student_dict["updated_at"] = int(datetime.timestamp(datetime.now()))

        collection.update_one({"_id": oid}, {"$set": student_dict})
        return {"message": "Student data Updated Successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.delete("/{student_id}", status_code=status.HTTP_200_OK, tags=["Student"])
async def delete_student(student_id: str):
    try:
        try:
            oid = ObjectId(student_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid student ID format")

        # Physically delete the document from database
        result = collection.delete_one({"_id": oid})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Student data not found")
        
        return {"message": "Student data deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



app.include_router(router, prefix="/student")
