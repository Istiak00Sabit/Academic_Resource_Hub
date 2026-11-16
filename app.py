import os
import hmac
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from models import db, Student, Teacher, Resource

app = Flask(__name__)

# Security: Use environment variable or random bytes for session signing
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', os.path.join(app.root_path, 'uploads'))
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db.init_app(app)

# ---------------------------------------------------------
# AUTH GUARD DECORATORS
# ---------------------------------------------------------
def login_required(roles=None):
    if isinstance(roles, str):
        roles = [roles]

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "user_id" not in session:
                if request.path.startswith('/api/'):
                    return jsonify({"success": False, "message": "Unauthorized access."}), 401
                return redirect(url_for("login"))
            
            if roles:
                user_role = session.get("user_role")
                specific_role = session.get("role")
                
                # Check if current user matches allowed roles
                has_permission = (user_role in roles) or (specific_role in roles)
                if not has_permission:
                    if request.path.startswith('/api/'):
                        return jsonify({"success": False, "message": "Permission denied."}), 403
                    return redirect(url_for("dashboard"))

            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ---------------------------------------------------------
# DATABASE INITIALIZATION
# ---------------------------------------------------------
with app.app_context():
    db.create_all()

# ---------------------------------------------------------
# FRONTEND HTML ROUTES & FILE SERVING
# ---------------------------------------------------------
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/student-register")
def student_register():
    return render_template("student_register.html")

@app.route("/teacher-register")
def teacher_register():
    return render_template("teacher_register.html")

@app.route("/dashboard")
@login_required()
def dashboard():
    return render_template("dashboard.html")

@app.route("/resources")
@login_required()
def resources():
    return render_template("resources.html")

@app.route("/search")
@login_required()
def search():
    return render_template("search.html")

@app.route("/upload")
@login_required(roles=["teacher", "CR"])
def upload():
    return render_template("upload.html")

@app.route("/admin")
@login_required(roles=["admin"])
def admin_dashboard():
    return render_template("admin_dashboard.html")

@app.route("/uploads/<path:filename>")
@login_required()
def download_file(filename):
    safe_name = secure_filename(filename)
    return send_from_directory(app.config["UPLOAD_FOLDER"], safe_name, as_attachment=True)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------------------------------------------------
# AUTHENTICATION & REGISTRATION API ENDPOINTS
# ---------------------------------------------------------
@app.route("/api/student-register", methods=["POST"])
def api_student_register():
    data = request.get_json() or {}
    user_id = data.get("user_id", "").strip()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    department = data.get("department", "").strip()
    batch = data.get("batch", "").strip()
    password = data.get("password", "")
    is_cr = bool(data.get("is_cr", False))

    if not all([user_id, name, email, department, batch, password]):
        return jsonify({"success": False, "message": "Please fill in all required fields."}), 400

    if Student.query.filter_by(student_id=user_id).first():
        return jsonify({"success": False, "message": "Student ID already exists."}), 409
    if Student.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email address already registered."}), 409

    student = Student(
        student_id=user_id,
        full_name=name,
        email=email,
        department=department,
        batch=batch,
        is_cr=is_cr,
        is_approved=False
    )
    student.set_password(password)

    db.session.add(student)
    db.session.commit()

    return jsonify({"success": True, "message": "Registration submitted successfully! Awaiting admin approval."})


