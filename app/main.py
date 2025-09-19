from typing import Union
from fastapi import FastAPI, status, HTTPException, Response, Request
from pydantic import BaseModel
from typing import Optional
import psycopg as pg
import time



app = FastAPI()


class Post(BaseModel):
    title : str
    content : str
    published : bool = True
    # created_at : 


# Database connection
while True:
    try :
        conn = pg.connect(host="localhost", 
                        dbname="fastapi", 
                        user="postgres")
        
        cursor = conn.cursor()
        print("database connection succesful")
        break
    except Exception as e:
        print(e)
        time.sleep(2)


# Root
@app.get("/")
def read_root():
    return {"Message": "Hello World!"}


# Create a post / posts
@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_posts(post : Post):
    cursor.execute("""INSERT INTO posts (title, content, published) 
                   VALUES (%s, %s, %s) RETURNING * """, 
                   (post.title, post.content, post.published))
    
    new_post = cursor.fetchone()
    conn.commit()

    return {"data" : new_post}


# Get all posts
@app.get("/posts")
def get_posts():
    cursor.execute("""SELECT * FROM posts""")
    posts = cursor.fetchall()
    
    return {"data": posts}


# Get post by id
@app.get("/posts/{id}")
def get_post(id: int):
    cursor.execute("""SELECT * FROM posts WHERE id = %s""",
                   (id,))
    post = cursor.fetchone()
    if not post :
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id : {id} was not found")
    return {"post_details" : post}


# Delete a post
@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    cursor.execute("""DELETE FROM posts WHERE id = %s RETURNING *""", (id,))
    deleted_post = cursor.fetchone()
    conn.commit()

    if deleted_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"Post with id: {id} does not exist.")
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)
    

# Update a post
@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    cursor.execute("""UPDATE posts SET title=%s, content=%s, published=%s 
                   WHERE id=%s RETURNING *""", 
                   (post.title, post.content, post.published, id))
    
    updated_post = cursor.fetchone()

    conn.commit()

    if updated_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail="Post with id: {id} does not exist.")
    
    return {"updated_post": updated_post}