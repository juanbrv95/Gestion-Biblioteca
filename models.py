from extensions import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'email': self.email}

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(120))
    year = db.Column(db.Integer)
    available = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {'id': self.id, 'title': self.title, 'author': self.author, 'year': self.year, 'available': self.available}

class Loan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    loan_date = db.Column(db.Date, default=datetime.utcnow)
    return_date = db.Column(db.Date, nullable=True)
    returned = db.Column(db.Boolean, default=False)

    user = db.relationship('User', backref='loans')
    book = db.relationship('Book', backref='loans')

    def to_dict(self):
        return {'id': self.id, 'user_id': self.user_id, 'book_id': self.book_id, 'loan_date': str(self.loan_date), 'returned': self.returned}
