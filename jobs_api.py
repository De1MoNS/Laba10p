from flask import Blueprint, jsonify, request
from models import Jobs
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

engine = create_engine('sqlite:///mars_explorer.db')
Session = sessionmaker(bind=engine)
jobs_bp = Blueprint('jobs_api', __name__, url_prefix='/api/jobs')

@jobs_bp.route('/', methods=['GET'])
def get_jobs():
    s = Session()
    jobs = s.query(Jobs).all()
    res = [{
        'id': j.id,
        'team_leader': j.team_leader,
        'job': j.job,
        'work_size': j.work_size,
        'collaborators': j.collaborators,
        'start_date': j.start_date.isoformat() if j.start_date else None,
        'end_date': j.end_date.isoformat() if j.end_date else None,
        'is_finished': j.is_finished
    } for j in jobs]
    s.close()
    return jsonify(res)

@jobs_bp.route('/<int:job_id>', methods=['GET'])
def get_job(job_id):
    s = Session()
    j = s.query(Jobs).filter(Jobs.id == job_id).first()
    s.close()
    if not j:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({
        'id': j.id,
        'team_leader': j.team_leader,
        'job': j.job,
        'work_size': j.work_size,
        'collaborators': j.collaborators,
        'start_date': j.start_date.isoformat() if j.start_date else None,
        'end_date': j.end_date.isoformat() if j.end_date else None,
        'is_finished': j.is_finished
    })

@jobs_bp.route('/', methods=['POST'])
def add_job():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Empty request'}), 400
    s = Session()
    job_id = data.get('id')
    if job_id:
        existing = s.query(Jobs).filter(Jobs.id == job_id).first()
        if existing:
            s.close()
            return jsonify({'error': 'Id already exists'}), 400
    try:
        job = Jobs(
            id=job_id,
            team_leader=data['team_leader'],
            job=data['job'],
            work_size=data['work_size'],
            collaborators=data.get('collaborators', ''),
            is_finished=data.get('is_finished', False)
        )
        s.add(job)
        s.commit()
        s.close()
        return jsonify({'success': 'OK'}), 201
    except KeyError as e:
        s.close()
        return jsonify({'error': f'Missing field: {str(e)}'}), 400

@jobs_bp.route('/<int:job_id>', methods=['DELETE'])
def delete_job(job_id):
    s = Session()
    j = s.query(Jobs).filter(Jobs.id == job_id).first()
    if not j:
        s.close()
        return jsonify({'error': 'Not found'}), 404
    s.delete(j)
    s.commit()
    s.close()
    return jsonify({'success': 'OK'})

@jobs_bp.route('/<int:job_id>', methods=['PUT'])
def edit_job(job_id):
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Empty request'}), 400
    s = Session()
    j = s.query(Jobs).filter(Jobs.id == job_id).first()
    if not j:
        s.close()
        return jsonify({'error': 'Not found'}), 404
    try:
        for field in ['team_leader', 'job', 'work_size', 'collaborators', 'is_finished']:
            if field in data:
                setattr(j, field, data[field])
        s.commit()
        s.close()
        return jsonify({'success': 'OK'})
    except Exception:
        s.rollback()
        s.close()
        return jsonify({'error': 'Invalid data'}), 400