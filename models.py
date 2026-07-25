from django.db import models

from django.db import models
from django.utils.timezone import now


class User_data(models.Model):
    
    userid = models.AutoField(primary_key=True)  
    username = models.CharField(max_length=255, unique=True,default="####")
    email = models.EmailField(max_length=255, unique=True,default="####")
    publickey = models.CharField(max_length=512,default="###")
    paddress = models.TextField(max_length=512,default="###")
    def __str__(self):
        return self.username
    

from django.db import models

from django.db import models

class DetectedPlates(models.Model):
    id = models.AutoField(primary_key=True)  
    user_paddress = models.CharField(max_length=255, default="paddress", db_index=True)
    plate_text = models.CharField(max_length=255, db_index=True)
    image_paths = models.JSONField(blank=True, null=True)  # Changed to JSONField for multiple images
    video_path = models.TextField(default="video")  # Changed to TextField for longer paths
    video_hash = models.CharField(max_length=255, blank=True, null=True)  
    image_hashes = models.JSONField(blank=True, null=True)  
    latitude = models.CharField(max_length=50, blank=True, null=True)
    longitude = models.CharField(max_length=50, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Plate: {self.plate_text} | User Address: {self.user_paddress}"

