from fastapi import FastAPI
import sqlite3
import os
from fastmcp import FastMCP
from pydantic import BaseModel
DB_PATH= os.path.join(os.path.dirname(__file__),"expenses.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

# app=FastMCP("Expense Tracker")
app=FastAPI(title="Expenses FastAPI")
def init_db():
    with sqlite3.connect(DB_PATH) as db:
         db.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)


init_db()

class Expenses(BaseModel):

    date: str
    amount : float
    category : str
    subcategory : str | None = ""
    note : str | None = ""


@app.post("/expenses")
def add_expenses(date, amount, category, subcategory="", note=""):
     '''Add a new expense entry to the database.'''
     with sqlite3.connect(DB_PATH) as db:
          
          cur=db.execute("INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
                     (date, amount, category, subcategory, note))
          print("added successfully")
          return { "status" : "ok" , "rowid" : cur.lastrowid}
     

@app.get("/expenses")
def list_expenses(start_date,end_date):
     
    '''List expense entries within an inclusive date range.'''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date)
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@app.get("/expenses/summary")
def summarize(start_date, end_date, category=None):
    '''Summarize expenses by category within an inclusive date range.'''
    with sqlite3.connect(DB_PATH) as c:
        query = (
            """
            SELECT category, SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
            """
        )
        params = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)

        query += " GROUP BY category ORDER BY category ASC"

        cur = c.execute(query, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

# @app.resource("expense://categories", mime_type="application/json")
def categories():
    # Read fresh each time so you can edit the file without restarting
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    app .run()










# import random
# from fastmcp import FastMCP

# mcp=FastMCP(name="Demo Server")

# @mcp.tool
# def roll_dice(n_dice:int=1)->list[int]:
#     '''Roll n_dice 6-faced dice and return the result '''

#     return [random.randint(1,6) for _ in range(n_dice) ]

# @mcp.tool
# def add_numbers(a:int,b:int)->int:
#     '''Add two numbers together'''

#     return a+b


# if __name__=="__main__":
#     mcp.run()