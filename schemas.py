def individual_data(todo):
    return {
        "id": str(todo.get("_id")),
        "title": todo.get("title", ""),
        "description": todo.get("description", ""),
        "status": todo.get("status", False),
        "creation": todo.get("creation"),
        "updated_at": todo.get("updated_at"),
    }


def all_tasks(todos):
    return [individual_data(todo) for todo in todos]
