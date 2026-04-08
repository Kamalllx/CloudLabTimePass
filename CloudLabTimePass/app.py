from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime, timedelta

app = Flask(__name__)

# Connect to MongoDB
client = MongoClient('get_ur_own_url')
db = client.ultimate_life_tracker

@app.route('/')
def index():
    return render_template('index.html')

# ==========================================
# GROCERY API (CRUD + Analytics)
# ==========================================

@app.route('/api/groceries', methods=['GET', 'POST'])
def groceries():
    if request.method == 'POST':
        data = request.json
        db.groceryList.insert_one({
            'item': data['item'],
            'category': data['category'],
            'quantity': float(data['quantity']),
            'price': float(data['price'])
        })
        return jsonify({"status": "success"})
    
    # GET: Retrieve all items
    items = list(db.groceryList.find())
    for item in items:
        item['_id'] = str(item['_id']) # Convert ObjectId to string for JSON
    return jsonify(items)

@app.route('/api/groceries/<id>', methods=['DELETE'])
def delete_grocery(id):
    db.groceryList.delete_one({'_id': ObjectId(id)})
    return jsonify({"status": "deleted"})

@app.route('/api/groceries/analytics', methods=['GET'])
def grocery_analytics():
    # Aggregate total spent per category for the pie chart
    pipeline = [
        {"$group": {
            "_id": "$category",
            "totalSpent": {"$sum": {"$multiply": ["$quantity", "$price"]}}
        }}
    ]
    results = list(db.groceryList.aggregate(pipeline))
    return jsonify(results)

# ==========================================
# FITNESS API (CRUD + Analytics)
# ==========================================

@app.route('/api/fitness', methods=['GET', 'POST'])
def fitness():
    if request.method == 'POST':
        data = request.json
        db.fitnessActivities.insert_one({
            'activity': data['activity'],
            'duration_mins': int(data['duration']),
            'calories_burned': int(data['calories']),
            'date': datetime.utcnow()
        })
        return jsonify({"status": "success"})
    
    # GET: Retrieve all activities
    activities = list(db.fitnessActivities.find().sort('date', -1))
    for act in activities:
        act['_id'] = str(act['_id'])
        act['date'] = act['date'].strftime("%Y-%m-%d")
    return jsonify(activities)

@app.route('/api/fitness/<id>', methods=['DELETE'])
def delete_fitness(id):
    db.fitnessActivities.delete_one({'_id': ObjectId(id)})
    return jsonify({"status": "deleted"})

@app.route('/api/fitness/analytics', methods=['GET'])
def fitness_analytics():
    # Aggregate calories burned per day for the line chart
    pipeline = [
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$date"}},
            "totalCalories": {"$sum": "$calories_burned"}
        }},
        {"$sort": {"_id": 1}} # Sort by date ascending
    ]
    results = list(db.fitnessActivities.aggregate(pipeline))
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)