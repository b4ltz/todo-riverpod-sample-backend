from pydantic import BaseModel

class ReadTodo(BaseModel):
    id: int
    title: str
    description: str
    is_completed: int

    class Config:
        orm_mode = True
        
class CreateTodo(BaseModel):
    title: str
    description: str
    
class UpdateTodo(BaseModel):
    title: str | None = None
    description: str | None = None
    is_completed: int | None = None
