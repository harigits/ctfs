from flask import Flask, render_template, request, jsonify, send_from_directory
import os

app = Flask(__name__)

# The secret flag
FLAG = "CYS{99.6_p3rc3nt_pur3_meth_lfsr_c4t4lyst}"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/download")
def download():
    # Serves the zip file containing superlab_reactor.cpp and README.txt
    return send_from_directory("static", "P2P_Cook_Crypto.zip", as_attachment=True)

@app.route("/submit", methods=["POST"])
def submit():
    data = request.get_json()
    submitted_flag = data.get("flag", "").strip()
    
    if submitted_flag == FLAG:
        return jsonify({"success": True, "message": "Batch Purity: 99.6%. Cook Successful! Flag Accepted."})
    else:
        return jsonify({"success": False, "message": "Batch Impure. Chemical process failed. Try again."})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)