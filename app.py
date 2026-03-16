from flask import Flask, render_template, request, redirect, session
import sqlite3
from sqlite3 import Error
from flask_bcrypt import Bcrypt

app = Flask(__name__)

DATABASE = "cafe_db"
bcrypt = Bcrypt(app)
app.secret_key = "lordofthemysteries"


# FUNCTIONS
def is_logged_in():
    if session.get("user_id") is None:
        print("Not Logged In")
        return False
    else:
        print("Logged In")
        return True


def create_connection(db_file):
    """
    creates a connection with the specified database
    :param db_file: a string that contains the location of the database file
    :return: returns the connection to the database
    """
    try:
        connection = sqlite3.connect(db_file)
        return connection
    except Error as e:
        print(e)
    return None


def create_table(db_file, query, field_parameters=()):
    """
    creates the table or the results from a specified database with the query(command)
    :param field_parameters:
    :param db_file: a string that contains the database location
    :param query: a sqlite3 command that we will execute that contains the needs
    :return:
    """
    con = create_connection(db_file)
    cur = con.cursor()

    if field_parameters:
        cur.execute(query, field_parameters)
    else:
        cur.execute(query)
    results = cur. fetchall()
    con.close()
    return results


@app.route('/')
def render_homepage():
    return render_template('home.html', logged_in=is_logged_in())


@app.route('/menu/<cat_id>')
def render_menu_page(cat_id):
    query = "SELECT * FROM products WHERE fk_cat_id=?"
    query_cat_list = "SELECT * FROM categories"
    product_list = create_table(DATABASE, query, field_parameters=(cat_id,))
    cat_list = create_table(DATABASE, query_cat_list)
    return render_template('menu.html', menu=product_list, list_of_categories=cat_list, logged_in=is_logged_in())


@app.route('/contact')
def render_contact_page():
    return render_template('contact.html', logged_in=is_logged_in())


@app.route('/login', methods=['POST', 'GET'])
def render_login_page():
    if is_logged_in():
        return redirect("/")

    if request.method == "POST":
        email_entered = request.form.get("user_email").strip().lower()
        password_entered = request.form.get("user_password")

        query = "SELECT user_id, first_name, password FROM users WHERE email=?"
        user_info = create_table(DATABASE, query, (email_entered,))
        try:
            user_id, first_name, user_password = user_info[0]
        except IndexError:
            return redirect("/login?error=email+or+password+invalid")

        if not bcrypt.check_password_hash(user_password, password_entered):
            return redirect("/login?error=email+or+password+invalid")

        session["email"] = email_entered
        session["user_id"] = user_id
        session["first_name"] = first_name
        return redirect("/")
    return render_template('login.html', logged_in=is_logged_in())


@app.route('/signup', methods=['GET', 'POST'])
def render_signup_page():
    if request.method == 'POST':
        user_first_name = request.form.get('user_first_name').title().strip()
        user_last_name = request.form.get('user_last_name').title().strip()
        user_email = request.form.get('user_email').lower().strip()
        user_password = request.form.get('user_password')
        user_password2 = request.form.get('user_password2')

        if user_password != user_password2:
            return redirect("\signup?error=passwords+do+not+match")
        if len(user_password) < 8:
            return redirect("\signup?error=passwords+do+not+exceed+8+characters")

        # check if account already exists
        check_query = "SELECT * FROM users WHERE email=?"
        results = create_table(DATABASE, check_query, (user_email,))
        if results[0][3] == user_email:
            return redirect("/signup?error=account+already+exists")

        hashed_password = bcrypt.generate_password_hash(user_password)

        con = create_connection(DATABASE)
        query = "INSERT INTO users (first_name, last_name, email, password) VALUES (?, ?, ?, ?)"
        cur = con.cursor()
        cur.execute(query, (user_first_name, user_last_name, user_email, hashed_password))
        con.commit()
        con.close()
        return redirect("/login")
    return render_template('signup.html', logged_in=is_logged_in())


@app.route("/logout")
def logout():
    print(session)
    session.clear()
    print(session)
    return redirect("/?message=See+You+Next+Time")


# MAIN APP
if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)