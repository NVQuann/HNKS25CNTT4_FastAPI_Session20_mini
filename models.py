from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Classroom(Base):
    __tablename__ = "classrooms"
    id = Column(Integer, primary_key=True, index=True)
    class_code = Column(String(20), unique=True, nullable=False)
    class_name = Column(String(100), nullable=False)
    max_students = Column(Integer, nullable=False)
    status = Column(String(20), default="active")
    students = relationship("Student",back_populates="classroom")


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(20), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    class_id = Column(Integer,ForeignKey("classrooms.id"),nullable=False)
    classroom = relationship("Classroom",back_populates="students")
    enrollments = relationship("Enrollment",back_populates="student")


class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True)
    course_name = Column(String(100), nullable=False)
    enrollments = relationship("Enrollment",back_populates="course")


class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer,ForeignKey("students.id"))
    course_id = Column(Integer,ForeignKey("courses.id"))
    student = relationship("Student",back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    profile = relationship("UserProfile",back_populates="user",uselist=False)


class UserProfile(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True)
    address = Column(String(255))
    user_id = Column(Integer,ForeignKey("users.id"),unique=True)
    user = relationship("User",back_populates="profile")