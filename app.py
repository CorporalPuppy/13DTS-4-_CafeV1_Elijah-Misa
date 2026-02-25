from flask import Flask, render_template
import sqlite3
from sqlite3 import Error

app = Flask(__name__)

DATABASE = "cafe_db"


# FUNCTIONS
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
    return render_template('home.html')


@app.route('/menu')
def render_menu_page():
    query = "SELECT * FROM products"
    results = create_table(DATABASE, query)
    return render_template('menu.html', menu=results)


@app.route('/contact')
def render_contact_page():
    return render_template('contact.html')


# MAIN APP
if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)
