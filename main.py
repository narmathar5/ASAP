from fastapi import FastAPI, HTTPException, Query, Body, Path
from pydantic import BaseModel, ConfigDict, Field
from starlette import status
from database import *
import bcrypt
import sqlite3

app = FastAPI()

# Create table
create_table()

# GET ROOT
@app.get("/")
def read_root():
    return {"message": "Welcome to Narmatha's FastAPI app!"}

# GET NO PARAM
@app.get("/tables")
def get_tables():
    return get_all_db_tables()

# GET Query Method
@app.get("/query_table_info_query_param", status_code=status.HTTP_201_CREATED)
def get_users(limit: int = Query(10, description="Number of users to return, max 100")):
    try:
        if limit > 100:
            limit = 100  # enforce maximum
        return get_table_data(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# GET Path - Dynamic Variable Method
@app.get("/query_table_info_dyn_var_path_param/{limit}")
def get_users(limit: int = Path(gt=0)):
    try:
        if limit > 100:
            limit = 100  # enforce maximum
        return get_table_data(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# POST Query Method
@app.post("/add_users_query_param")
def add_user(
    user_id: str = Query(..., description="Unique user ID"),
    user_name: str = Query(..., description="User name"),
    user_password: str = Query(..., description="User password")
):
    try:
        create_user(user_id, user_name, user_password)
        return {"message": f"User '{user_id}' created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# POST Body Method
@app.post("/add_users_body_param")
def add_user(new_user=Body()):
    try:
        create_user(
            new_user["user_id"],
            new_user["user_name"],
            new_user["user_password"]
        )
        return {"message": f"User '{new_user['user_id']}' created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
class UserCreate(BaseModel):
    user_id: str = Field(..., min_length=3)
    user_name: str
    user_password: str = Field(..., min_length=6)

    model_config = ConfigDict(extra="forbid")

# POST Pydantic Model
@app.post("/add_users_pydantics_param")
def add_user(new_user: UserCreate):
    try:
        create_user(
            new_user.user_id,
            new_user.user_name,
            new_user.user_password
        )
        return {"message": f"User '{new_user.user_id}' created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# PUT Query Method
@app.put("/update_password_query_param")
def update_user_password(
    user_id: str = Query(..., description="Unique user ID"),
    user_password: str = Query(..., description="New user password")
):
    try:
        update_password(user_id, user_password)
        return {"message": f"Password for user '{user_id}' updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# DELETE Query Method
@app.delete("/delete_user_query_param")
def delete_user(
    user_id: str = Query(..., description="Unique user ID")
):
    try:
        delete_user_data(user_id)
        return {"message": f"User '{user_id}' deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))