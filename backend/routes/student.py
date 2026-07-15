import os
import json
import functools
from flask import Blueprint, jsonify, request, send_file, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import Student, User, PlacementDrive, Application, Company
from backend.extensions import db, cache
from datetime import datetime
from werkzeug.utils import secure_filename

student_bp = Blueprint('student', __name__, url_prefix='/api/student')

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'resumes')
EXPORTS_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'exports')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------- helper decorator ----------

def student_required(fn):
    @functools.wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user = json.loads(get_jwt_identity())
        if current_user.get('role') != 'student':
            return jsonify({"error": "Unauthorized. Student access only."}), 403
            
        student = Student.query.filter_by(user_id=current_user['id']).first()
        if student and student.is_blacklisted:
            return jsonify({"error": "Your account has been blacklisted by the Placement Cell. Please contact the administrator."}), 403
            
        return fn(*args, **kwargs)
    return wrapper


def get_current_student():
    """Return the Student row for the logged-in user, or None."""
    current_user = json.loads(get_jwt_identity())
    return Student.query.filter_by(user_id=current_user['id']).first()


# ---------- dashboard ----------

@student_bp.route('/dashboard', methods=['GET'])
@student_required
def dashboard():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    total = Application.query.filter_by(student_id=student.id).count()
    shortlisted = Application.query.filter_by(student_id=student.id, status='shortlisted').count()
    selected = Application.query.filter_by(student_id=student.id, status='selected').count()
    rejected = Application.query.filter_by(student_id=student.id, status='rejected').count()

    return jsonify({
        "name": student.user.name,
        "email": student.user.email,
        "branch": student.branch,
        "cgpa": student.cgpa,
        "year": student.year,
        "phone": student.phone,
        "resume": student.resume,
        "total_applications": total,
        "shortlisted": shortlisted,
        "selected": selected,
        "rejected": rejected
    }), 200


# ---------- profile ----------

@student_bp.route('/profile', methods=['GET'])
@student_required
def get_profile():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    return jsonify({
        "id": student.id,
        "name": student.user.name,
        "email": student.user.email,
        "branch": student.branch,
        "cgpa": student.cgpa,
        "year": student.year,
        "phone": student.phone,
        "resume": student.resume
    }), 200


