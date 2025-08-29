from database import Database
from databaseUsers import DatabaseUsers, User
from file_format import FileFormat
from werkzeug.security import generate_password_hash
from pydantic_file import Register_important, Add_homework_important, Only_user, Lines
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import uvicorn

app = FastAPI()
db_homework = Database()
db_users = DatabaseUsers()
file = FileFormat()
security = HTTPBasic()

def get_current_user(credentials: HTTPBasicCredentials = Depends(security)): 
    user = db_users.search_user_by_username(credentials.username)
    if not user:
        raise HTTPException(status_code=501,detail="Неверные учетные данные")
    if not user.check_password(credentials.password):
        raise HTTPException(
            status_code=401, detail="Неверные учетные данные")
    return user


def check_user_access(username, current_user):
    if current_user.user_name != username:
        raise HTTPException(status_code=403,detail="Доступ запрещен. Можно просматривать только свои данные")

@app.post('/register', status_code=201)
async def register(register_data: Register_important):
    search_user = db_users.search_user_by_username(register_data.username)
    if search_user:
        raise HTTPException(status_code=409, detail="Пользователь уже существует")
    password_hash = generate_password_hash(register_data.password)
    registration = db_users.register_user(register_data.username, password_hash) 
    if registration:
        return {"message": "Пользователь успешно зарегистрирован"}
    raise HTTPException(status_code=500, detail="Ошибка регистрации")

@app.post('/login', status_code=200)
def login(login_data: Register_important):
    user_data = db_users.search_user_by_username(login_data.username)
    if not user_data:
        raise HTTPException(status_code=401,detail="Пользователь не найден")
    user = User()
    user.id = user_data[0]
    user.user_name = user_data[1]
    user.password_hash = user_data[2]
    if user.check_password(login_data.password):
        return {
            "message": "Успешный вход", 
            "user_id": user.id, 
            "username": user.user_name
            }
    else:
        raise HTTPException(status_code=401,detail="Неверные учетные данные")

@app.post('/work', status_code=201)
def add_house_work(homework_data: Add_homework_important,
    current_user: User = Depends(get_current_user)
):
    check_user_access(homework_data.username, current_user)
    db_homework.add_homework(homework_data.username, homework_data.housework)
    return {'message': 'Задание добавлено'}

@app.get('/work/{username}', status_code=200)
def search_by_username(username: Only_user, current_user: User = Depends(get_current_user)):
    check_user_access(username, current_user)
    
    tasks = db_homework.search_all(username)
    result = []
    for task in tasks:
        result.append({
            'id': task[0],
            'user_name': task[1],
            'house_work': task[2]
        })
    return result


@app.get('/work/{username}', status_code=200)
def search_by_username(username, current_user: User = Depends(get_current_user)):
    check_user_access(username, current_user)
    
    tasks = db_homework.search_all(username)
    result = []
    for task in tasks:
        result.append({
            'id': task[0],
            'user_name': task[1],
            'house_work': task[2]
        })
    return result

@app.get('/work/{username}/{query_housework}/search_by_housework', status_code=200)
def search_with_username_and_housework(username, query_housework, current_user: User = Depends(get_current_user)):
    check_user_access(username, current_user)
    tasks = db_homework.search_with_user_and_text(username, query_housework)
    result = []
    for task in tasks:
        result.append({
            'id': task[0],
            'user_name': task[1],
            'house_work': task[2]
        })
    return result


@app.post('/work/<username>/delete_all',status_code=200)
def delete_all_by_username(username, current_user: User = Depends(get_current_user)):
    check_user_access(username, current_user)
    db_homework.delete_all(username)
    return {'message': 'Задания успешно удалены'}


@app.post('/work/write_to_csv', status_code=201)
def write_to_csv(lines:Lines):
    if not lines:
        raise HTTPException(status_code=400,detail="Требуется lines для добавления в базу")
    file.write_to_csv(lines)
    return {'message': 'Задание добавлено'}


@app.post('/work/write_to_xlsx', status_code= 201)
def write_to_xlsx(lines: Lines):
    if not lines:
        raise HTTPException(status_code=400,detail="Требуется lines для добавления в базу")
    file.write_to_xlsx(lines)
    return {'message': 'Задание добавлено'}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
