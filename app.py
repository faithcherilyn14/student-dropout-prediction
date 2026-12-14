from flask import Flask, render_template, request
import pandas as pd
import pyodbc
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

app = Flask(__name__)

# Connect to SQL Server
conn = pyodbc.connect(
    r"Driver={ODBC Driver 17 for SQL Server};"
    r"Server=DESKTOP-17IICRE;"
    r"Database=PROJRCT;"
    r"Trusted_Connection=yes;"
)

# Load data from SQL Server
students = pd.read_sql("SELECT * FROM Students", conn)

# Prepare data
data = students.drop(['StudentID', 'FirstName', 'LastName'], axis=1)

encoder = LabelEncoder()

for column in data.select_dtypes(include='object').columns:
    data[column] = encoder.fit_transform(data[column])

X = data.drop('Dropout_Status', axis=1)
y = data['Dropout_Status']

# Train model
model = LogisticRegression()
model.fit(X, y)


@app.route("/", methods=["GET", "POST"])
def home():

    prediction = ""

    if request.method == "POST":

        gender = int(request.form["Gender"])
        age = int(request.form["Age"])
        course = int(request.form["Course"])
        gpa = float(request.form["GPA"])
        attendance = float(request.form["Attendance"])
        fees = int(request.form["FeesBalance"])

        new_student = pd.DataFrame({
            'Gender':[gender],
            'Age':[age],
            'Course':[course],
            'GPA':[gpa],
            'Attendance':[attendance],
            'FeesBalance':[fees]
        })

        result = model.predict(new_student)

        if result[0] == 1:
            prediction = "Student is likely to drop out"
        else:
            prediction = "Student is likely to continue"

    return render_template("index.html", prediction=prediction)


if __name__ == "__main__":
    app.run(debug=True)