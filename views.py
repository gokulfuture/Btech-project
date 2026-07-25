from django.http import HttpResponse, JsonResponse
from myapp.blockchain import *
from myapp.models import *
from django.shortcuts import redirect, render
from django.db.models import Q
import time
import cgi
import requests
import datetime
import smtplib
from web3 import Web3
import ipfshttpclient
from web3 import Web3
import json
import cv2
from ultralytics import YOLO
from django.views.decorators.csrf import csrf_exempt
import pytesseract
from django.templatetags.static import static
import os
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import cv2
import pytesseract
import ipfshttpclient
from django.http import JsonResponse
from ultralytics import YOLO
from django.views.decorators.csrf import csrf_exempt
import geocoder  

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'
videohash = ""
imagehash = []

# Create your views here.
def index(request):

    return render(request,"index.html")


def index_d(request):
    return render(request,'index_d.html')

def login(request):

    return render(request,"login.html")

def register(request):

    return render(request,"register.html")


def register_user(request):
    if request.method == 'POST':
        # Get the POST data
        username = request.POST.get('username')
        print(username)
        email = request.POST.get('email')
        print(email)
        publickey = request.POST.get('publickey')
        print(publickey)
        paddress = request.POST.get('paddress')
        

        obj1=User_data.objects.filter(username=username)
        if obj1.count()>0:
            return HttpResponse("<script>alert('Username already exists');window.location.href='/register/';</script>")
        if verify_addr(publickey):
            return HttpResponse("<script>alert('Address does not belong to blockchain');window.location.href='/register/';</script>") 

        new_user = User_data(
            username=username,
            email=email,
            publickey=publickey,
            paddress=paddress
        )
        new_user.save()

        # Return the success response with the user ID
        return HttpResponse("<script>alert('Registeration completed successfully');window.location.href='/login/';</script>")

    return HttpResponse("<script>alert('Registeration failed!');window.location.href='/register/';</script>")


from django.shortcuts import render

def login_user(request):
    if request.method == 'POST':
        # Get the POST data
        username = request.POST.get('username')
        print(username)
    
        publickey = request.POST.get('publickey')
        print(publickey)

      

        if username == "administration" and publickey == "0x95db1EDB8F7Ba76874C73875662b08b6F32e7B89":
            request.session['username'] = username
            return render(request, 'index_d.html')

        obj1 = User_data.objects.filter(username=username)
        if obj1:
            request.session['username'] = username
            return HttpResponse("<script>alert('Login Successful');window.location.href='/capture/';</script>")
       
        return HttpResponse("<script>alert('Invalid credentials');window.location.href='/login/';</script>")

    return HttpResponse("<script>alert('Login failed!');window.location.href='/login/';</script>")


def capture(request):

    return render(request,"capture.html")




def fetch_nearest_places(latitude, longitude):
    print(latitude)
    print(longitude)
    api_key = 'AIzaSyCjGZMcRaqX3WFFTX9fTCjfnrgRrVAsg3A'
      
    police_url = f'https://maps.googleapis.com/maps/api/place/nearbysearch/json?location={latitude},{longitude}&radius=1000000&type=police&key={api_key}'

    print(f"Fetching police station data from: {police_url}")
    
    try:
        police_response = requests.get(police_url)

        if police_response.status_code == 200:
            police_data = police_response.json()
            nearest_police_station = police_data['results'][0]['name'] if police_data['results'] else 'No nearby police station found'
        else:
            nearest_police_station = 'Failed to fetch police station data'

        # Return the results
        return {
            'policeStation': nearest_police_station
        }

    except Exception as e:
        print(f"Error fetching places: {e}")
        return {'error': 'Failed to fetch nearby places'}
    

def send_email(subject, body):
            print("reaching....")
            smtp_username = 'mediconnectotp@gmail.com'
            smtp_password = 'fdio bdqo nhwt pous'
            smtp_server = 'smtp.gmail.com'
            smtp_port = 587
            recipient="gokulmayarukara@gmail.com"
            message = MIMEMultipart()
            message['From'] = smtp_username
            message['To'] = recipient
            message['Subject'] = subject

            message.attach(MIMEText(body, 'plain'))

            try:
                # Send email
                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(smtp_username, smtp_password)
                    server.sendmail(smtp_username, recipient, message.as_string())
                    print(f'Email sent to {recipient}')
            except Exception as e:
                print(f'Error sending email to {recipient}: {e}')


