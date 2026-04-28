import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Note, Rating

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login = LoginManager(app)
login.login_view = 'login'

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

with app.app_context():
    db.create_all()
    # Create upload directory if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    # Seed Admin User
    admin_user = User.query.filter_by(email='admin@gmail.com').first()
    if not admin_user:
        admin_user = User(username='admin', email='admin@gmail.com', is_admin=True)
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()

@app.route('/')
def welcome():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    return render_template('welcome.html')

@app.route('/notes')
@login_required
def index():
    notes = Note.query.filter_by(is_approved=True).order_by(Note.timestamp.desc()).limit(10).all()
    return render_template('index.html', notes=notes)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
            flash('Username or email already exists.')
            return redirect(url_for('register'))
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user is None or not user.check_password(request.form['password']):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=request.form.get('remember_me'))
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            note = Note(
                title=request.form['title'],
                description=request.form['description'],
                subject=request.form['subject'],
                semester=request.form['semester'],
                topic=request.form['topic'],
                academic_year=request.form['academic_year'],
                filename=filename,
                author=current_user,
                is_approved=current_user.is_admin # Auto-approve admin uploads
            )
            db.session.add(note)
            db.session.commit()
            flash('File successfully uploaded. It will be visible after admin approval.')
            return redirect(url_for('index'))
    return render_template('upload.html')

@app.route('/download/<int:note_id>')
@login_required
def download(note_id):
    note = Note.query.get_or_404(note_id)
    if not note.is_approved and not current_user.is_admin and note.author != current_user:
        flash('This file is pending approval.')
        return redirect(url_for('index'))
    
    note.downloads += 1
    db.session.commit()
    return send_from_directory(app.config['UPLOAD_FOLDER'], note.filename, as_attachment=True)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    notes = Note.query.filter(
        Note.is_approved == True,
        (Note.title.ilike(f'%{query}%')) | (Note.subject.ilike(f'%{query}%')) | (Note.description.ilike(f'%{query}%'))
    ).all()
    return render_template('index.html', notes=notes, query=query)

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('index'))
    pending_notes = Note.query.filter_by(is_approved=False).order_by(Note.timestamp.desc()).all()
    approved_notes = Note.query.filter_by(is_approved=True).order_by(Note.timestamp.desc()).limit(10).all()
    return render_template('admin_dashboard.html', pending_notes=pending_notes, approved_notes=approved_notes)

@app.route('/admin/approve/<int:note_id>', methods=['POST'])
@login_required
def approve_note(note_id):
    if not current_user.is_admin:
        flash('Access denied.')
        return redirect(url_for('index'))
    note = Note.query.get_or_404(note_id)
    note.is_approved = True
    db.session.commit()
    flash(f'Note "{note.title}" approved successfully.')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:note_id>', methods=['POST'])
@login_required
def reject_note(note_id):
    if not current_user.is_admin:
        flash('Access denied.')
        return redirect(url_for('index'))
    note = Note.query.get_or_404(note_id)
    try:
        if os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], note.filename)):
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], note.filename))
    except Exception as e:
        print(f"Error removing file: {e}")
    db.session.delete(note)
    db.session.commit()
    flash(f'Note "{note.title}" rejected and deleted.')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
