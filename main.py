# main.py

from typing import List, Dict, Union
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# ----------------------------------------------------------------------
# 1. КОНФІГУРАЦІЯ ТА СХОВИЩЕ (In-Memory Storage)
# ----------------------------------------------------------------------

# Ініціалізація додатку FastAPI
app = FastAPI(
    title="Клієнт API (Варіант 10)",
    description="Простий REST API для CRUD операцій з ресурсом 'Клієнт' в in-memory сховищі."
)

# In-Memory Сховище (Словник, де ключ - це ID, значення - об'єкт клієнта) [cite: 35]
data_store: Dict[int, dict] = {}
next_id: int = 1  # Простий лічильник для генерації ID [cite: 37, 38]

# ----------------------------------------------------------------------
# 2. МОДЕЛЬ ДАНИХ (Pydantic)
# ----------------------------------------------------------------------

class ClientBase(BaseModel):
    """Базова модель для вхідних даних (POST/PUT). Всі поля обов'язкові[cite: 67]."""
    name: str = Field(..., description="Повне ім'я клієнта.")
    email: str = Field(..., description="Електронна пошта.")
    phone: str = Field(..., description="Контактний телефон.")
    registrationDate: str = Field(..., description="Дата реєстрації (наприклад, 'YYYY-MM-DD').")

class ClientCreate(ClientBase):
    """Модель для створення - ідентична ClientBase."""
    pass

class ClientOut(ClientBase):
    """Модель для вихідних даних (відповіді), включає згенерований ID."""
    id: int = Field(..., description="Унікальний ідентифікатор клієнта.")

# ----------------------------------------------------------------------
# 3. КІНЦЕВІ ТОЧКИ (Endpoints) - Реалізація CRUD
# ----------------------------------------------------------------------

# --- C: Create ---
@app.post(
    "/api/clients",
    response_model=ClientOut,
    status_code=status.HTTP_201_CREATED,
    summary="Створити нового клієнта"
)
async def create_client(client_data: ClientCreate):
    """
    Створює новий ресурс 'Клієнт'.
    Сервер генерує унікальний ID[cite: 37].
    Виконується базова валідація даних[cite: 59].
    """
    global next_id
    
    # Pydantic (FastAPI) автоматично забезпечує валідацію (400 Bad Request) 
    
    new_client = client_data.model_dump()
    new_client["id"] = next_id
    data_store[next_id] = new_client
    
    next_id += 1
    
    # Повернення 201 Created з новоствореним об'єктом 
    return new_client


# --- R: Read (All) ---
@app.get(
    "/api/clients",
    response_model=List[ClientOut],
    status_code=status.HTTP_200_OK,
    summary="Отримати список усіх клієнтів"
)
async def read_all_clients():
    """Повертає масив усіх наявних клієнтів."""
    # Повернення 200 OK з масивом об'єктів 
    return list(data_store.values())


# --- R: Read (One) ---
@app.get(
    "/api/clients/{client_id}",
    response_model=ClientOut,
    status_code=status.HTTP_200_OK,
    summary="Отримати клієнта за ID"
)
async def read_client(client_id: int):
    """Повертає один ресурс 'Клієнт' за його унікальним id."""
    
    if client_id not in data_store:
        # Повернення 404 Not Found, якщо ресурс не знайдено 
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Клієнта з id={client_id} не знайдено."
        )
        
    # Повернення 200 OK із знайденим об'єктом 
    return data_store[client_id]


# --- U: Update ---
@app.put(
    "/api/clients/{client_id}",
    response_model=ClientOut,
    status_code=status.HTTP_200_OK,
    summary="Оновити існуючого клієнта"
)
async def update_client(client_id: int, client_data: ClientCreate):
    """
    Повністю оновлює існуючий ресурс 'Клієнт' за його id.
    Вимагає повного тіла об'єкта.
    """
    
    if client_id not in data_store:
        # Повернення 404 Not Found, якщо ресурс не знайдено 
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Клієнта з id={client_id} не знайдено."
        )
        
    # Pydantic (FastAPI) автоматично забезпечує валідацію (400 Bad Request) [cite: 57]

    updated_client = client_data.model_dump()
    updated_client["id"] = client_id  # Зберігаємо оригінальний ID
    data_store[client_id] = updated_client
    
    # Повернення 200 OK з оновленим об'єктом 
    return updated_client


# --- D: Delete ---
@app.delete(
    "/api/clients/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити клієнта за ID"
)
async def delete_client(client_id: int):
    """Видаляє ресурс 'Клієнт' за його унікальним id."""
    
    if client_id not in data_store:
        # Повернення 404 Not Found, якщо ресурс не знайдено 
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Клієнта з id={client_id} не знайдено."
        )
        
    del data_store[client_id]
    
    # Повернення 204 No Content (успішне видалення без тіла відповіді) 
    return

# ----------------------------------------------------------------------
# Запуск сервера: uvicorn main:app --reload
# Документація: http://127.0.0.1:8000/docs
# ----------------------------------------------------------------------