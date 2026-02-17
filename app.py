"""
PocketPPT - Flask Backend Application
Updated for Vercel Deployment
"""

from flask import Flask, render_template, request, jsonify, abort
from flask_mail import Mail, Message
from datetime import datetime
import os
import logging
import re
from dotenv import load_dotenv
from data import BLOG_POSTS

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Email Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('EMAIL_USER', 'pocketppt1@gmail.com')
app.config['MAIL_PASSWORD'] = os.getenv('EMAIL_PASSWORD', '')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('EMAIL_USER', 'pocketppt1@gmail.com')

# Initialize Mail
try:
    mail = Mail(app)
    logger.info("✅ Mail configured successfully")
except Exception as e:
    logger.error(f"❌ Mail configuration error: {str(e)}")

def is_valid_email(email):
    """Proper email validation using regex"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_valid_phone(phone):
    """Validate phone number"""
    if not phone:
        return False
    # Remove common phone number formatting characters
    cleaned = re.sub(r'[\s+\-\(\)]', '', phone)
    return cleaned.isdigit() and len(cleaned) >= 10

def create_html_email_template(form_data):
    """Creates HTML email template for order confirmation"""
    submission_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    order_id = f"PocketPPT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Calculate price
    slides = int(form_data.get('slides', 5))
    base_price = 49
    additional_slides = max(0, slides - 5)
    additional_cost = additional_slides * 5
    total_price = base_price + additional_cost
    
    # Get form data with defaults
    name = form_data.get('name', 'N/A')
    phone = form_data.get('phone', 'N/A')
    email = form_data.get('email', 'N/A')
    university = form_data.get('university', 'Not specified')
    title = form_data.get('title', 'N/A')
    slides_count = form_data.get('slides', '0')
    deadline = form_data.get('deadline', 'N/A')
    design_style = form_data.get('design_style', 'Professional').capitalize()
    instructions = form_data.get('instructions', '')
    
    # Create instructions section if present
    instructions_html = ""
    if instructions and instructions.strip():
        instructions_html = f"""
        <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin-top: 10px;">
            <strong style="color: #ff0080;">📝 Special Instructions:</strong>
            <p style="margin-top: 5px;">{instructions}</p>
        </div>
        """
    
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>New PocketPPT Order</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 28px;
            }}
            .content {{
                padding: 30px;
            }}
            .section {{
                margin-bottom: 25px;
                border-bottom: 1px solid #eee;
                padding-bottom: 20px;
            }}
            .section h2 {{
                color: #667eea;
                margin-top: 0;
                margin-bottom: 15px;
                font-size: 18px;
            }}
            .info-row {{
                margin-bottom: 10px;
            }}
            .info-label {{
                font-weight: bold;
                color: #555;
                display: inline-block;
                width: 120px;
            }}
            .info-value {{
                color: #333;
                display: inline-block;
            }}
            .footer {{
                background: #f9f9f9;
                padding: 20px;
                text-align: center;
                color: #666;
                font-size: 12px;
            }}
            .price {{
                background: #667eea;
                color: white;
                padding: 15px;
                text-align: center;
                font-size: 24px;
                font-weight: bold;
                border-radius: 5px;
                margin-top: 20px;
            }}
            .order-id {{
                color: #667eea;
                font-size: 14px;
                margin-bottom: 10px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📊 PocketPPT</h1>
                <p>New Order Received</p>
            </div>
            
            <div class="content">
                <div class="order-id">Order ID: #{order_id}</div>
                
                <div class="section">
                    <h2>👤 Personal Information</h2>
                    <div class="info-row">
                        <span class="info-label">Name:</span>
                        <span class="info-value">{name}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Phone:</span>
                        <span class="info-value">{phone}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Email:</span>
                        <span class="info-value">{email}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">University:</span>
                        <span class="info-value">{university}</span>
                    </div>
                </div>
                
                <div class="section">
                    <h2>📋 Presentation Details</h2>
                    <div class="info-row">
                        <span class="info-label">Title:</span>
                        <span class="info-value">{title}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Slides:</span>
                        <span class="info-value">{slides_count}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Deadline:</span>
                        <span class="info-value">{deadline}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Design Style:</span>
                        <span class="info-value">{design_style}</span>
                    </div>
                    {instructions_html}
                </div>
                
                <div class="price">
                    Total Amount: ₹{total_price}
                </div>
            </div>
            
            <div class="footer">
                <p>Submitted on: {submission_time}</p>
                <p>© 2026 PocketPPT - Starting from ₹49</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_template

@app.route('/')
def index():
    """Render the main page"""
    try:
        return render_template('index.html', blogs=BLOG_POSTS)
    except Exception as e:
        logger.error(f"Error rendering index: {str(e)}")
        return f"Error loading page: {str(e)}", 500

@app.route('/blog/<int:blog_id>')
def blog_post(blog_id):
    """Render individual blog post"""
    try:
        blog = BLOG_POSTS.get(blog_id)
        if not blog:
            abort(404)
        return render_template('blog_post.html', blog=blog, blog_id=blog_id)
    except Exception as e:
        logger.error(f"Error rendering blog post: {str(e)}")
        return f"Error loading blog post: {str(e)}", 500

@app.route('/submit-order', methods=['POST'])
def submit_order():
    """Handle form submission and send email"""
    try:
        # Get form data
        form_data = {
            'name': request.form.get('name', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'email': request.form.get('email', '').strip(),
            'university': request.form.get('university', '').strip(),
            'title': request.form.get('title', '').strip(),
            'slides': request.form.get('slides', '5').strip(),
            'deadline': request.form.get('deadline', '').strip(),
            'instructions': request.form.get('instructions', '').strip(),
            'design_style': request.form.get('design_style', 'professional').strip()
        }

        logger.info(f"📝 Received order from: {form_data['name']}")

        # Validate required fields
        required_fields = ['name', 'phone', 'email', 'title', 'slides', 'deadline']
        missing_fields = [field for field in required_fields if not form_data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'message': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400

        # Validate email format
        if not is_valid_email(form_data['email']):
            return jsonify({
                'success': False,
                'message': 'Please enter a valid email address'
            }), 400

        # Validate phone
        if not is_valid_phone(form_data['phone']):
            return jsonify({
                'success': False,
                'message': 'Please enter a valid phone number (min 10 digits)'
            }), 400

        # Validate deadline is not in the past
        try:
            deadline_date = datetime.strptime(form_data['deadline'], '%Y-%m-%d').date()
            if deadline_date < datetime.now().date():
                return jsonify({
                    'success': False,
                    'message': 'Deadline cannot be in the past'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid deadline format'
            }), 400

        # Check if email password is configured
        if not app.config['MAIL_PASSWORD']:
            logger.error("❌ EMAIL_PASSWORD not set in environment variables")
            return jsonify({
                'success': False,
                'message': 'Email service not configured. Please contact support.'
            }), 500

        # Create and send email
        msg = Message(
            subject=f'🚀 New PocketPPT Order - {form_data["name"]}',
            recipients=[app.config['MAIL_USERNAME']],
            html=create_html_email_template(form_data)
        )
        mail.send(msg)
        logger.info(f"✅ Email sent successfully for {form_data['name']}")

        return jsonify({
            'success': True,
            'message': 'Order submitted successfully! We will contact you within 24 hours.'
        }), 200

    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Error submitting order. Please try again.'
        }), 500

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)