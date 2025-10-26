from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from parser import extract_text_from_file, parse_resume
from sheets import add_candidate
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET"])
def home():
    return "✅ WhatsApp Resume Parser is live on Render!"

@app.route("/upload", methods=["POST"])
def upload_resume():
    file = request.files['resume']
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    text = extract_text_from_file(file_path)
    candidate = parse_resume(text)
    add_candidate(candidate["name"], candidate["email"], candidate["phone"])
    return f"✅ Resume of {candidate['name']} processed and saved!"

# # 🟢 NEW ENDPOINT FOR WHATSAPP
# @app.route("/whatsapp", methods=["POST"])
# def whatsapp_reply():
#     msg = request.form.get('Body')
#     sender = request.form.get('From')

#     print(f"📩 Message from {sender}: {msg}")

#     resp = MessagingResponse()

#     if 'resume' in msg.lower():
#         resp.message("📄 Please upload your resume as a document here.")
#     else:
#         resp.message("👋 Hi! Send your resume (PDF/DOCX) to extract details.")

#     return str(resp)

# if __name__ == "__main__":
#     app.run(port=5000, debug=True)


# import requests
# from flask import Flask, request
# from parser import extract_text_from_file, parse_resume
# from sheets import add_candidate
# import os

# app = Flask(__name__)
# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    # Check if Twilio sent media
    num_media = int(request.form.get("NumMedia", 0))
    
    if num_media > 0:
        media_url = request.form.get("MediaUrl0")
        media_type = request.form.get("MediaContentType0")
        filename = f"uploads/resume.{media_type.split('/')[-1]}"
        
        # Download file from Twilio
        r = requests.get(media_url)
        with open(filename, "wb") as f:
            f.write(r.content)
        
        # Extract text and parse
        text = extract_text_from_file(filename)
        candidate = parse_resume(text)
        
        # Add to Google Sheet
        add_candidate(candidate["name"], candidate["email"], candidate["phone"])
        
        return f"✅ Resume of {candidate['name']} processed!"
    
    return "No file received", 400

# if __name__ == "__main__":
#     app.run(port=5000, debug=True)