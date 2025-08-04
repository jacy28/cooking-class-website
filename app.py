from flask import Flask, render_template, request, redirect, flash, url_for
from data import program_data, shared_features
from course_data import get_course_data
from faqs_data import get_faqs
from models import db, Contact, User
from werkzeug.security import generate_password_hash, check_password_hash
from forms import ContactForm, LoginForm, RegisterForm
from flask_login import LoginManager, login_user, logout_user, login_required, current_user


app=Flask(__name__)
app.secret_key = "secret-key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)  # Initialize SQLAlchemy with app
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    courses, all_courses = get_course_data()
    faqs=get_faqs()
    return render_template("home.html", courses=courses, all_courses=all_courses, faqs=faqs, show_full_navbar=True)

@app.route('/about')
def about():
    return render_template("about.html", show_full_navbar=True)


@app.route('/program/<name>')
def program(name):
    data = program_data.get(name)
    
    if not data:
        return "Program not found", 404
    
    data["features"]=shared_features

    return render_template("programs.html", data=data, show_full_navbar=True)

@app.route('/courses')
def courses_page():
    courses, all_courses = get_course_data()
    return render_template("course.html", courses=courses, all_courses=all_courses, show_full_navbar=True)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        new_contact = Contact(
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(new_contact)
        db.session.commit()
        flash("Your message has been sent successfully!", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html", form=form, show_full_navbar=True)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user:
            flash("User not registered. Please sign up first.", "danger")
        elif not check_password_hash(user.password, form.password.data):
            flash("Incorrect password.", "danger")
        else:
            login_user(user)
            flash("Logged in successfully!", "success")
            return redirect(url_for("home"))
    return render_template("login.html", form=form, show_full_navbar=False)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already registered.", "danger")
        else:
            hashed_pw = generate_password_hash(form.password.data)
            new_user = User(
                name=form.name.data,
                email=form.email.data,
                mobile=form.mobile.data,
                password=hashed_pw
            )
            db.session.add(new_user)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form, show_full_navbar=False)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
    