# @csrf_exempt
# def start_capture(request):
#     if request.method == "POST":
#         try:
#             # Define paths
#             model_path = "./myapp/model/best.pt"
#             model_modified_path="./myapp/model/modification.pt"
#             output_video_dir = "./myapp/static/captured_videos/"
#             detected_images_dir = "./myapp/static/detected_plates/"
#             capture_duration = 30  

#             os.makedirs(output_video_dir, exist_ok=True)
#             os.makedirs(detected_images_dir, exist_ok=True)

#             timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
#             output_video_path = os.path.join(output_video_dir, f"captured_video_{timestamp}.mp4")

#             # Load YOLO model
#             model = YOLO(model_path)
#             model1=YOLO(model_modified_path)
#             print("YOLO models loaded")

#             # Open webcam
#             cap = cv2.VideoCapture(0)
#             if not cap.isOpened():
#                 return JsonResponse({"status": "error", "message": "Could not open video capture device."})

#             # Prepare video writer
#             frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#             frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#             fourcc = cv2.VideoWriter_fourcc(*'avc1')
#             out = cv2.VideoWriter(output_video_path, fourcc, 30, (frame_width, frame_height))

#             detected_plates = set()
#             image_paths = []
#             start_time = time.time()

#             while True:
#                 ret, frame = cap.read()
#                 if not ret:
#                     return JsonResponse({"status": "error", "message": "Failed to capture frame."})

#                 # Run both models on the frame
#                 results_main = model.predict(frame, conf=0.5)
#                 results_secondary = model1.predict(frame, conf=0.5)

#                 alert_triggered = False  # Flag to track if an alert should be sent

#                 # Process results from the first model (License Plate Detection)
#                 for box in results_main[0].boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
#                     cropped_plate = frame[y1:y2, x1:x2]
#                     gray_plate = cv2.cvtColor(cropped_plate, cv2.COLOR_BGR2GRAY)
#                     extracted_text = pytesseract.image_to_string(gray_plate, config='--psm 7').strip()

#                     if extracted_text and extracted_text not in detected_plates:
#                         detected_plates.add(extracted_text)
#                         image_file_name = f"plate_{extracted_text.replace(' ', '_')}.png"
#                         image_path = os.path.join(detected_images_dir, image_file_name)
#                         cv2.imwrite(image_path, cropped_plate)
#                         image_paths.append(image_path)
#                         print(f"Saved: {image_path} (Text: {extracted_text})")

#                 # Process results from the second model (Bumper/Wheel Detection)
#                 for box in results_secondary[0].boxes:
#                     label = results_secondary[0].names[int(box.cls)]  # Get the class label
#                     print(f"Detected object: {label}")

#                     if label in ["highlight bumper", "wheel"]:  # Trigger alert if detected
#                         alert_triggered = True

#                 # Show the annotated frame
#                 annotated_frame = results_main[0].plot()
#                 out.write(annotated_frame)
#                 cv2.imshow("YOLOv8 Real-Time Detection", annotated_frame)

#                 # Send alert if needed
#                 if alert_triggered:
#                     username = request.session.get('username')
#                     if not username:
#                         return JsonResponse({"status": "error", "message": "User is not logged in."})

#                     user = User_data.objects.get(username=username)
#                     latitude, longitude = "unknown", "unknown"

#                     g = geocoder.ip('me')
#                     if g.latlng:
#                         latitude, longitude = g.latlng

#                     # Fetch nearest police station
#                     places_data = fetch_nearest_places(latitude, longitude)
#                     police_station = places_data.get("policeStation", "No police station found")

#                     # Send alert email
#                     if police_station != "No police station found":
#                         email_body = f"Alert! A detected vehicle has anomalies ({label}) at location: {latitude}, {longitude}."
#                         send_email("Urgent: Traffic Violation Alert", email_body)

#                 # Stop after 30 seconds or if 'q' is pressed
#                 if cv2.waitKey(1) & 0xFF == ord('q') or (time.time() - start_time) > capture_duration:
#                     break



#             cap.release()
#             out.release()
#             cv2.destroyAllWindows()

