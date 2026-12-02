import os
from contextlib import asynccontextmanager
from datetime import date
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

def connect():
    return psycopg.connect(os.environ['DATABASE_URL'], row_factory=dict_row)

@asynccontextmanager
async def lifespan(app):
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS habits (id SERIAL PRIMARY KEY, name TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS checkins (habit_id INT REFERENCES habits(id) ON DELETE CASCADE, day DATE, PRIMARY KEY(habit_id, day))')
    yield

app = FastAPI(title='Habit Tracker', lifespan=lifespan)

class Habit(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class Checkin(BaseModel):
    day: date

def require(row):
    if row is None:
        raise HTTPException(404, 'Habit not found')
    return row

@app.get('/health')
def health():
    with connect() as db:
        db.execute('SELECT 1')
    return {'status': 'ok'}

@app.get('/habits')
def list_habits():
    with connect() as db:
        return db.execute('SELECT * FROM habits ORDER BY id').fetchall()

@app.post('/habits', status_code=201)
def create(habit: Habit):
    with connect() as db:
        return db.execute('INSERT INTO habits(name) VALUES (%s) RETURNING *', (habit.name,)).fetchone()

@app.get('/habits/{habit_id}')
def get(habit_id: int):
    with connect() as db:
        return require(db.execute('SELECT * FROM habits WHERE id=%s', (habit_id,)).fetchone())

@app.put('/habits/{habit_id}')
def update(habit_id: int, habit: Habit):
    with connect() as db:
        return require(db.execute('UPDATE habits SET name=%s WHERE id=%s RETURNING *', (habit.name, habit_id)).fetchone())

@app.delete('/habits/{habit_id}', status_code=204)
def delete(habit_id: int):
    with connect() as db:
        require(db.execute('DELETE FROM habits WHERE id=%s RETURNING id', (habit_id,)).fetchone())

@app.post('/habits/{habit_id}/checkins')
def checkin(habit_id: int, check: Checkin):
    with connect() as db:
        require(db.execute('SELECT id FROM habits WHERE id=%s', (habit_id,)).fetchone())
        db.execute('INSERT INTO checkins VALUES (%s,%s) ON CONFLICT DO NOTHING', (habit_id, check.day))
    return {'habit_id': habit_id, 'day': check.day, 'completed': True}
