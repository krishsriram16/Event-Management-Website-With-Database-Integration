from flask import Flask, request, jsonify, render_template, send_from_directory
import mysql.connector
from datetime import datetime
import os
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Database configuration
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '1234'
DB_NAME = 'event_management'

# Database connection function
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            autocommit=True
        )
        return conn
    except mysql.connector.Error as err:
        logger.error(f"Database connection error: {err}")
        raise

def init_db():
    try:
        # First, connect without specifying the database to create it
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Drop existing database if it exists
        cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
        conn.commit()
        
        # Create new database
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
        conn.commit()
        
        # Close connection and reconnect with the database
        cursor.close()
        conn.close()
        
        # Now create the table
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS requests (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                request_type VARCHAR(100) NOT NULL,
                event_date DATE,
                message TEXT,
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert a test entry
        cursor.execute('''
            INSERT INTO requests (name, email, phone, request_type, message)
            VALUES (%s, %s, %s, %s, %s)
        ''', (
            'Test User',
            'test@example.com',
            '1234567890',
            'Test Request',
            'This is a test entry'
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.debug("Database and tables initialized successfully")
        logger.debug("Test entry added to database")
    except mysql.connector.Error as err:
        logger.error(f"Error initializing database: {err}")
        raise

@app.route('/')
def index():
    return send_from_directory('.', 'landing.html')

@app.route('/event.html')
def event_html():
    return send_from_directory('public', 'event.html')

@app.route('/admin')
def admin_page():
    return send_from_directory('public/event.html', 'admin.html')

@app.route('/submit_booking', methods=['POST'])
def submit_booking():
    try:
        data = request.json
        logger.debug(f"Received booking data: {data}")
        
        # Validate required fields
        required_fields = ['name', 'email', 'phone', 'eventType']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400
        
        # Map eventType to request_type
        event_type_map = {
            'Wedding': 'Wedding Event',
            'Birthday': 'Birthday Party',
            'Concert': 'Concert Event',
            'Conference': 'Conference',
            'Exhibition': 'Exhibition',
            'Gaming': 'Gaming Event',
            'Party': 'Party',
            'Sports': 'Sports Event',
            'Webinar': 'Webinar'
        }
        
        request_type = event_type_map.get(data['eventType'], 'Contact Inquiry')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Insert the request
        cursor.execute('''
            INSERT INTO requests (name, email, phone, request_type, event_date, message)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (
            data['name'],
            data['email'],
            data['phone'],
            request_type,
            data.get('date'),  # Using 'date' field from form
            data.get('message', '')
        ))
        
        # Get the ID of the inserted row
        request_id = cursor.lastrowid
        
        logger.debug(f"Successfully added request with ID: {request_id}")
        return jsonify({
            "success": True, 
            "message": "Booking submitted successfully",
            "id": request_id
        })
    except mysql.connector.Error as err:
        logger.error(f"Database error in submit_booking: {err}")
        return jsonify({"success": False, "message": str(err)}), 500
    except Exception as e:
        logger.error(f"Error in submit_booking: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/get_requests', methods=['GET'])
def get_requests():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT * FROM requests ORDER BY created_at DESC')
        requests = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        logger.debug(f"Retrieved {len(requests)} requests from database")
        return jsonify({"success": True, "requests": requests})
    except mysql.connector.Error as err:
        logger.error(f"Database error getting requests: {err}")
        return jsonify({"success": False, "message": str(err)}), 500
    except Exception as e:
        logger.error(f"Error getting requests: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/update_request_status', methods=['POST'])
def update_request_status():
    try:
        data = request.json
        logger.debug(f"Updating request {data['id']} to status: {data['status']}")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if request exists
        cursor.execute('SELECT id FROM requests WHERE id = %s', (data['id'],))
        if not cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({"success": False, "message": f"Request with ID {data['id']} not found"}), 404
        
        cursor.execute('UPDATE requests SET status = %s WHERE id = %s',
                       (data['status'], data['id']))
        
        cursor.close()
        conn.close()
        
        logger.debug(f"Successfully updated request {data['id']} to status: {data['status']}")
        return jsonify({"success": True, "message": "Status updated successfully"})
    except mysql.connector.Error as err:
        logger.error(f"Database error updating request status: {err}")
        return jsonify({"success": False, "message": str(err)}), 500
    except Exception as e:
        logger.error(f"Error updating request status: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/delete_request', methods=['POST'])
def delete_request():
    try:
        data = request.json
        logger.debug(f"Attempting to delete request with ID: {data['id']}")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if request exists
        cursor.execute('SELECT id FROM requests WHERE id = %s', (data['id'],))
        if not cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({"success": False, "message": f"Request with ID {data['id']} not found"}), 404
        
        cursor.execute('DELETE FROM requests WHERE id = %s', (data['id'],))
        
        cursor.close()
        conn.close()
        
        logger.debug(f"Successfully deleted request with ID: {data['id']}")
        return jsonify({"success": True, "message": "Request deleted successfully"})
    except mysql.connector.Error as err:
        logger.error(f"Database error deleting request: {err}")
        return jsonify({"success": False, "message": str(err)}), 500
    except Exception as e:
        logger.error(f"Error deleting request: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/admin_login', methods=['POST'])
def admin_login():
    try:
        data = request.json
        logger.debug(f"Admin login attempt: {data.get('username')}")
        
        # Check credentials
        if data.get('username') == 'admin' and data.get('password') == 'admin123':
            return jsonify({"success": True, "message": "Login successful"})
        else:
            return jsonify({"success": False, "message": "Invalid credentials"}), 401
    except Exception as e:
        logger.error(f"Error in admin login: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/<path:path>')
def serve_static(path):
    try:
        # Try to serve from public directory first
        return send_from_directory('public', path)
    except:
        # If not found, try to serve from root directory
        try:
            return send_from_directory('.', path)
        except:
            return "File not found", 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
