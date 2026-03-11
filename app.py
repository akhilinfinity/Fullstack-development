from flask import Flask, render_template, request, redirect, session
from config import db, cursor

app = Flask(__name__)
app.secret_key = "secret123"


# -------------------------
# HOME PAGE
# -------------------------
@app.route('/')
def index():

    cursor.execute("SELECT * FROM courses")

    courses = cursor.fetchall()

    return render_template("index.html", courses=courses)



# -------------------------
# SIGNUP
# -------------------------
@app.route('/signup', methods=['GET','POST'])
def signup():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor.execute("""
        INSERT INTO users(name,email,password,role)
        VALUES(%s,%s,%s,'user')
        """,(name,email,password))

        db.commit()

        return redirect('/login')

    return render_template("signup.html")



# -------------------------
# LOGIN
# -------------------------
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor.execute("""
        SELECT * FROM users
        WHERE email=%s AND password=%s
        """,(email,password))

        user = cursor.fetchone()

        if user:

            session['user_id'] = user[0]
            session['name'] = user[1]
            session['role'] = user[4]

            cursor.execute("""
            UPDATE users
            SET last_login = NOW(),
            login_count = login_count + 1
            WHERE id=%s
            """,(user[0],))

            db.commit()

            if user[4] == "admin":
                return redirect('/admin')

            return redirect('/dashboard')

    return render_template("login.html")



# -------------------------
# DASHBOARD
# -------------------------
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    return render_template("dashboard.html")



# -------------------------
# VIEW COURSES
# -------------------------
@app.route('/courses')
def courses():

    cursor.execute("SELECT * FROM courses")

    courses = cursor.fetchall()

    return render_template("courses.html", courses=courses)



# -------------------------
# ENROLL COURSE
# -------------------------
@app.route('/enroll/<int:course_id>')
def enroll(course_id):

    user_id = session['user_id']

    cursor.execute("""
    INSERT INTO enrollments(user_id,course_id,status,date_enrolled)
    VALUES(%s,%s,'enrolled',CURDATE())
    """,(user_id,course_id))

    db.commit()

    return redirect('/my_courses')



# -------------------------
# MY COURSES
# -------------------------
@app.route('/my_courses')
def my_courses():

    user_id = session['user_id']

    cursor.execute("""
    SELECT courses.title
    FROM courses
    JOIN enrollments
    ON courses.id = enrollments.course_id
    WHERE enrollments.user_id = %s
    """,(user_id,))

    courses = cursor.fetchall()

    return render_template("my_courses.html", courses=courses)



# -------------------------
# PAYMENT
# -------------------------
@app.route('/payment/<int:course_id>', methods=['GET','POST'])
def payment(course_id):

    if request.method == 'POST':

        user_id = session['user_id']
        amount = request.form['amount']

        cursor.execute("""
        INSERT INTO payments(user_id,course_id,amount,payment_status,payment_date)
        VALUES(%s,%s,%s,'paid',CURDATE())
        """,(user_id,course_id,amount))

        db.commit()

        return redirect('/my_courses')

    return render_template("payment.html")



# -------------------------
# PROGRESS TRACKING
# -------------------------
@app.route('/progress/<int:course_id>', methods=['GET','POST'])
def progress(course_id):

    user_id = session['user_id']

    if request.method == 'POST':

        percent = request.form['percent']

        cursor.execute("""
        INSERT INTO progress(user_id,course_id,completion_percent)
        VALUES(%s,%s,%s)
        """,(user_id,course_id,percent))

        db.commit()

    return render_template("progress.html")



# -------------------------
# ADMIN PANEL
# -------------------------
@app.route('/admin')
def admin():

    cursor.execute("SELECT * FROM courses")

    courses = cursor.fetchall()

    return render_template("admin.html", courses=courses)



# -------------------------
# ADD COURSE
# -------------------------
@app.route('/add_course', methods=['GET','POST'])
def add_course():

    if request.method == 'POST':

        title = request.form['title']
        instructor = request.form['instructor']
        category = request.form['category']
        duration = request.form['duration']
        price = request.form['price']

        cursor.execute("""
        INSERT INTO courses(title,instructor,category,duration,price)
        VALUES(%s,%s,%s,%s,%s)
        """,(title,instructor,category,duration,price))

        db.commit()

        return redirect('/admin')

    return render_template("add_course.html")



# -------------------------
# LOGOUT
# -------------------------
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')



# -------------------------
# RUN APP
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)