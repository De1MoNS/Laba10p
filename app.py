from flask import Flask, render_template, request, redirect, url_for, session
from models import Base, User, Jobs
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

# импорт API
from jobs_api import jobs_bp
from user_api import user_bp

app = Flask(__name__)
app.secret_key = 'mars_secret_2025'

engine = create_engine('sqlite:///mars_explorer.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# blueprint
app.register_blueprint(jobs_bp)
app.register_blueprint(user_bp)

def get_current_user():
    return session.get('user_id')

@app.route('/')
def index():
    s = Session()
    jobs = s.query(Jobs).all()
    s.close()
    user_id = get_current_user()
    return render_template('index.html', user_id=user_id, jobs=jobs)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        s = Session()
        u = s.query(User).filter(User.email == email).first()
        s.close()
        if u and check_password_hash(u.hashed_password, password):
            session['user_id'] = u.id
            return redirect('/')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        s = Session()
        u = User(
            surname=request.form['surname'],
            name=request.form['name'],
            age=int(request.form['age']),
            position=request.form['position'],
            speciality=request.form['speciality'],
            address=request.form['address'],
            email=request.form['email'],
            city_from='',
            hashed_password=generate_password_hash(request.form['password'])
        )
        s.add(u)
        s.commit()
        s.close()
        return redirect('/login')
    return render_template('register.html')

# №5 маршрут для отображения карты
@app.route('/users_show/<int:user_id>')
def users_show(user_id):
    s = Session()
    user = s.query(User).filter(User.id == user_id).first()
    s.close()
    if not user or not user.city_from:
        return "Город не указан", 404
    return render_template('user_map.html', user=user)
if __name__ == '__main__':
    app.run(debug=True)