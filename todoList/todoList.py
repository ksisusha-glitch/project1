from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for, current_app
)
from werkzeug.exceptions import abort

from todoList.db import get_db

bp = Blueprint('todoList', __name__)

def get_task(id):
    db = get_db()
    task = db.execute(
        'SELECT * FROM task WHERE id = ?', 
        (id,)
    ).fetchone()
    if task is None:
        abort(404, f"Task id {id} doesn't exist.")
    return task;

@bp.route('/')
def index():
    db = get_db()

    status = request.args.get('status', 'all')

    priority = request.args.get('priority', 'all')

    sort = request.args.get('sort', 'due_asc')

    query = 'SELECT * FROM task WHERE 1 = 1'
    params = []

    if status == 'completed':
        query += ' AND completed = 1'
    elif status == 'active':
        query += ' AND completed = 0'

    if priority != 'all':
        query += ' AND priority = ?'
        params.append(int(priority))

    if sort == 'due_asc':
        query += ' ORDER BY due_date ASC'
    elif sort == 'due_desc':
        query += ' ORDER BY due_date DESC'
    elif sort == 'prior_asc':
        query += ' ORDER BY priority ASC'
    elif sort == 'prior_desc':
        query += ' ORDER BY priority DESC'
    else:
        query += ' ORDER BY due_date ASC'

    tasks = db.execute(query, params).fetchall()
    return render_template('todoList/index.html', 
                           tasks=tasks,
                           current_status=status, 
                           current_priority=priority, 
                           current_sort=sort)
    
@bp.route('/create', methods=('GET', 'POST'))
def create():
    if request.method == 'POST':
        description = request.form['description']
        due_date = request.form['due_date']
        priority = request.form['priority']
        
        error = None
        if not description:
            error = 'Описание обязательно.'
        elif not priority.isdigit() or int(priority) not in range(1,6):
            error = 'Приоритет должен быть числом от 1 до 5.'

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                'INSERT INTO task (description, due_date, priority) VALUES (?, ?, ?)',
                (description, due_date, int(priority))
            )
            db.commit()
            flash('Задача добавлена.')
            return redirect(url_for('todoList.index'))

    return render_template('todoList/create.html')

@bp.route('/<int:id>/update', methods=('GET', 'POST'))
def update(id):
    task = get_task(id)

    if request.method == 'POST':
        description = request.form['description']
        due_date = request.form['due_date']
        priority = request.form['priority']

        error = None
        if not description:
            error = 'Описание обязательно.'
        elif not priority.isdigit() or int(priority) not in range(1,6):
            error = 'Приоритет должен быть от 1 до 5.'

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                'UPDATE task SET description = ?, due_date = ?, priority = ? WHERE id = ?',
                (description, due_date, int(priority), id)
            )
            db.commit()
            flash('Задача обновлена.')
            return redirect(url_for('todoList.index'))

    return render_template('todoList/update.html', task=task)

@bp.route('/<int:id>/delete', methods=('POST',))
def delete(id):
    get_task(id)
    db = get_db()
    db.execute('DELETE FROM task WHERE id = ?', (id,))
    db.commit()
    flash('Задача удалена.')
    return redirect(url_for('todoList.index'))

@bp.route('/<int:id>/toggle', methods=('POST',))
def toggle(id):
    task = get_task(id)
    new_status = 0 if task['completed'] else 1
    db = get_db()
    db.execute('UPDATE task SET completed = ? WHERE id = ?', (new_status, id))
    db.commit()
    flash(f'Задача {"выполнена" if new_status else "снята с выполнения"}.')
    return redirect(url_for('todoList.index'))