#             # Get user details
#             username = request.session.get('username')
#             if not username:
#                 return JsonResponse({"status": "error", "message": "User is not logged in."})

#             user = User_data.objects.get(username=username)
#             publickey = user.publickey
#             email = user.email
#             p_address = user.paddress

#             # Get latitude and longitude
#             g = geocoder.ip('me')  
#             latitude = g.latlng[0] if g.latlng else "unknown"
#             longitude = g.latlng[1] if g.latlng else "unknown"
#             location = f"{latitude},{longitude}"


#             # # Upload to IPFS
#             # with ipfshttpclient.connect() as client:
#             #     videohash = client.add(output_video_path)['Hash']
#             #     print(f"Video uploaded to IPFS: {videohash}")

#             #     imagehash = []  
#             #     for image_path in image_paths:
#             #         image_hash = client.add(image_path)['Hash']
#             #         imagehash.append(image_hash)
#             #         print(f"Image uploaded to IPFS: {image_hash}")

#             # Store data in the blockchain
#             contract = get_contract()
#             if not contract:
#                 return JsonResponse({"status": "error", "message": "Failed to retrieve contract."})
#             print("hai")
#             video_id = contract.functions.getvideoCount().call() + 1  
#             tx_hash = contract.functions.addvideo(
#                 video_id, videohash, imagehash, location, username, publickey.strip(), email, p_address
#             ).transact({'from': publickey.strip()})
#             print("hello")
#             w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
#             if w3.isConnected():
#                 print("Ethereum node connected successfully.")
#             else:
#                 print("Failed to connect to Ethereum node.")
#             print("s")
#             receipt = w3.eth.getTransactionReceipt(tx_hash)
#             print(f"Data stored on blockchain with tx hash: {tx_hash.hex()}")

#             # Save detection details to database
#             for i, plate in enumerate(detected_plates): 
#                 detected_plate = DetectedPlates(
#                     user_paddress=user.paddress, 
#                     plate_text=plate,  
#                     image_path=image_paths[i] if i < len(image_paths) else "",  # Local path
#                     video_path=output_video_path,  # Local path
#                     video_hash=videohash, 
#                     image_hashes=imagehash, 
#                     latitude=str(latitude), 
#                     longitude=str(longitude),
#                 )
#                 detected_plate.save()

#             print("Detection details saved to the database.")

#             return JsonResponse({
#                 "status": "success",
#                 "video_hash": videohash,
#                 "image_hash": imagehash,
#                 "location": location,
#                 "video_path": output_video_path,
#                 "image_paths": image_paths
#             })

#         except Exception as e:
#             return JsonResponse({"status": "error", "message": str(e)})

#     return JsonResponse({"status": "error", "message": "Invalid request method"})


