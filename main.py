from utilities import load_json, save_json, strong_password, hash_text, isOverdue, CATEGORIES, BREAKDOWN_RULES
import hashlib
import os
import json
from datetime import datetime
import dateparser
from flask import Flask, jsonify, request, flash, redirect, url_for, session

FILE_NAME = "tasks.txt"
USER_FILE = "users.json"
TASKS_FILE = "tasks.json"


app = Flask(__name__)
app.secret_key = "hho"

@app.route('/')
def home():
    return jsonify({"message": "Hello World"}), 200


@app.route('/status', methods=['GET'])
def status():
    return jsonify({"status": "ok"}), 200


@app.route('/register', methods=['GET','POST'])
def register():
    users = load_json(USER_FILE, {})

    if request.method == 'POST':
        username = request.form.get('username')
        password = input("password: ")
        securityQuestion = input("Security question (e.g your favorite color): ")
        securityAnswer = input("Answer to your security question (e.g green): ")

        if not strong_password(password):
            flash("weak password")

        if users:
            if username in users:
                flash("User already exists")
                return redirect(url_for('register'))
        
        users[username] = {
            "password": hash_text(password),
            "securityQuestion": hash_text(securityQuestion.lower()),
            "securityAnswer": hash_text(securityAnswer.lower())
        }

        save_json(USER_FILE, users)
        flash("Account created successfully.")
        return redirect('/login')

    return "register"


@app.route("/login", methods=['GET','POST'])
def login():
    if 'user' not in session:
        return redirect('/')
    users = load_json(USER_FILE, {})

    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users and hash_text(password) == users[username]["password"]:
            session['user'] = username
            flash("Login successful")
            return redirect('/')
        else:
            flash("Invalid credentials")
            return redirect(url_for("login"))

    return "login"


@app.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return redirect('/')


@app.route("/rest_password", methods=['GET', 'POST'])
def rest_password():
    if 'user' not in session:
        return redirect('/')
    
    users = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        username = request.form.get("username")
        security_question = request.form.get("security_question")
        security_answer = request.form.get("security_answer")

        if users:
            if username not in users:
                return "User not found."

        if users[username]["securityQuestion"] != hash_text(security_question) and users[username]["securityAnswer"] != hash_text(security_answer):
            return "Incorrect credentials"

        new_password = request.form.get("new_password")
        users[username]["password"] = hash_text(new_password)
        save_json(USER_FILE, users)

        return "Password reset successfully."
    
    return "rest password"


@app.route("/show_tasks", methods=['GET', 'POST'])
def show_tasks():
    if 'user' not in session:
        return redirect('/login')
    
    tasks = load_json(TASKS_FILE, {})
    
    if not tasks:
        return "Empty"
    
    for i, task in enumerate(tasks, 1):
        status = True if task["completed"] else False
        overdue = True if isOverdue(task) else False
        list_task = []
        list_task.append(task)
        return {
            "status": status,
            "task": list_task,
            "overdue": overdue
        }
 

@app.route("/add_tasks", methods=['GET', 'POST'])
def add_tasks():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})
    task = []

    if request.method == 'POST':
        title = request.form.get("title")
        priority = request.form.get("Priority").capitalize()
        if priority not in ["Low", "High", "Medium"]:
            priority = "Low"

        due_date = request.form.get("due_date")
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except:
            due_date = "No deadline"

        task.append({
            "title": title,
            "completed": False,
            "priority": priority,
            "due_date": due_date,
        })
        tasks[session['user']] = task

        save_json(TASKS_FILE, tasks)
        return"Task Add Successfully"
    
    return "add_tasks"


@app.route("/remove_task", methods=['GET', 'POST'])
def remove_task():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        try:
            index = int(request.form.get("index")) - 1
            removed = tasks.pop(index)
            save_json(TASKS_FILE, tasks)
            return f"{removed["title"]} was removed successfully"
        except:
            return "Invalid input."
        
    return "remove task"


@app.route("/edit_task", methods=['GET', 'POST'])
def edit_task():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        try:
            index = int(request.form.get("index ")) - 1
            newTitle = request.form.get("New_title")
            newPriority = request.form.get("New priority").capitalize()
            if newPriority not in ["Low", "High", "Medium"]:
                newPriority = tasks[index]["priority"]

            tasks[index]["title"] = newTitle
            tasks[index]["priority"] = newPriority
            save_json(tasks)
            return f"Task {index} is successfully updated"
        except:
            return "Invalid Input"
    return "edit task"
    

