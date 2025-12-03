from flask import Flask, render_template, redirect, url_for, flash, jsonify, request
from flask_migrate import Migrate
from flask_login import LoginManager, login_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash # pyright: ignore[reportMissingImports]
from config import Config
from extensions import db
from forms import LoginForm, BookForm, UserForm, LoanForm, RegisterForm
from datetime import datetime
from models import User, Book, Loan

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    # Simple dashboard stats
    total_books = Book.query.count()
    total_users = User.query.count()
    active_loans = Loan.query.filter_by(returned=False).count()
    # Data for chart: books per year
    years = db.session.query(Book.year, db.func.count(Book.id)).group_by(Book.year).all()
    labels = [str(y[0]) if y[0] else 'N/A' for y in years]
    values = [y[1] for y in years]
    return render_template('index.html',
                           total_books=total_books,
                           total_users=total_users,
                           active_loans=active_loans,
                           chart_labels=labels,
                           chart_values=values)

# ----- AUTH -----
@app.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash('Bienvenido, ' + user.name, 'success')
            return redirect(url_for('index'))
        flash('Credenciales inválidas', 'danger')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET','POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data).first()
        if existing:
            flash('Email ya registrado', 'warning')
            return redirect(url_for('register'))
        user = User(name=form.name.data, email=form.email.data,
                    password_hash=generate_password_hash(form.password.data))
        db.session.add(user)
        db.session.commit()
        flash('Cuenta creada. Podés iniciar sesión.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada', 'info')
    return redirect(url_for('login'))

# ----- BOOKS CRUD -----
@app.route('/libros')
@login_required
def libros():
    books = Book.query.all()
    return render_template('libros.html', books=books)

@app.route('/libros/nuevo', methods=['GET','POST'])
@login_required
def nuevo_libro():
    form = BookForm()
    if form.validate_on_submit():
        book = Book(title=form.title.data, author=form.author.data, year=form.year.data, available=True)
        db.session.add(book)
        db.session.commit()
        flash('Libro agregado', 'success')
        return redirect(url_for('libros'))
    return render_template('book_form.html', form=form)

@app.route('/libros/editar/<int:book_id>', methods=['GET','POST'])
@login_required
def editar_libro(book_id):
    book = Book.query.get_or_404(book_id)
    form = BookForm(obj=book)
    if form.validate_on_submit():
        book.title = form.title.data
        book.author = form.author.data
        book.year = form.year.data
        db.session.commit()
        flash('Libro actualizado', 'success')
        return redirect(url_for('libros'))
    return render_template('book_form.html', form=form, book=book)

@app.route('/libros/borrar/<int:book_id>', methods=['POST'])
@login_required
def borrar_libro(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash('Libro eliminado', 'info')
    return redirect(url_for('libros'))

# ----- USERS CRUD -----
@app.route('/usuarios')
@login_required
def usuarios():
    users = User.query.all()
    return render_template('usuarios.html', users=users)

@app.route('/usuarios/nuevo', methods=['GET','POST'])
@login_required
def nuevo_usuario():
    form = UserForm()
    if form.validate_on_submit():
        u = User(name=form.name.data, email=form.email.data,
                 password_hash=generate_password_hash(form.password.data))
        db.session.add(u)
        db.session.commit()
        flash('Usuario creado', 'success')
        return redirect(url_for('usuarios'))
    return render_template('user_form.html', form=form)

@app.route('/usuarios/editar/<int:user_id>', methods=['GET','POST'])
@login_required
def editar_usuario(user_id):
    u = User.query.get_or_404(user_id)
    form = UserForm(obj=u)
    if form.validate_on_submit():
        u.name = form.name.data
        u.email = form.email.data
        db.session.commit()
        flash('Usuario actualizado', 'success')
        return redirect(url_for('usuarios'))
    return render_template('user_form.html', form=form, user=u)

@app.route('/usuarios/borrar/<int:user_id>', methods=['POST'])
@login_required
def borrar_usuario(user_id):
    u = User.query.get_or_404(user_id)
    db.session.delete(u)
    db.session.commit()
    flash('Usuario eliminado', 'info')
    return redirect(url_for('usuarios'))

# ----- LOANS -----
@app.route('/prestamos')
@login_required
def prestamos():
    loans = Loan.query.order_by(Loan.loan_date.desc()).all()
    return render_template('prestamos.html', loans=loans)

@app.route('/prestamos/nuevo', methods=['GET','POST'])
@login_required
def nuevo_prestamo():
    form = LoanForm()
    form.user.choices = [(u.id, u.name) for u in User.query.all()]
    form.book.choices = [(b.id, b.title) for b in Book.query.filter_by(available=True).all()]
    if request.method == 'GET':
        form.loan_date.data = datetime.utcnow().date()
    if form.validate_on_submit():
        loan = Loan(user_id=form.user.data, book_id=form.book.data, loan_date=form.loan_date.data, returned=False)
        book = Book.query.get(form.book.data)
        book.available = False
        db.session.add(loan)
        db.session.commit()
        flash('Préstamo registrado', 'success')
        return redirect(url_for('prestamos'))
    return render_template('loan_form.html', form=form)

@app.route('/prestamos/devolver/<int:loan_id>', methods=['POST'])
@login_required
def devolver_prestamo(loan_id):
    loan = Loan.query.get_or_404(loan_id)
    loan.returned = True
    loan.return_date = datetime.utcnow()
    book = Book.query.get(loan.book_id)
    book.available = True
    db.session.commit()
    flash('Préstamo devuelto', 'success')
    return redirect(url_for('prestamos'))

# ----- API -----
@app.route('/api/libros')
def api_libros():
    books = Book.query.all()
    return jsonify([b.to_dict() for b in books])

@app.route('/api/usuarios')
def api_usuarios():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

if __name__ == '__main__':
    app.run(debug=True)
