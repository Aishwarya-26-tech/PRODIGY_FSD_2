from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS employee
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT,
                  phone TEXT,
                  department TEXT,
                  salary REAL)''')
    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin":
            session['user'] = username
            return redirect('/dashboard')
        else:
            return "Invalid Credentials"

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    data = conn.execute("SELECT * FROM employee").fetchall()
    conn.close()

    return render_template('dashboard.html', employees=data)

# ---------------- ADD ----------------
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['email'],
            request.form['phone'],
            request.form['department'],
            request.form['salary']
        )

        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO employee (name,email,phone,department,salary) VALUES (?,?,?,?,?)", data)
        conn.commit()
        conn.close()

        return redirect('/dashboard')

    return render_template('add.html')

# ---------------- DELETE ----------------
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM employee WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/dashboard')

# ---------------- EDIT ----------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect('database.db')

    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['email'],
            request.form['phone'],
            request.form['department'],
            request.form['salary'],
            id
        )

        conn.execute("UPDATE employee SET name=?,email=?,phone=?,department=?,salary=? WHERE id=?", data)
        conn.commit()
        conn.close()

        return redirect('/dashboard')

    employee = conn.execute("SELECT * FROM employee WHERE id=?", (id,)).fetchone()
    conn.close()

    return render_template('edit.html', emp=employee)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)