@csrf_exempt
def start_capture(request):
    if request.method == "POST":
        try:
            # Define paths
            model_path = "./myapp/model/best.pt"
            model_modified_path = "./myapp/model/modification.pt"
            output_video_dir = "./myapp/static/captured_videos/"
            detected_images_dir = "./myapp/static/detected_plates/"
            capture_duration = 30  

            os.makedirs(output_video_dir, exist_ok=True)
            os.makedirs(detected_images_dir, exist_ok=True)

            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            output_video_path = os.path.join(output_video_dir, f"captured_video_{timestamp}.mp4")

            # Load YOLO model
            model = YOLO(model_path)
            model1 = YOLO(model_modified_path)
            print("YOLO models loaded")

            # Open webcam
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return JsonResponse({"status": "error", "message": "Could not open video capture device."})

            # Prepare video writer
            frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fourcc = cv2.VideoWriter_fourcc(*'avc1')
            out = cv2.VideoWriter(output_video_path, fourcc, 30, (frame_width, frame_height))

            detected_plates = set()
            image_paths = []
            start_time = time.time()

            while True:
                ret, frame = cap.read()
                if not ret:
                    return JsonResponse({"status": "error", "message": "Failed to capture frame."})

                # Run both models on the frame
                results_main = model.predict(frame, conf=0.5)
                results_secondary = model1.predict(frame, conf=0.5)

                alert_triggered = False  # Flag to track if an alert should be sent

                # Process results from the first model (License Plate Detection)
                for box in results_main[0].boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cropped_plate = frame[y1:y2, x1:x2]
                    gray_plate = cv2.cvtColor(cropped_plate, cv2.COLOR_BGR2GRAY)
                    extracted_text = pytesseract.image_to_string(gray_plate, config='--psm 7').strip()

                    if extracted_text and extracted_text not in detected_plates:
                        detected_plates.add(extracted_text)
                        image_file_name = f"plate_{extracted_text.replace(' ', '_')}.png"
                        image_path = os.path.join(detected_images_dir, image_file_name)
                        cv2.imwrite(image_path, cropped_plate)
                        image_paths.append(image_path)
                        print(f"Saved: {image_path} (Text: {extracted_text})")

                # Process results from the second model (Bumper/Wheel Detection)
                for box in results_secondary[0].boxes:
                    label = results_secondary[0].names[int(box.cls)]  # Get the class label
                    print(f"Detected object: {label}")

                    if label in ["highlight bumper", "wheel"]:  # Trigger alert if detected
                        alert_triggered = True

                # Show the annotated frame
                annotated_frame = results_main[0].plot()
                out.write(annotated_frame)
                cv2.imshow("YOLOv8 Real-Time Detection", annotated_frame)
                 # Send alert if needed
                if alert_triggered:
                    username = request.session.get('username')
                    if not username:
                        return JsonResponse({"status": "error", "message": "User is not logged in."})

                    user = User_data.objects.get(username=username)
                    latitude, longitude = "unknown", "unknown"

                    g = geocoder.ip('me')
                    if g.latlng:
                        latitude, longitude = g.latlng

                    # Fetch nearest police station
                    places_data = fetch_nearest_places(latitude, longitude)
                    police_station = places_data.get("policeStation", "No police station found")

                    # Send alert email
                    if police_station != "No police station found":
                        email_body = f"Alert! A detected vehicle has anomalies ({label}) at location: {latitude}, {longitude}."
                        send_email("Urgent: Traffic Violation Alert", email_body)



                # Stop after 30 seconds or if 'q' is pressed
                if cv2.waitKey(1) & 0xFF == ord('q') or (time.time() - start_time) > capture_duration:
                    break

            cap.release()
            out.release()
            cv2.destroyAllWindows()
           
            username = request.session.get('username')
            if not username:
                return JsonResponse({"status": "error", "message": "User is not logged in."})

            user = User_data.objects.get(username=username)
            publickey = user.publickey
            email = user.email
            p_address = user.paddress

            # Get latitude and longitude
            g = geocoder.ip('me')  
            latitude = g.latlng[0] if g.latlng else "unknown"
            longitude = g.latlng[1] if g.latlng else "unknown"
            location = f"{latitude},{longitude}"

            # Store data in the blockchain
            contract = get_contract()
            if not contract:
                return JsonResponse({"status": "error", "message": "Failed to retrieve contract."})
            print("hai")
            video_id = contract.functions.getvideoCount().call() + 1  
            tx_hash = contract.functions.addvideo(
                video_id, videohash, imagehash, location, username, publickey.strip(), email, p_address
            ).transact({'from': publickey.strip()})
            print("hello")
            w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
            if w3.isConnected():
                print("Ethereum node connected successfully.")
            else:
                print("Failed to connect to Ethereum node.")
            print("s")
            receipt = w3.eth.getTransactionReceipt(tx_hash)
            print(f"Data stored on blockchain with tx hash: {tx_hash.hex()}")
            
            detected_plate = DetectedPlates(
                user_paddress=user.paddress, 
                plate_text=", ".join(detected_plates),  
                image_paths=image_paths,  
                video_path=output_video_path,  
                video_hash="videohash_placeholder", 
                image_hashes="imagehash_placeholder",  
                latitude=str(latitude), 
                longitude=str(longitude),
            )
            detected_plate.save()

            return JsonResponse({
                "status": "success",
                "video_hash": "videohash_placeholder",
                "image_hash": ["imagehash_placeholder"],
                "location": location,
                "video_path": output_video_path,
                "image_paths": image_paths
            })
       

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "error", "message": "Invalid request method"})


def search(request):
    return render(request,'search.html')






