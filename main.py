from fastmcp import FastMCP
import sqlite3


mcp = FastMCP(name='Expense Tracker')

DB_PATH = 'expense.db'

def init_db():
    command =''' CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    subcategory TEXT DEFAULT '',
                    note TEXT DEFAULT ''
                    )
                    '''
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(command)
    conn.commit()
    conn.close()


@mcp.tool
def add_expense(date: str, amount: float, category: str, subcategory: str='', note: str =''):
    '''Add new expense to the database'''
    command = '''INSERT INTO expenses (date, amount, category, subcategory, note) VALUES (?,?,?,?,?)'''
    conn= sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cur = cursor.execute(command,(date, amount, category, subcategory, note))
    conn.commit()
    conn.close()

    return {'status': 'success', 'id': cur.lastrowid}


@mcp.tool
def list_expenses(start_date, end_date):
    '''List all the expenses from the database within a specified date range'''
    command = '''SELECT * from expenses where date between ? and ? ORDER BY id ASC'''
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(command,(start_date, end_date))
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    final_records = [dict(zip(columns, row)) for row in rows]
    conn.close()


    return final_records


@mcp.tool
def summarize_expense(start_date, end_date, category=None):
    '''Summarize expenses by category within a specified date range'''
    conn= sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    command = '''SELECT category, sum(amount) as total_amount from expenses where date between ? and ?'''
    params = [start_date, end_date]

    if category:
        command +=' and category=?'
        params.append(category)
    
    command+= ' group by category order by total_amount ASC'

    cursor.execute(command, params)
    rows = cursor.fetchall()

    columns = [desc[0] for desc in cursor.description]
    final_records = [dict(zip(columns, row) for row in rows)]
    conn.close()
    return final_records


@mcp.tool
def edit_expense(category, date, amount):
    '''Edit an existing expense amount identified by category and date'''

    conn= sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    command = '''update expenses set amount=? where category=? and date=?'''
    params = [amount, category, date]

    cursor.execute(command, params)
    conn.commit()

    conn.close()
    return {'status': 'success'}


    
init_db()

if __name__ == "__main__":
    mcp.run()
