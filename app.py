from flask import Flask , render_template , redirect , session , request
from flask_session import Session
import datetime
from werkzeug.security import generate_password_hash as hash_pass , check_password_hash as check_pass
from cs50 import SQL
db = SQL("sqlite:///tasks_data.db")
app = Flask(__name__)
app.config['SESSION_TYPE'] = 'filesystem'
app.secret_key = 'task_sescret_1_key'
Session(app)

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')
    user_tasks = db.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY  created_at DESC", session['user_id'])
    return render_template("index.html", tasks = user_tasks)

@app.route('/register', methods = ['POST','GET'])
def register():
    if request.method == 'POST':
        
        name = request.form.get("username")
        if not name :
            session['user_error'] = 'Forget name !'
            return redirect('/error')
        password = request.form.get("password")
        if not password :
            session['user_error'] = 'Forget password !'
            return redirect('/error')

        confirm = request.form.get("confirmation")
        if not confirm :
            session['user_error'] = 'Forget confirmation password !'
            return redirect('/error')
        
        if password != confirm :
            session['user_error'] = 'Password not like the confirmation'
            return redirect('/error') 
        
        users = db.execute("SELECT username FROM users WHERE username = ?",name)
        if len(users)!= 0:
            session['user_error'] = 'username already token try again'
            return redirect('/error')
        
        hash_password_user= hash_pass(password)
        user_id =db.execute("INSERT INTO users(username , hash) VALUES(?,?)", name , hash_password_user)
        session['user_id'] = user_id
        session['username'] = name
        return redirect('/')
    else:
        return render_template("register.html")

@app.route('/login', methods = ['POST','GET'])
def login():
    if request.method == 'POST' :
        name = request.form.get("username")
        if not name :
            session['user_error'] = 'Enter name !'
            return redirect('/error')
        
        password = request.form.get("password")

        if not password :
            session['user_error'] = 'Enter password !'
            return redirect('/error')
        user_info = db.execute("SELECT * FROM users WHERE username = ? ", name)
        if len(user_info) == 0:
            session['user_error'] = 'username not found please register'
            return redirect('/error')
        if not check_pass(user_info[0]['hash'], password) :
            session['user_error'] = 'Invalid password'
            return redirect('/error')
        session['user_id'] = user_info[0]['id']
        session['username'] = name

        return redirect('/')
    else:
        return render_template("login.html")



@app.route('/add',methods = ['POST','GET'])

def add():
    if 'user_id' not in session:
        return redirect('/login')
    if request.method == 'POST':
        proirty_list = ['High','Medium','Low']
        title = request.form.get("title")
        if not title :
            session['user_error'] = 'Enter task'
            return redirect('/error')
        proirty = request.form.get("priority")
        if not proirty :
            session['user_error'] = 'Enter priority'
            return redirect('/error')
        if proirty not in proirty_list:
            session['user_error'] = 'Invalid priority'
            return redirect('/error')
        if request.form.get('due_date'):
            time_task = request.form.get("due_date")
            db.execute("INSERT INTO tasks(user_id , title , priority , due_date) VALUES(?,?,?,?)",session['user_id'],title , proirty, time_task)
        else:
            db.execute("INSERT INTO tasks(user_id , title , priority) VALUES(?,?,?)",session['user_id'],title , proirty)
        return redirect('/')
    else:
        return render_template("add.html")

@app.route('/complete/<int:task_id>',methods=['POST'])
def complete(task_id):
    if 'user_id' not in session:
        return redirect("/login")
    tasks = db.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?",task_id , session['user_id'])
    if len(tasks) == 0 :
        session['user_error'] = "Task not found or access denied"
        return redirect('/error')
    else:
        db.execute("UPDATE tasks SET status = 'completed' WHERE id = ?",task_id)
        return redirect('/')
    


@app.route('/edit/<int:task_id>' , methods = ['POST','GET'])
def edit(task_id):
    if 'user_id' not in session:
        return redirect("/login")
    if request.method == 'POST':
        proirty_list = ['High','Medium','Low']
        title = request.form.get("title")
        if not title :
            session['user_error'] = 'Enter task'
            return redirect('/error')
        proirty = request.form.get("priority")
        if not proirty :
            session['user_error'] = 'Enter priority'
            return redirect('/error')
        if proirty not in proirty_list:
            session['user_error'] = 'Invalid priority'
            return redirect('/error')
        due_date = request.form.get("due_date") if request.form.get("due_date") else None
        db.execute("UPDATE tasks SET title = ? , priority = ? , status = 'pending' , due_date = ?   WHERE id = ? AND user_id = ?",title , proirty,due_date,task_id, session['user_id'])
        return redirect('/')
    else:
        user_info = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ? " , task_id , session['user_id'])
        if len(user_info) == 0 :
            session['user_error'] = "Task not found or access denied"
            return redirect('/error')
        return render_template("edit.html",tasks = user_info) 



@app.route('/delete/<int:task_id>' , methods = ['POST'])
def delete(task_id):
    if 'user_id' not in session:
        return redirect("/login")
    user_info = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ? " , task_id , session['user_id'])
    if len(user_info) == 0 :
        session['user_error'] = "Task not found or access denied"
        return redirect('/error') 
    if request.method == 'POST':
        db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ? ",task_id,session['user_id'])
        return redirect('/')
            


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')





@app.route('/error')
def apolgy():
    error_msg = session.pop('user_error', 'Unknown error')
    return render_template('apolgy.html' , message = error_msg)