def get_all_videos():
    contract = get_contract()
    if not contract:
        return []

    video_count = contract.functions.getvideoCount().call()
    videos = []
    
    for video_id in range(video_count):
        try:
            video_data = contract.functions.getvideos(video_id).call()
            videos.append({
                "video_hash": video_data[0],
                "image_hashes": video_data[1],  # List of image hashes
                "location": video_data[2],      # Latitude,Longitude format
                "username": video_data[3],
                "public_key": video_data[4],
                "email": video_data[5],
                "p_address": video_data[6]
            })
        except Exception as e:
            print(f"Error retrieving video {video_id}: {e}")

    return videos

def filter_videos_by_location(latitude, longitude, radius=0.01):
    """
    Fetches videos and images from the database based on location,
    returning their actual file paths instead of hashes.
    """
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except ValueError:
        return []

    # Query the SQLite database for videos/images within the given radius
    matched_videos = DetectedPlates.objects.filter(
        Q(latitude__gte=latitude - radius, latitude__lte=latitude + radius) &
        Q(longitude__gte=longitude - radius, longitude__lte=longitude + radius)
    )

    videos = []
    for video in matched_videos:
        # Prepare the data
        video_data = {
            "video_url": video.video_path,  # Use actual video path
            "image_urls": video.image_paths,  # Use actual image path
            "location": f"{video.latitude},{video.longitude}",
            "username": video.user_paddress,
            "timestamp": video.timestamp.strftime("%Y-%m-%d %H:%M:%S") if video.timestamp else None
        }
        videos.append(video_data)
        print(videos)

    return videos


def get_blockchain_data(video_hash):
    """
    Retrieves blockchain data for a given video hash.
    """
    contract = get_contract()
    if not contract:
        return {}

    try:
        video_data = contract.functions.getvideobyhash(video_hash).call()
        return {
            "video_hash": video_data[0],
            "image_hashes": video_data[1],
            "location": video_data[2],
            "username": video_data[3],
            "public_key": video_data[4],
            "email": video_data[5],
            "p_address": video_data[6],
            "blockchain_tx": f"https://etherscan.io/tx/{video_data[7]}"  # Link to blockchain transaction
        }
    except Exception as e:
        print(f"Error retrieving blockchain data: {e}")
        return {}


def fetch_files(video_data):
    # Paths for locally stored files
    local_video_path = f"static/videos/{video_data['video_hash']}.mp4"
    local_image_paths = [f"static/images/{hash}.jpg" for hash in video_data["image_paths"]]

    # IPFS retrieval links (for display)
    ipfs_video_url = f"https://ipfs.io/ipfs/{video_data['video_hash']}"
    ipfs_image_urls = [f"https://ipfs.io/ipfs/{hash}" for hash in video_data["image_paths"]]

    # Check if local files exist
    video_path = local_video_path if os.path.exists(local_video_path) else ipfs_video_url
    existing_image_paths = [
        path if os.path.exists(path) else ipfs_url
        for path, ipfs_url in zip(local_image_paths, ipfs_image_urls)
    ]

    fetched_files = {
        "video": video_path,
        "images": existing_image_paths
    }

    print(f"Fetched files: {fetched_files}")
    return fetched_files


import os
import shutil
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

def save_file(src_path, dest_folder):
    """
    Copy the file from the source path to the destination folder.
    """
    if not os.path.exists(src_path):
        return None  # If source file doesn't exist, return None
    
    # Ensure media directory exists
    os.makedirs(dest_folder, exist_ok=True)
    
    dest_path = os.path.join(dest_folder, os.path.basename(src_path))
    
    # Copy file to media folder if not already present
    if not os.path.exists(dest_path):
        shutil.copy(src_path, dest_path)
    
    return dest_path

def search_videos_by_location(request):
    if request.method == "POST":
        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")

        if not latitude or not longitude:
            return JsonResponse({"error": "Latitude and Longitude are required"}, status=400)

        try:
            latitude = float(latitude)
            longitude = float(longitude)
        except ValueError:
            return JsonResponse({"error": "Invalid latitude or longitude format"}, status=400)

        # Fetch videos based on location
        matched_videos = filter_videos_by_location(latitude, longitude)

        if not matched_videos:
            return JsonResponse({"message": "No videos found for the given location."}, status=404)

        # Ensure media directory exists
        media_folder = settings.MEDIA_ROOT

        # Save video and images to the media folder
        for video in matched_videos:
            video_path = video.get("video_url")
            image_paths = video.get("image_urls", [])

            # Save video
            saved_video_path = save_file(video_path, media_folder) if video_path else None
            video["video_url"] = settings.MEDIA_URL + os.path.basename(saved_video_path) if saved_video_path else None

            # Save images
            saved_image_paths = [save_file(img, media_folder) for img in image_paths]
            video["image_urls"] = [
                settings.MEDIA_URL + os.path.basename(img) for img in saved_image_paths if img
            ]

        return render(request, "search.html", {"videos": matched_videos})

    return render(request, "search.html")




