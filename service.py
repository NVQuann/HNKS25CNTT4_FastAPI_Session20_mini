from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models import Student, Classroom
from schemas import StudentCreate, StudentUpdate


def get_all_students(db: Session,keyword: str = None,class_id: int = None):
    query = db.query(Student)
    if keyword:
        query = query.filter(
            or_(
                Student.student_code.ilike(f"%{keyword}%"),
                Student.full_name.ilike(f"%{keyword}%"),
                Student.email.ilike(f"%{keyword}%")
            )
        )
    if class_id:
        query = query.filter(Student.class_id == class_id)

    return query.all()


def get_student_by_id(student_id: int,db: Session):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return student


def create_student(data: StudentCreate,db: Session):
    classroom = db.query(Classroom).filter(Classroom.id == data.class_id).first()
    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Classroom not found"
        )
    if classroom.status.lower() != "active":
        raise HTTPException(
            status_code=400,
            detail="Classroom is inactive"
        )

    total_student = db.query(Student).filter(Student.class_id == data.class_id).count()

    if total_student >= classroom.max_students:
        raise HTTPException(
            status_code=400,
            detail="Classroom is full"
        )

    code_exists = db.query(Student).filter(Student.student_code == data.student_code).first()
    if code_exists:
        raise HTTPException(
            status_code=400,
            detail="Student code already exists"
        )

    email_exists = db.query(Student).filter(Student.email == data.email).first()

    if email_exists:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_student = Student(**data.model_dump())
    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)
        return new_student

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Duplicate data"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database Error"
        )


def update_student(student_id: int,data: StudentUpdate,db: Session):
    student = db.query(Student).filter(Student.id == student_id).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    update_data = data.model_dump(exclude_unset=True)

    if "student_code" in update_data:

        code = db.query(Student).filter(Student.student_code == update_data["student_code"],Student.id != student_id).first()
        if code:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    if "email" in update_data:
        email = db.query(Student).filter(Student.email == update_data["email"],Student.id != student_id).first()

        if email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    if "class_id" in update_data:

        classroom = db.query(Classroom).filter(Classroom.id == update_data["class_id"]).first()

        if classroom is None:
            raise HTTPException(
                status_code=404,
                detail="Classroom not found"
            )

        if classroom.status.lower() != "active":
            raise HTTPException(
                status_code=400,
                detail="Classroom is inactive"
            )

        total_student = db.query(Student).filter(Student.class_id == classroom.id,Student.id != student.id).count()
        
        if total_student >= classroom.max_students:
            raise HTTPException(
                status_code=400,
                detail="Classroom is full"
            )

    for key, value in update_data.items():
        setattr(student, key, value)

    try:
        db.commit()
        db.refresh(student)
        return student

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database Error"
        )