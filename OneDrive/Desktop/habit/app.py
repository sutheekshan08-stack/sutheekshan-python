from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habits.db'
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    logs = db.relationship('DailyLog', backref='habit', lazy=True)

class DailyLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habit.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=False)

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')

with app.app_context():
    db.create_all()

def get_streak(habit_id):
    today = date.today()
    streak = 0
    current_date = today
    while True:
        log = DailyLog.query.filter_by(habit_id=habit_id, date=current_date).first()
        if log and log.completed:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
    return streak

@app.route('/')
@login_required
def index():
    habits = Habit.query.filter_by(user_id=current_user.id).all()
    today = date.today()
    today_logs = {log.habit_id: log for log in DailyLog.query.filter_by(date=today).all() if log.habit.user_id == current_user.id}
    completed_count = sum(1 for log in today_logs.values() if log.completed)
    total_habits = len(habits)
    daily_score = (completed_count / total_habits * 100) if total_habits > 0 else 0
    
    # Overall score: average of all daily scores
    all_dates = db.session.query(DailyLog.date).distinct().all()
    overall_score = 0
    if all_dates:
        scores = []
        for d in all_dates:
            logs = DailyLog.query.filter_by(date=d[0]).all()
            user_logs = [log for log in logs if log.habit.user_id == current_user.id]
            comp = sum(1 for log in user_logs if log.completed)
            tot = len(Habit.query.filter_by(user_id=current_user.id).all())
            if tot > 0:
                scores.append(comp / tot * 100)
        overall_score = sum(scores) / len(scores) if scores else 0
    
    streaks = {habit.id: get_streak(habit.id) for habit in habits}
    
    return render_template('index.html', habits=habits, today_logs=today_logs, daily_score=daily_score, overall_score=overall_score, streaks=streaks)

@app.route('/add_habit', methods=['GET', 'POST'])
@login_required
def add_habit():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        habit = Habit(name=name, description=description, user_id=current_user.id)
        db.session.add(habit)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_habit.html')

@app.route('/mark_done/<int:habit_id>')
@login_required
def mark_done(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return redirect(url_for('index'))
    today = date.today()
    log = DailyLog.query.filter_by(habit_id=habit_id, date=today).first()
    if log:
        log.completed = not log.completed
    else:
        log = DailyLog(habit_id=habit_id, date=today, completed=True)
        db.session.add(log)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/api/mark_done/<int:habit_id>', methods=['POST'])
@login_required
def api_mark_done(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    today = date.today()
    log = DailyLog.query.filter_by(habit_id=habit_id, date=today).first()
    if log:
        log.completed = not log.completed
    else:
        log = DailyLog(habit_id=habit_id, date=today, completed=True)
        db.session.add(log)
    db.session.commit()
    return jsonify({'completed': log.completed})

@app.route('/history')
@login_required
def history():
    dates = db.session.query(DailyLog.date).distinct().order_by(DailyLog.date.desc()).all()
    history_data = []
    for d in dates:
        logs = DailyLog.query.filter_by(date=d[0]).all()
        user_logs = [log for log in logs if log.habit.user_id == current_user.id]
        comp = sum(1 for log in user_logs if log.completed)
        tot = len(Habit.query.filter_by(user_id=current_user.id).all())
        score = (comp / tot * 100) if tot > 0 else 0
        history_data.append({'date': d[0], 'score': score, 'completed': comp, 'total': tot})
    return render_template('history.html', history=history_data)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            flash('Username already exists')
            return redirect(url_for('register'))
        new_user = User(username=form.username.data)
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)