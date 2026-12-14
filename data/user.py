from database import connect_db
from auth import authenticate_user
import os

def login():
    connect_db()
    authenticate_user()