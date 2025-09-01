from datetime import datetime
from functools import wraps
from flask import Flask, request, jsonify, render_template, send_from_directory, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'message': 'Authentication required', 'status': 'error'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    categories = db.relationship('Category', backref='creator', lazy=True)

    def __repr__(self):
        return f"User('{self.username}')"

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    date_created = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'date_created': self.date_created.strftime('%Y-%m-%d %H:%M:%S'),
            'created_by': User.query.get(self.created_by).username
        }

@app.route('/')
def home():
    return render_template('login.html')

# Serve static files from React app
@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(os.path.join('..', 'frontend', 'dist'), path)

@app.route('/api/categories', methods=['GET'])
@login_required
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories])

@app.route('/api/categories', methods=['POST'])
@login_required
def add_category():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({'message': 'Category name is required', 'status': 'error'}), 400
    
    # Check if category already exists
    if Category.query.filter_by(name=data['name']).first():
        return jsonify({'message': 'Category already exists', 'status': 'error'}), 400
    
    # Get current user from session
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'message': 'Not authenticated', 'status': 'error'}), 401
    
    # Create new category
    category = Category(
        name=data['name'],
        created_by=user_id
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'message': 'Category added successfully',
        'status': 'success',
        'category': category.to_dict()
    }), 201

@app.route('/api/categories/<int:category_id>', methods=['DELETE'])
@login_required
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    return jsonify({'message': 'Category deleted', 'status': 'success'})

# Login routes
@app.route('/login', methods=['GET'])
def login_page():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login():
    if not request.is_json:
        return jsonify({'message': 'Request must be JSON', 'status': 'error'}), 400
        
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Username and password are required', 'status': 'error'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if user and check_password_hash(user.password, password):
        session['user_id'] = user.id
        session.modified = True  # Ensure the session is saved
        return jsonify({
            'message': 'Login successful!',
            'status': 'success',
            'redirect': '/dashboard'  # Use direct URL instead of url_for to avoid issues
        }), 200
        
    return jsonify({'message': 'Invalid username or password', 'status': 'error'}), 401

@app.route('/dashboard')
@login_required
def dashboard():
    # Get the current user
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login_page'))
        
    user = User.query.get(user_id)
    if not user:
        session.clear()
        return redirect(url_for('login_page'))
    
    # Get dashboard data
    total_categories = Category.query.count()
    
    # Initialize other stats (to be implemented)
    total_items = 0
    borrowed_items = 0
    available_items = 0
    
    # Get current date in a nice format (e.g., "Tuesday, September 21, 2023")
    from datetime import datetime
    today = datetime.now().strftime("%A, %B %d, %Y")
    
    # Initialize empty lists for future data
    recent_activities = []
    
    return render_template('dashboard.html', 
                         username=user.username,
                         total_categories=total_categories,
                         total_items=total_items,
                         borrowed_items=borrowed_items,
                         available_items=available_items,
                         recent_activities=recent_activities,
                         today=today)

@app.route('/categories')
@login_required
def categories():
    return render_template('categories.html')
    
    # Empty lists that will be populated when features are implemented
    upcoming_due_dates = []
    recent_activities = []
    
    return render_template('dashboard.html', quick_stats=quick_stats, upcoming_due_dates=upcoming_due_dates, recent_activities=recent_activities)

@app.route('/api/dashboard')
def dashboard_data():
    # This is the API endpoint that returns dashboard data as JSON
    quick_stats = {
        'total_items': 0,      # Will be updated when items are added
        'active_borrowers': 0,    # Will be updated when loan system is implemented
        'overdue_items': 0    # Will be updated when due dates are tracked
    }
    
    # Empty lists that will be populated when features are implemented
    upcoming_due_dates = []
    recent_activities = []
    
    return jsonify({
        'quick_stats': quick_stats,
        'upcoming_due_dates': upcoming_due_dates,
        'recent_activities': recent_activities
    })

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

def init_db():
    with app.app_context():
        db.create_all()
        # Create default admin user if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            hashed_password = generate_password_hash('admin123')
            admin = User(username='admin', password=hashed_password)
            db.session.add(admin)
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)