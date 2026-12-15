
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return jsonify({
        "application": "Secure DevOps Platform",
        "version": "1.0.0"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    }), 200


@app.route("/assets")
def assets():
    return jsonify([
        {
            "id": "ec2-001",
            "type": "EC2",
            "status": "running"
        },
        {
            "id": "rds-001",
            "type": "RDS",
            "status": "available"
        },
        {
            "id": "k8s-001",
            "type": "Kubernetes",
            "status": "healthy"
        }
    ])