@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    data = request.get_json()

    if 'phone' in data:
        phone = str(data['phone']).strip()
        if phone and (not phone.isdigit() or len(phone) < 10 or len(phone) > 15):
            return jsonify({"error": "Phone must be 10-15 digits"}), 400
        student.phone = phone

    if 'cgpa' in data:
        try:
            cgpa = float(data['cgpa'])
        except (ValueError, TypeError):
            return jsonify({"error": "CGPA must be a number"}), 400
        if cgpa < 0 or cgpa > 10:
            return jsonify({"error": "CGPA must be between 0 and 10"}), 400
        student.cgpa = cgpa

    if 'branch' in data:
        branch = str(data['branch']).strip()
        if not branch:
            return jsonify({"error": "Branch cannot be empty"}), 400
        student.branch = branch

    if 'year' in data:
        try:
            year = int(data['year'])
        except (ValueError, TypeError):
            return jsonify({"error": "Year must be a valid integer"}), 400
        if year < 2000 or year > 2100:
            return jsonify({"error": "Please enter a valid graduation year"}), 400
        student.year = year

    if 'name' in data:
        name = str(data['name']).strip()
        if not name:
            return jsonify({"error": "Name cannot be empty"}), 400
        student.user.name = name

    try:
        db.session.commit()
        return jsonify({"message": "Profile updated successfully"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update profile"}), 500


# ---------- resume upload ----------

@student_bp.route('/resume', methods=['POST'])
@student_required
def upload_resume():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    if 'resume' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files['resume']

    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF, DOC, DOCX files are allowed"}), 400

    # Delete old resume if it exists
    if student.resume:
        old_path = os.path.join(UPLOAD_FOLDER, student.resume)
        if os.path.exists(old_path):
            os.remove(old_path)

    filename = secure_filename(f"student_{student.id}_{file.filename}")
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    file.save(os.path.join(UPLOAD_FOLDER, filename))

    student.resume = filename
    db.session.commit()

    return jsonify({"message": "Resume uploaded successfully", "filename": filename}), 200


# ---------- serve resume files (for company viewing) ----------

@student_bp.route('/resume/<path:filename>', methods=['GET'])
def serve_resume(filename):
    """
    Serve a resume file. Requires a valid JWT token (as Bearer header or ?token= query param).
    Supports query string token because this endpoint is opened via an <a> href in the browser.
    """
    from flask_jwt_extended import verify_jwt_in_request
    # Accept token from Authorization header OR ?token= query param
    token_qs = request.args.get('token', '')
    if token_qs:
        # Temporarily inject into Authorization header so JWT can verify it
        from flask import g
        request.environ['HTTP_AUTHORIZATION'] = f'Bearer {token_qs}'
    try:
        verify_jwt_in_request()
    except Exception:
        return jsonify({"error": "Unauthorized"}), 401

    # Sanitize to prevent path traversal
    safe_name = os.path.basename(filename)
    if not os.path.exists(os.path.join(UPLOAD_FOLDER, safe_name)):
        return jsonify({"error": "Resume not found"}), 404
    return send_from_directory(UPLOAD_FOLDER, safe_name)


# ---------- available placement drives (cached 3 minutes) ----------

@student_bp.route('/drives', methods=['GET'])
@student_required
def get_available_drives():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    now = datetime.utcnow()

    # Search / filter params — skip cache if filters are active
    filter_company = request.args.get('company', '').strip().lower()
    filter_job_title = request.args.get('job_title', '').strip().lower()
    filter_branch = request.args.get('branch', '').strip().lower()
    filter_cgpa = request.args.get('min_cgpa', '').strip()
    filter_status = request.args.get('status', 'open').strip().lower()

    has_filters = any([filter_company, filter_job_title, filter_branch, filter_cgpa, filter_status != 'open'])

    # Use cache only for the base unfiltered list
    cache_key = 'student_drives'
    if not has_filters:
        cached = cache.get(cache_key)
        if cached:
            return jsonify(cached), 200

    if filter_status in ['open', 'closed']:
        query = PlacementDrive.query.filter(PlacementDrive.status == filter_status)
    elif filter_status == 'all':
        query = PlacementDrive.query.filter(PlacementDrive.status.in_(['open', 'closed']))
    else:
        query = PlacementDrive.query.filter(PlacementDrive.status == 'open')
        
    drives = query.order_by(PlacementDrive.application_deadline.asc()).all()

    result = []
    for d in drives:
        if d.company.is_blacklisted:
            continue

        if filter_company and filter_company not in d.company.company_name.lower():
            continue

        if filter_job_title and filter_job_title not in d.job_title.lower():
            continue

        if filter_branch and filter_branch != 'all':
            # Note: the filter branch logic here expects the drive to allow 'all' OR exactly match
            if d.eligible_branch.lower() != 'all' and d.eligible_branch.lower() != filter_branch:
                continue

        if filter_cgpa:
            try:
                if d.minimum_cgpa < float(filter_cgpa):
                    continue
            except ValueError:
                pass

        already_applied = Application.query.filter_by(
            student_id=student.id, drive_id=d.id
        ).first() is not None

        is_eligible = (
            (d.eligible_branch.lower() == 'all' or student.branch.lower() == d.eligible_branch.lower())
            and student.cgpa >= d.minimum_cgpa
        )

        result.append({
            "id": d.id,
            "company_name": d.company.company_name,
            "job_title": d.job_title,
            "job_description": d.job_description,
            "eligible_branch": d.eligible_branch,
            "minimum_cgpa": d.minimum_cgpa,
            "eligible_year": d.eligible_year,
            "application_deadline": d.application_deadline.strftime('%Y-%m-%d'),
            "status": d.status,
            "already_applied": already_applied,
            "is_eligible": is_eligible
        })

    if not has_filters:
        cache.set(cache_key, result, timeout=180)  # cache for 3 minutes

    return jsonify(result), 200


# ---------- drive detail ----------

@student_bp.route('/drives/<int:drive_id>', methods=['GET'])
@student_required
def get_drive_detail(drive_id):
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    if drive.status != 'open':
        return jsonify({"error": "This drive is not available"}), 400

    already_applied = Application.query.filter_by(
        student_id=student.id, drive_id=drive.id
    ).first() is not None

    is_eligible = (
        (drive.eligible_branch.lower() == 'all' or student.branch.lower() == drive.eligible_branch.lower())
        and student.cgpa >= drive.minimum_cgpa
    )

    return jsonify({
        "id": drive.id,
        "company_name": drive.company.company_name,
        "job_title": drive.job_title,
        "job_description": drive.job_description,
        "eligible_branch": drive.eligible_branch,
        "minimum_cgpa": drive.minimum_cgpa,
        "eligible_year": drive.eligible_year,
        "application_deadline": drive.application_deadline.strftime('%Y-%m-%d'),
        "status": drive.status,
        "already_applied": already_applied,
        "is_eligible": is_eligible
    }), 200


# ---------- apply to drive ----------

@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_to_drive(drive_id):
    current_user = json.loads(get_jwt_identity())
    user = User.query.get(current_user['id'])
    if not user or not user.is_active:
        return jsonify({"error": "Your account is inactive. Cannot apply."}), 403

    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    if drive.status != 'open':
        return jsonify({"error": "This drive is not accepting applications right now"}), 400

    if drive.application_deadline < datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0):
        return jsonify({"error": "Application deadline has passed"}), 400

    if drive.company.is_blacklisted:
        return jsonify({"error": "This company is not available"}), 400

    # Eligibility checks
    if drive.eligible_branch.lower() != 'all' and student.branch.lower() != drive.eligible_branch.lower():
        return jsonify({
            "error": f"Your branch ({student.branch}) does not match the required branch ({drive.eligible_branch})"
        }), 400

    if student.cgpa < drive.minimum_cgpa:
        return jsonify({
            "error": f"Your CGPA ({student.cgpa}) is below the minimum required ({drive.minimum_cgpa})"
        }), 400

    # Duplicate application check
    existing = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()
    if existing:
        return jsonify({"error": "You have already applied for this placement drive."}), 409

    new_application = Application(
        student_id=student.id,
        drive_id=drive.id,
        status='applied'
    )
    db.session.add(new_application)

    try:
        db.session.commit()
        # Invalidate drives cache so already_applied flag updates
        cache.delete('student_drives')
        return jsonify({
            "message": "Application submitted successfully",
            "application_id": new_application.id
        }), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to submit application"}), 500


# ---------- my applications ----------

@student_bp.route('/applications', methods=['GET'])
@student_required
def my_applications():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    applications = Application.query.filter_by(student_id=student.id).order_by(
        Application.applied_at.desc()
    ).all()

    result = []
    for app in applications:
        drive = app.drive
        result.append({
            "application_id": app.id,
            "company_name": drive.company.company_name,
            "job_title": drive.job_title,
            "applied_at": app.applied_at.strftime('%Y-%m-%d %H:%M'),
            "status": app.status,
            "drive_id": drive.id,
            "interview_date": app.interview_date.strftime('%Y-%m-%d %H:%M') if app.interview_date else None
        })

    return jsonify(result), 200


# ---------- placement history ----------

@student_bp.route('/history', methods=['GET'])
@student_required
def placement_history():
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    sort_order = request.args.get('sort', 'latest')
    query = Application.query.filter_by(student_id=student.id)

    if sort_order == 'oldest':
        query = query.order_by(Application.applied_at.asc())
    else:
        query = query.order_by(Application.applied_at.desc())

    applications = query.all()

    history = {"applied": [], "shortlisted": [], "selected": [], "rejected": []}

    for app in applications:
        drive = app.drive
        entry = {
            "application_id": app.id,
            "company_name": drive.company.company_name,
            "job_title": drive.job_title,
            "applied_at": app.applied_at.strftime('%Y-%m-%d %H:%M'),
            "status": app.status
        }
        if app.status in history:
            history[app.status].append(entry)

    return jsonify(history), 200


# ---------- CSV export ----------

@student_bp.route('/export', methods=['POST'])
@student_required
def trigger_export():
    """
    Trigger CSV export of the student's placement history.
    Returns 202 immediately while Celery generates the file in the background.
    """
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    try:
        from backend.tasks.export import generate_student_csv
        result = generate_student_csv.delay(student.id)
        return jsonify({
            "message": "Export started. Your CSV will be ready shortly.",
            "task_id": str(result.id) if hasattr(result, 'id') else "sync"
        }), 202
    except Exception as e:
        return jsonify({"error": f"Failed to start export: {str(e)}"}), 500


@student_bp.route('/export/download', methods=['GET'])
@student_required
def download_export():
    """
    Download the most recently generated CSV file for this student.
    """
    student = get_current_student()
    if not student:
        return jsonify({"error": "Student profile not found"}), 404

    os.makedirs(EXPORTS_FOLDER, exist_ok=True)

    # Find the latest export file for this student
    prefix = f"student_{student.id}_"
    files = [
        f for f in os.listdir(EXPORTS_FOLDER)
        if f.startswith(prefix) and f.endswith('.csv')
    ]

    if not files:
        return jsonify({"error": "No export file found. Please trigger an export first."}), 404

    # Sort by name (includes timestamp) to get the latest
    files.sort(reverse=True)
    latest_file = os.path.join(EXPORTS_FOLDER, files[0])

    return send_file(
        latest_file,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f"placement_history_student_{student.id}.csv"
    )
