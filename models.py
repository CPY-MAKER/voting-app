from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    options = db.Column(db.String(500))  # 存 "藍色|紅色|綠色"


class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('topic.id'))
    voter = db.Column(db.String(200))  # 用 IP 或 user id
    choice = db.Column(db.String(100))