@app.route("/api/teacher-register", methods=["POST"])
def api_teacher_register():
    data = request.get_json() or {}
    user_id = data.get("user_id", "").strip()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    department = data.get("department", "").strip()
    designation = data.get("designation", "").strip()
    password = data.get("password", "")

    if not all([user_id, name, email, department, designation, password]):
        return jsonify({"success": False, "message": "Please fill in all required fields."}), 400

    if Teacher.query.filter_by(teacher_id=user_id).first():
        return jsonify({"success": False, "message": "Teacher ID already exists."}), 409
    if Teacher.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email address already registered."}), 409

    teacher = Teacher(
        teacher_id=user_id,
        full_name=name,
        email=email,
        department=department,
        designation=designation,
        is_approved=False
    )
    teacher.set_password(password)

    db.session.add(teacher)
    db.session.commit()

    return jsonify({"success": True, "message": "Registration submitted successfully! Awaiting admin approval."})


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json() or {}
    role = data.get("role", "").strip()
    user_id = data.get("user_id", "").strip()
    password = data.get("password", "")

    if role == "admin":
        admin_username = os.environ.get("ADMIN_USERNAME")
        admin_password = os.environ.get("ADMIN_PASSWORD")
        if (admin_username and admin_password
                and hmac.compare_digest(user_id, admin_username)
                and hmac.compare_digest(password, admin_password)):
            session["user_id"] = "admin"
            session["name"] = "Super Admin"
            session["user_role"] = "admin"
            session["role"] = "Admin"
            session["department"] = "System Administration"
            return jsonify({"success": True, "redirect": url_for("admin_dashboard")})
        return jsonify({"success": False, "message": "Invalid Admin credentials."}), 401

    elif role == "student":
        student = Student.query.filter_by(student_id=user_id).first()
        if student and student.check_password(password):
            if not student.is_approved:
                return jsonify({"success": False, "message": "Your account is pending admin approval."}), 403
            
            session["db_id"] = student.id
            session["user_id"] = student.student_id
            session["name"] = student.full_name
            session["user_role"] = "student"
            session["role"] = "CR" if student.is_cr else "Student"
            session["department"] = student.department
            return jsonify({"success": True, "redirect": url_for("dashboard")})
        return jsonify({"success": False, "message": "Invalid Student ID or password."}), 401

    elif role == "teacher":
        teacher = Teacher.query.filter_by(teacher_id=user_id).first()
        if teacher and teacher.check_password(password):
            if not teacher.is_approved:
                return jsonify({"success": False, "message": "Your account is pending admin approval."}), 403

            session["db_id"] = teacher.id
            session["user_id"] = teacher.teacher_id
            session["name"] = teacher.full_name
            session["user_role"] = "teacher"
            session["role"] = "Teacher"
            session["department"] = teacher.department
            return jsonify({"success": True, "redirect": url_for("dashboard")})
        return jsonify({"success": False, "message": "Invalid Teacher ID or password."}), 401

    return jsonify({"success": False, "message": "Please select a valid role."}), 400

# ---------------------------------------------------------
# RESOURCE MANAGEMENT API ENDPOINTS
# ---------------------------------------------------------
@app.route("/api/upload-resource", methods=["POST"])
@login_required(roles=["teacher", "CR"])
def api_upload_resource():
    file = request.files.get("file") or request.files.get("pdf")
    if not file or file.filename == "":
        return jsonify({"success": False, "message": "No file selected."}), 400

    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S_")
    unique_filename = timestamp + filename
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
    file.save(file_path)

    raw_year = request.form.get("exam_year", "").strip()
    exam_year = int(raw_year) if raw_year.isdigit() else None

    resource = Resource(
        level=request.form.get("level"),
        semester=request.form.get("semester"),
        course_code=request.form.get("course_code"),
        course_title=request.form.get("course_title"),
        resource_type=request.form.get("resource_type"),
        exam_type=request.form.get("exam_type"),
        exam_year=exam_year,
        session=request.form.get("session"),
        file_name=filename,
        file_path=unique_filename
    )

    if session.get("user_role") == "student":
        resource.student_id = session.get("db_id")
    elif session.get("user_role") == "teacher":
        resource.teacher_id = session.get("db_id")

    db.session.add(resource)
    db.session.commit()

    return jsonify({"success": True, "message": "Resource uploaded successfully!"})


@app.route("/api/resources", methods=["GET"])
@login_required()
def api_get_resources():
    resources = Resource.query.order_by(Resource.uploaded_at.desc()).all()
    results = []

    for res in resources:
        item = {
            "id": res.id,
            "course_code": res.course_code,
            "course_title": res.course_title,
            "level": res.level or "N/A",
            "semester": res.semester,
            "resource_type": res.resource_type,
            "uploaded_by_name": res.uploader_name,
            "upload_date": res.uploaded_at.strftime("%Y-%m-%d"),
            "file_url": res.file_path,
            "action": f'<button class="btn btn-sm btn-danger" onclick="deleteResource({res.id})">Delete</button>' if session.get("user_role") == "admin" else ""
        }
        results.append(item)

    return jsonify(results)