@app.route("/mark_task_completed", methods=['GET', 'POST'])
def mark_task_completed():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        try:
            index = int(request.form.get("index")) - 1
            tasks[index]["completed"] = True
            return "marked"
        except:
            return "Invalid Input"
    return "mark as complete"


@app.route("/stats", methods=['GET'])
def stats():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    return {
        "Total": total,
        "completed": completed
    }


@app.route("/search_tasks", methods=['GET', 'POST'])
def search_tasks():
    if 'user' not in session:
        return redirect('/')
    
    
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        keyword = request.form.get("Search keyword").lower()
        results = [task for task in tasks if keyword in task["title"].lower()]
        return results
    return "search for task"


@app.route("/clear_completed", methods=['GET'])
def clear_completed():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})
 
    tasks[:] = [task for task in tasks if not task["completed"]]
    save_json(tasks)
    return "Completed tasks successfully cleared"


@app.route("/predict_category", methods=['GET'])
def predict_category():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    for category, keyword in CATEGORIES.items():
        for word in keyword:
            if word in tasks[session['user']['title']]:
                return category
            
    return "General"
    
@app.route("/predict_priority", methods=['GET'])
def predict_priority():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    urgent_words = ['urgent', 'asap', 'immediately', 'tonight', 'today', 'tonight']

    if any(word in tasks[session['user']['title']] for word in urgent_words):
        return "High"
    
    if tasks[session['user']['due_date']] and tasks[session['user']['due_date']] != "No deadline":
        days_left = (tasks[session['user']['due_date']] - datetime.now()).days

    if days_left <= 1:
        return "High"
    elif days_left <= 3:
        return "Medium"
    
    return "Low"


@app.route("/parse_natura", methods=['GET'])
def parse_natural_task():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    parsed_date = dateparser.parse(tasks[session['user']], settings={'PREFER_DATES_FROM': 'future'})

    title = tasks[session['user']]['title']
    due = tasks[session['user']]['due_date']

    if parsed_date:
        due = parsed_date.strftime("%Y-%m-%d")
        text = text.replace(parsed_date.strftime("%Y"), "").strip()

    category = redirect('/predict_category')
    priority = redirect('/predict_priority')

    return {
        "title": title,
        "due": due,
        "category": category,
        "priority": priority,
        "completed": False
    }


@app.route("/recommend_task", methods=['GET'])
def recommend_task():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})
    
    pending = [task for task in tasks[session['user']] if not task['completed']]

    def score(task):
        score = 0
        if task['priority'] == "High":
            score += 3
        elif task['priority'] == "Medium":
            score += 2
        
        if task['due_date'] and task['due_date'] != "No deadline":
            due = datetime.strptime(task["due_date"], "%Y-%m-%d")
            days_left = (due - datetime.now()).days
            score += max(0, 5 - days_left)
        
        return score
    
    if not pending:
        return None
    
    # return score(pending)
    task = [task['title'] for task in pending if score(task) <= 3]

    return task


@app.route("/breakdown_task", methods=['GET'])
def breakdown_task():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    for keyword, steps in BREAKDOWN_RULES.items():
        if keyword in tasks[session['user']]['title']:
            return steps
        return ["Break tesk in smaller steps"]


@app.route("/chatbot_response", methods=['GET', 'POST'])
def chatbot_response():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        msg = request.form.get('message')

        if "what should" in msg or next in msg:
            task = redirect('/recommend_task')
            return f"You should work on: {task[0] if task else "No pending tasks 🥳"}"
        
        if "overdue" in msg:
            overdue = [task for task in tasks[session['user']] if not task['completed'] and task['due_date'] and datetime.strftime(task['due_date'], "%Y-%m-%d") < datetime.now()]
            return f"You have {len(overdue)} overdue tasks."
        
        return " I can help you manage tasks 😊"


@app.route("/detect_burnout", methods=['GET', 'POST'])
def detect_burnout():
    if 'user' not in session:
        return redirect('/')
    
    tasks = load_json(TASKS_FILE, {})
    overdue = 0
    completed = 0

    for task in tasks:
        if task["completed"]:
            completed += 1
        elif task['due_date']:
            due = datetime.strftime(task['due_date'], "%Y-%m-%d")
            if due < datetime.now():
                overdue += 1
    
    if overdue >= 3 and completed == 0:
        return "⚠️ You may be overloaded. Consider postponing low-priority tasks."
    
    return None
if __name__ == '__main__':
    app.run(debug=True)