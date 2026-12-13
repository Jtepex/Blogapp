from flask import Flask, redirect, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
app=Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Category database table
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    post = db.relationship('Post', backref='category', lazy=True)

#Blog post database table

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    author = db.Column(db.String(100), nullable=True)
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=True)

    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)

    post = db.relationship('Post', backref=db.backref('comments', lazy=True))


#Homepage
@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        category_id = request.form['category_id']
        author = request.form['author']

        new_post = Post(title=title, content=content, author=author, category_id=category_id)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('home'))


    categories = Category.query.all()
    posts = Post.query.all()

    return render_template('index.html', categories=categories, posts=posts)


@app.route('/blog-posts')

def blog_posts():

    posts = Post.query.all()

    return render_template('blog_posts.html', posts=posts)
 
@app.route('/create', methods=['GET', 'POST'])
def create_post():
   categories = Category.query.all()
   if request.method == 'POST':
       title = request.form['title']
       content = request.form['content']
       category_id = request.form['category_id']
       author = request.form.get('author', 'Anonymous')
       new_post = Post(
           title=title,
           content=content,
           category_id=category_id,
           author=author
       )
       db.session.add(new_post)
       db.session.commit()
       return redirect(url_for('create_post'))
   return render_template('create_post.html', categories=categories)

# Create a new category
@app.route('/create_category', methods=['POST'])
def add_category():
    name = request.form['name'].strip()
    if name and not Category.query.filter_by(name=name).first():
        new_category = Category(name=name)
        db.session.add(new_category)
        db.session.commit()
    return redirect(url_for('create_post'))

@app.route('/delete_category/<int:category_id>', methods=['POST'])
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    return redirect(url_for('create_post'))

@app.route('/delete_post/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('create_post'))

@app.route('/add_comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    content = request.form['content'].strip()

    author = request.form.get('author', 'Anonymous').strip()
    if content:

        new_comment = Comment(content=content, author=author or 'Anonymous', post=post)
        db.session.add(new_comment)
        db.session.commit()
    return redirect(url_for('create_post') + f'#post-{post_id}')

#edit a blog post
@app.route('/edit_post/<int:post_id>', methods=['GET', 'POST'])

def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == 'POST':
        post.title = request.form['title']
        post.content = request.form['content']
        post.category_id = int(request.form['category_id'])
        post.author = request.form['author']
        db.session.commit()

        return redirect(url_for('home'))
    categories = Category.query.all()

    return render_template('edit_post.html', post=post, categories=categories)


@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        from sqlalchemy import text
        columns = db.session.execute(text("PRAGMA table_info(post)")).fetchall()
        column_names = [column[1] for column in columns]
        if 'author' not in column_names:
            db.session.execute(text("ALTER TABLE post ADD COLUMN author VARCHAR(100) DEFAULT 'Anonymous'"))
        db.session.commit()
    app.run(debug=True)
                    



