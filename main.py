from fastapi import FastAPI,HTTPException
from sqlalchemy.orm import Session
from fastapi.params import Depends
from database import SessionLocal, engine
from schema import ReadTodo, CreateTodo, UpdateTodo
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}

@app.get("/todos/", response_model=list[ReadTodo])
def read_todos(q: str | None, db: Session = Depends(get_db)):
    query = db.query(models.Todo)

    if q:
        query = query.filter(models.Todo.title.ilike(f"%{q}%"))
    return query.all()

@app.post("/todos/", response_model=ReadTodo)
def create_todo(todo: CreateTodo, db: Session = Depends(get_db)):
    todo_model = models.Todo(title=todo.title, description=todo.description)
    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)
    return todo_model


@app.put("/todos/{todo_id}", response_model=ReadTodo)
def update_todo(todo_id: int, todo: UpdateTodo, db: Session = Depends(get_db)):
    todo_model = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo_model:
        raise HTTPException(status_code=404, detail=f"Todo with id {todo_id} not found")

    todo_model.title = todo.title
    todo_model.description = todo.description
    todo_model.is_completed = todo.is_completed
    db.commit()
    db.refresh(todo_model)
    return todo_model

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo_model = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo_model:
        raise HTTPException(status_code=404, detail=f"Todo with id {todo_id} not found")

    db.delete(todo_model)
    db.commit()
    return {"detail": f"Todo with id {todo_id} deleted"}