def managedata(request):
    detected_plates = DetectedPlates.objects.all()
    grouped_data = {}

    matched_videos = []
    for video in detected_plates:
        # Prepare the data
        video_data = {
            "video_id":video.id,
            "video_url": video.video_path,  # Use actual video path
            "image_urls": video.image_paths,  # Use actual image path
            "location": f"{video.latitude},{video.longitude}",
            "username": video.user_paddress,
            "timestamp": video.timestamp.strftime("%Y-%m-%d %H:%M:%S") if video.timestamp else None
        }
        matched_videos.append(video_data)
        print(matched_videos)
      # Ensure media directory exists
    media_folder = settings.MEDIA_ROOT

    # Save video and images to the media folder
    for video in matched_videos:
        video_path = video.get("video_url")
        image_paths = video.get("image_urls", [])

        # Save video
        saved_video_path = save_file(video_path, media_folder) if video_path else None
        video["video_url"] = settings.MEDIA_URL + os.path.basename(saved_video_path) if saved_video_path else None

        # Save images
        saved_image_paths = [save_file(img, media_folder) for img in image_paths]
        video["image_urls"] = [
            settings.MEDIA_URL + os.path.basename(img) for img in saved_image_paths if img
        ]

    return render(request, "managedata.html", {"videos": matched_videos})


from web3 import Web3
import json


def delete_video_from_blockchain(video_id):
    contract = get_contract()
    if contract is None:
        return "Contract not found"  # Return a meaningful message if the contract is not found.

    blockchain_address = "http://127.0.0.1:7545"
    w3 = Web3(Web3.HTTPProvider(blockchain_address))

    if not w3.isConnected():
        return "Blockchain connection failed."

    admin_wallet = w3.eth.accounts[0]  # Ensure admin_wallet is correctly set
    private_key = "0x021ee12cdb356524107df44d54406dd9628d1603c952ec62adbbeac0a0b90b45"  # Define securely

    w3.eth.default_account = admin_wallet  # Set default account


       
    tx_hash = contract.functions.deletevideo(video_id).call({
            'from': admin_wallet,
    })
        
    return redirect('managedata')



def delete_video(request, video_id):
    try:
        
               
        video = DetectedPlates.objects.get(id=video_id)

        
        video_hash = video.video_hash

        if video_hash:
            DetectedPlates.objects.filter(id=video_id).delete()

       
        video.delete()


        # Call blockchain deletion function
        result = delete_video_from_blockchain(video_id)
        if 'deleted' in result:  
            return redirect('managedata')  
        else:
            return redirect('managedata')  

    except DetectedPlates.DoesNotExist:
        return HttpResponse("Video not found in the database.")
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}")
    

def user_list(request):
    get_user_count()
    users = User_data.objects.all()
    return render(request, 'manageuser.html', {'users': users})

def delete_user(request, user_id):
    try:
        user = User_data.objects.get(userid=user_id)  
        user.delete() 
        return redirect('user_list') 
    except User_data.DoesNotExist:
        return redirect('user_list')  
    


def get_user_from_blockchain(user_id):
    try:
        contract = get_contract()
        if contract is None:
            return "Contract not found"
        # Call the `getuser` function from the smart contract
        user_details = contract.functions.getuser(user_id).call()
        return user_details  # Returns a tuple with user details (username, publickey, email, p_address)
    except Exception as e:
        print(f"Error retrieving user from blockchain: {e}")
        return None

# Function to get total user count from the blockchain
def get_user_count():
    try:
        contract = get_contract()
        if contract is None:
            return "Contract not found"
        # Call the `getuserCount` function from the smart contract to get the total number of users
        user_count = contract.functions.getuserCount().call()
        return user_count
    except Exception as e:
        print(f"Error retrieving user count from blockchain: {e}")
        return 0
