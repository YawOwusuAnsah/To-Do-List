from utilities import load_json, save_json, strong_password, hash_text, isOverdue
import hashlib
import os
import json
from datetime import datetime
from flask import Flask, jsonify, request, flash, redirect, url_for

FILE_NAME = "tasks.txt"
USER_FILE = "users.json"
TASKS_FILE = "tasks.json"

app = Flask(__name__)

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
            "securityQuestion": hash_text(securityQuestion),
            "securityAnswer": hash_text(securityAnswer)
        }

        save_json(USER_FILE, users)
        flash("Account created successfully.")
        return redirect('/')

    return "register"

@app.route("/login", methods=['GET','POST'])
def login():
    users = load_json(USER_FILE, {})

    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users and hash_text(password) == users[username]["password"]:
            flash("Login successful")
            return redirect('/')
        else:
            flash("Invalid credentials")
            return redirect(url_for("login"))

    return "login"

@app.route("/rest_password", methods=['GET', 'POST'])
def rest_password():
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
    tasks = load_json(TASKS_FILE, {})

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

        tasks.append({
            "title": title,
            "completed": False,
            "priority": priority,
            "due_date": due_date,
        })
        save_json(TASKS_FILE, tasks)
        return"Task Add Successfully"
    
    return "add_tasks"


@app.route("/remove_task", methods=['GET', 'POST'])
def remove_task():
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
    tasks = load_json(TASKS_FILE, {})

    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    return {
        "Total": total,
        "completed": completed
    }


@app.route("/search_tasks", methods=['GET', 'POST'])
def search_tasks():
    tasks = load_json(TASKS_FILE, {})

    if request.method == 'POST':
        keyword = request.form.get("Search keyword").lower()
        results = [task for task in tasks if keyword in task["title"].lower()]
        return results
    return "search for task"


@app.route("/clear_completed", methods=['GET'])
def clear_completed():
    tasks = load_json(TASKS_FILE, {})

    tasks[:] = [task for task in tasks if not task["completed"]]
    save_json(tasks)
    return "Completed tasks successfully cleared"


if __name__ == '__main__':
    app.run(debug=True)