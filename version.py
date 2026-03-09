"""
EduTrack Pro - Student Performance Management System
Version 1.0.0
"""

VERSION = {
    'major': 1,
    'minor': 0,
    'patch': 0,
    'release': 'stable'
}

def get_version_string():
    return f"{VERSION['major']}.{VERSION['minor']}.{VERSION['patch']}-{VERSION['release']}"

def get_version_info():
    return {
        'version': get_version_string(),
        'name': 'EduTrack Pro',
        'description': 'Student Performance Management System with ML',
        'author': 'NITISHASHINY',
        'features': [
            'Student CRUD Operations',
            'Advanced Search & Filters',
            'Bulk Operations',
            'Data Quality Dashboard',
            'User Authentication',
            'Role-based Access Control',
            'ML Ready'
        ]
    }