@app.route("/api/search", methods=["POST"])
@login_required()
def api_search():
    data = request.get_json() or {}
    query = Resource.query

    if data.get("level"):
        query = query.filter(Resource.level.ilike(f"%{data['level']}%"))
    if data.get("semester"):
        query = query.filter(Resource.semester.ilike(f"%{data['semester']}%"))
    if data.get("course_code"):
        query = query.filter(Resource.course_code.ilike(f"%{data['course_code']}%"))
    if data.get("course_title"):
        query = query.filter(Resource.course_title.ilike(f"%{data['course_title']}%"))
    if data.get("resource_type"):
        query = query.filter(Resource.resource_type == data["resource_type"])
    if data.get("exam_type"):
        query = query.filter(Resource.exam_type.ilike(f"%{data['exam_type']}%"))

    resources = query.order_by(Resource.uploaded_at.desc()).all()
    
    results = [{
        "id": r.id,
        "course_code": r.course_code,
        "course_title": r.course_title,
        "level": r.level or "N/A",
        "semester": r.semester,
        "resource_type": r.resource_type,
        "exam_type": r.exam_type or "N/A",
        "exam_year": r.exam_year or "N/A",
        "uploaded_by_name": r.uploader_name,
        "file_url": r.file_path
    } for r in resources]

    return jsonify(results)


@app.route("/api/delete-resource/<int:resource_id>", methods=["DELETE"])
@login_required(roles=["admin"])
def api_delete_resource(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"success": False, "message": "Resource not found."}), 404

    try:
        file_disk_path = os.path.join(app.config["UPLOAD_FOLDER"], resource.file_path)
        if os.path.exists(file_disk_path):
            os.remove(file_disk_path)

        db.session.delete(resource)
        db.session.commit()
        return jsonify({"success": True, "message": "Resource deleted successfully."})
    except Exception:
        db.session.rollback()
        return jsonify({"success": False, "message": "Failed to delete resource."}), 500

# ---------------------------------------------------------
# ADMIN DASHBOARD API ENDPOINTS
# ---------------------------------------------------------
@app.route("/api/pending-users", methods=["GET"])
@login_required(roles=["admin"])
def api_pending_users():
    pending_students = Student.query.filter(
        (Student.is_approved == False) | (Student.is_approved == 0) | (Student.is_approved == None)
    ).all()
    
    pending_teachers = Teacher.query.filter(
        (Teacher.is_approved == False) | (Teacher.is_approved == 0) | (Teacher.is_approved == None)
    ).all()

    users_list = []
    for s in pending_students:
        users_list.append({
            "user_id": s.student_id,
            "name": s.full_name,
            "email": s.email,
            "department": s.department,
            "role": "CR" if s.is_cr else "Student"
        })

    for t in pending_teachers:
        users_list.append({
            "user_id": t.teacher_id,
            "name": t.full_name,
            "email": t.email,
            "department": t.department,
            "role": "Teacher"
        })

    total_students = Student.query.count()
    total_teachers = Teacher.query.count()
    total_crs = Student.query.filter_by(is_cr=True).count()

    stats = {
        "total_users": total_students + total_teachers,
        "students": total_students,
        "teachers": total_teachers,
        "crs": total_crs,
        "resources": Resource.query.count(),
        "pending_users": len(users_list),
        "users": users_list
    }

    return jsonify(stats)


@app.route("/api/approve-user", methods=["POST"])
@login_required(roles=["admin"])
def api_approve_user():
    data = request.get_json() or {}
    user_id = data.get("user_id")

    student = Student.query.filter_by(student_id=user_id).first()
    if student:
        student.is_approved = True
        db.session.commit()
        return jsonify({"success": True, "message": "Student approved successfully."})

    teacher = Teacher.query.filter_by(teacher_id=user_id).first()
    if teacher:
        teacher.is_approved = True
        db.session.commit()
        return jsonify({"success": True, "message": "Teacher approved successfully."})

    return jsonify({"success": False, "message": "User not found."}), 404


@app.route("/api/reject-user", methods=["POST"])
@login_required(roles=["admin"])
def api_reject_user():
    data = request.get_json() or {}
    user_id = data.get("user_id")

    student = Student.query.filter_by(student_id=user_id).first()
    if student:
        db.session.delete(student)
        db.session.commit()
        return jsonify({"success": True, "message": "Student rejected and removed."})

    teacher = Teacher.query.filter_by(teacher_id=user_id).first()
    if teacher:
        db.session.delete(teacher)
        db.session.commit()
        return jsonify({"success": True, "message": "Teacher rejected and removed."})

    return jsonify({"success": False, "message": "User not found."}), 404


if __name__ == "__main__":
    app.run(host = '0.0.0.0',port = 5000,debug=False)