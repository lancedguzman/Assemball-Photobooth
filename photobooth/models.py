import uuid
from django.db import models

class PhotoSession(models.Model):
    TYPE_CHOICES = [
        ('collage', '1x3 Collage'),
        ('gif', 'Animated GIF'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    session_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    user_message = models.CharField(max_length=200, blank=True)
    final_file = models.FileField(upload_to='captures/')

    def __str__(self):
        return f"{self.session_type} - {self.id}"


class IndividualPhoto(models.Model):
    # related_name='photos' is CRITICAL. It allows session.photos.all() to work.
    session = models.ForeignKey(PhotoSession, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='individual_photos/')
    index = models.PositiveIntegerField() # To track order (0, 1, 2)

    class Meta:
        ordering = ['index']
        unique_together = ('session', 'index')
