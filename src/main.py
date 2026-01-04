from typing import List

from fastapi import FastAPI, Body, HTTPException, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from database.orm import ToDo
from database.repository import find_select_todos, find_todo_by_todo_id, save_todo, update_todo, delete_todo
from schema.request import CreateToDoRequest
from schema.response import ToDoListSchema, ToDoSchema

app = FastAPI()


@app.get("/")
def health_check_handler():
    return {"ping": "pong"}


todo_data = {
    1: {
        "id": 1,
        "contents": "실전! FastAPI Section 1",
        "is_done": True
    },
    2: {
        "id": 2,
        "contents": "실전! FastAPI Section 2",
        "is_done": False
    },
    3: {
        "id": 3,
        "contents": "실전! FastAPI Section 3",
        "is_done": False
    }
}


@app.get("/todos", status_code=200)
def get_todos_handler(
        order: str | None = None,
        session: Session = Depends(get_db)
) -> ToDoListSchema:
    todos: List[ToDo] = find_select_todos(session=session)

    if order == "DESC":
        return ToDoListSchema(todos=[ToDoSchema.model_validate(todo) for todo in todos[::-1]])
    return ToDoListSchema(todos=[ToDoSchema.model_validate(todo) for todo in todos])


@app.get("/todos/{todo_id}", status_code=200)
def get_todo_handler(
        todo_id: int,
        session: Session = Depends(get_db)
) -> ToDoSchema:
    todo = find_todo_by_todo_id(session=session, todo_id=todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo Not Found")

    return ToDoSchema.model_validate(todo)


@app.post("/todos", status_code=201)
def post_todo_handler(
        request: CreateToDoRequest,
        session: Session = Depends(get_db)
) -> ToDoSchema:
    todo: ToDo = ToDo.create(request=request)
    todo = save_todo(session=session, todo=todo)
    return ToDoSchema.model_validate(todo)


@app.patch("/todos/{todo_id}", status_code=200)
def patch_todo_handler(
        todo_id: int,
        is_done: bool = Body(..., embed=True),
        session: Session = Depends(get_db)
) -> ToDoSchema:
    todo: ToDo | None = find_todo_by_todo_id(session=session, todo_id=todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo Not Found")

    todo.done() if is_done else todo.undone()
    todo = update_todo(session=session, todo=todo)
    return ToDoSchema.model_validate(todo)



@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo_handler(
        todo_id: int,
        session: Session = Depends(get_db)
):
    todo = find_todo_by_todo_id(session=session, todo_id=todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo Not Found")

    delete_todo(session=session, todo_id=todo_id)
