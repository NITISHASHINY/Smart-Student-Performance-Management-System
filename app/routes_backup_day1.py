from flask import Blueprint 
 
main = Blueprint('main', __name__) 
 
@main.route('/') 
def home(): 
    return "?? Smart Student Performance System" 
 
@main.route('/hello') 
def hello(): 
    return "Hello World! Day 1 Complete." 
