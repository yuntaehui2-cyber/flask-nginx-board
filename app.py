from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///board.db'
app.config['SECRET_KEY'] = 'dev-secret-key'
db = SQLAlchemy(app)

# 요구사항 테이블: 내용(idx, 제목, 내용, 글쓴이, 날짜)
class Post(db.Model):
    idx = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(20), nullable=False) # 글쓴이
    date = db.Column(db.DateTime, default=datetime.now) # 날짜

with app.app_context():
    db.create_all()

# 1. 리스트 화면
@app.route('/')
def list():
    posts = Post.query.order_by(Post.date.desc()).all()
    return render_template('list.html', posts=posts)

# 2. 글쓰기 기능
@app.route('/write', methods=['GET', 'POST'])
def write():
    if request.method == 'POST':
        new_post = Post(
            title=request.form['title'],
            content=request.form['content'],
            author=request.form['author'] or '익명' # 글쓴이 입력값 없으면 익명
        )
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('list'))
    return render_template('write.html', post=None)

# 3. 보기 화면
@app.route('/view/<int:idx>')
def view(idx):
    post = Post.query.get_or_404(idx)
    return render_template('view.html', post=post)

# 4. 수정 화면 및 기능
@app.route('/edit/<int:idx>', methods=['GET', 'POST'])
def edit(idx):
    post = Post.query.get_or_404(idx)
    if request.method == 'POST':
        post.title = request.form['title']
        post.content = request.form['content']
        post.author = request.form['author'] or '익명'
        db.session.commit()
        return redirect(url_for('view', idx=idx))
    return render_template('write.html', post=post)

# 5. 삭제 기능
@app.route('/delete/<int:idx>')
def delete(idx):
    post = Post.query.get_or_404(idx)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('list'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)