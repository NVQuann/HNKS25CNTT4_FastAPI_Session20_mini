from datetime import datetime
from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import *
from schemas import StudentCreate, StudentUpdate
from service import get_all_students,get_student_by_id,create_student,update_student

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error_name = "Error"
    if exc.status_code == 404:
        error_name = "Not Found"
    elif exc.status_code == 400:
        error_name = "Bad Request"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "data": None,
            "error": error_name,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "path": request.url.path
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Validation Error",
            "data": None,
            "error": exc.errors(),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "path": request.url.path
        }
    )

@app.get("/")
def home():
    return {
        "statusCode": 200,
        "message": "Student Management API is running",
        "data": None,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/"
    }


@app.get("/students")
def get_students(request: Request,keyword: str = None,class_id: int = None,db: Session = Depends(get_db)):
    students = get_all_students(
        db=db,
        keyword=keyword,
        class_id=class_id
    )

    return {
        "statusCode": 200,
        "message": "Get student list successfully",
        "data": students,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path
    }


@app.get("/students/{student_id}")
def get_student(student_id: int,request: Request, db: Session = Depends(get_db)):
    student = get_student_by_id(
        student_id,
        db
    )
    return {
        "statusCode": 200,
        "message": "Get student successfully",
        "data": student,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path
    }

@app.post("/students",status_code=201)
def add_student(student: StudentCreate,request: Request,db: Session = Depends(get_db)):
    result = create_student(
        student,
        db
    )
    return {
        "statusCode": 201,
        "message": "Create student successfully",
        "data": result,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path
    }

@app.put("/students/{student_id}")
def edit_student(student_id: int,student: StudentUpdate,request: Request,db: Session = Depends(get_db)):
    result = update_student(
        student_id,
        student,
        db
    )

    return {
        "statusCode": 200,
        "message": "Update student successfully",
        "data": result,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path
    }