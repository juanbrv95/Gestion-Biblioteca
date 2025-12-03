from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField, SelectField, DateField
from wtforms.validators import DataRequired, Email, Length, Optional

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Ingresar')

class RegisterForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired(), Length(min=2)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Registrar')

class BookForm(FlaskForm):
    title = StringField('Título', validators=[DataRequired()])
    author = StringField('Autor', validators=[Optional()])
    year = IntegerField('Año', validators=[Optional()])
    submit = SubmitField('Guardar')

class UserForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[Optional(), Length(min=6)])
    submit = SubmitField('Guardar')

class LoanForm(FlaskForm):
    user = SelectField('Usuario', coerce=int, validators=[DataRequired()])
    book = SelectField('Libro', coerce=int, validators=[DataRequired()])
    loan_date = DateField('Fecha préstamo', format='%Y-%m-%d', validators=[Optional()])
    submit = SubmitField('Registrar préstamo')
