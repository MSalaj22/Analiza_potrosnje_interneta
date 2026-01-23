from flask import Flask, jsonify, request
import pandas as pd

CSV_PATH = "pohrana/integrirani_podatci_mobiteli.csv"
df = pd.read_csv(CSV_PATH)

app = Flask(__name__)

def filter_df(os=None, gender=None):
    data = df.copy()
    if os is not None:
        data = data[data["os"].str.lower() == os.lower()]
    if gender is not None:
        data = data[data["gender"].str.lower() == gender.lower()]
    return data

@app.route("/")
def root():
    return jsonify({
        "message": "Mobiteli API (Flask) – rad s integriranim skupom podataka",
        "endpoints": [
            "/users/<userid>",
            "/stats/avg-data-usage",
            "/stats/segment?os=Android&gender=Female"
        ]
    })

@app.route("/users/<int:userid>")
def get_user(userid):
    user = df[df["userid"] == userid]
    if user.empty:
        return jsonify({"detail": "User not found"}), 404
    return jsonify(user.to_dict(orient="records")[0])

@app.route("/stats/avg-data-usage")
def avg_data_usage():
    avg = float(df["data_usage_MB_per_day"].mean())
    return jsonify({"avg_data_usage_MB_per_day": round(avg, 2)})

@app.route("/stats/segment")
def segment_stats():
    os_param = request.args.get("os")
    gender_param = request.args.get("gender")

    data = filter_df(os=os_param, gender=gender_param)
    if data.empty:
        return jsonify({"detail": "No data for given filters"}), 404

    avg = float(data["data_usage_MB_per_day"].mean())
    return jsonify({
        "os": os_param,
        "gender": gender_param,
        "avg_data_usage_MB_per_day": round(avg, 2),
        "count_users": int(len(data))
    })

if __name__ == "__main__":
    app.run(debug=True)
