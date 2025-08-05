import os

class Config:
    SQLALCHEMY_DATABASE_URI = 'postgresql://fuel_user:123456@localhost:5432/fuel_db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY ='67c86f886d0b30c355dbff5cd7a6ffcd72cc23210a0e9b623ecee0b75194ecf0'
