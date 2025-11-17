from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Topic, Vote
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///voting.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ------------------- 前端頁面 -------------------

@app.route('/')
def index():
    topics = Topic.query.all()
    return render_template('index.html', topics=topics)


@app.route('/create_topic', methods=['GET', 'POST'])
def create_topic():
    if request.method == 'POST':
        title = request.form['title']
        options = request.form.getlist('options[]')

        new_topic = Topic(title=title, options="|".join(options))
        db.session.add(new_topic)
        db.session.commit()

        return redirect(url_for('index'))

    return render_template('create_topic.html')


@app.route('/vote/<int:topic_id>', methods=['GET', 'POST'])
def vote(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    options = topic.options.split("|")

    if request.method == 'POST':
        user = request.remote_addr  # 使用 IP 限制「一人一票」
        choice = request.form['choice']

        # 已投過票？
        if Vote.query.filter_by(topic_id=topic_id, voter=user).first():
            return redirect(url_for('result', topic_id=topic_id))

        vote_record = Vote(topic_id=topic_id, voter=user, choice=choice)
        db.session.add(vote_record)
        db.session.commit()

        return redirect(url_for('result', topic_id=topic_id))

    return render_template('vote.html', topic=topic, options=options)


@app.route('/result/<int:topic_id>')
def result(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    votes = Vote.query.filter_by(topic_id=topic_id).all()

    option_list = topic.options.split("|")
    count_map = {opt: 0 for opt in option_list}

    for v in votes:
        count_map[v.choice] += 1

    return render_template('result.html', topic=topic, counts=count_map)


# ------------------- REST API -------------------

@app.route('/api/topic', methods=['POST'])
def api_create_topic():
    data = request.json
    new_t = Topic(title=data["title"], options="|".join(data["options"]))
    db.session.add(new_t)
    db.session.commit()
    return jsonify({"message": "created"})


@app.route('/api/vote', methods=['POST'])
def api_vote():
    data = request.json
    user = data["user"]
    topic_id = data["topic_id"]
    choice = data["choice"]

    if Vote.query.filter_by(topic_id=topic_id, voter=user).first():
        return jsonify({"error": "already voted"}), 400

    v = Vote(topic_id=topic_id, voter=user, choice=choice)
    db.session.add(v)
    db.session.commit()
    return jsonify({"message": "ok"})


@app.route('/api/result/<int:topic_id>')
def api_result(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    votes = Vote.query.filter_by(topic_id=topic_id).all()
    options = topic.options.split("|")

    count_map = {o: 0 for o in options}
    for v in votes:
        count_map[v.choice] += 1

    return jsonify(count_map)


if __name__ == '__main__':
    app.run(debug=True)