from fastapi import FastAPI, APIRouter, HTTPException, status
from configurations import collection, DB_STARTUP_PING_ERROR
from models import Todo
from schemas import all_tasks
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


@router.get("/", tags=["Tasks"])
async def get_all_todos():
    try:
        data = collection.find({"is_deleted": False})
        return all_tasks(list(data))  # ✅ convert cursor to list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.post("/", status_code=status.HTTP_201_CREATED, tags=["Tasks"])
async def create_task(new_task: Todo):
    try:
        task_dict = new_task.dict()
        task_dict["is_deleted"] = False  # ✅ always set
        task_dict["creation"] = int(datetime.timestamp(datetime.now()))
        task_dict["updated_at"] = None

        resp = collection.insert_one(task_dict)
        return {"id": str(resp.inserted_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.put("/{task_id}", tags=["Tasks"])
async def update_task(task_id: str, updated_task: Todo):
    try:
        try:
            oid = ObjectId(task_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid task ID format")

        existing_doc = collection.find_one({"_id": oid, "is_deleted": False})
        if not existing_doc:
            raise HTTPException(status_code=404, detail="Task does not exist")

        # Only update fields provided by the client; protect immutable/internal fields
        task_dict = updated_task.dict(exclude_unset=True)
        task_dict.pop("creation", None)
        task_dict.pop("is_deleted", None)
        task_dict["updated_at"] = int(datetime.timestamp(datetime.now()))

        collection.update_one({"_id": oid}, {"$set": task_dict})
        return {"message": "Task Updated Successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")


@router.delete("/{task_id}", status_code=status.HTTP_200_OK, tags=["Tasks"])
async def delete_task(task_id: str):
    try:
        try:
            oid = ObjectId(task_id)
        except InvalidId:
            raise HTTPException(status_code=400, detail="Invalid task ID format")

        # Physically delete the document from database
        result = collection.delete_one({"_id": oid})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return {"message": "Task deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")



app.include_router(router, prefix="/tasks")
