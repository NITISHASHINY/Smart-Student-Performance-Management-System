from flask import Blueprint 
 
main = Blueprint('main', __name__) 
 
# Home Page 
@main.route('/') 
def home(): 
    return "Home Page - Testing Day 2" 
