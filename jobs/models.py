from django.db import models

class Job(models.Model):
    title = models.CharField(max_length=255, help_text="Job title in Urdu, e.g. ڈرائیوری")
    description = models.TextField(help_text="Full job description in Urdu")
    location = models.CharField(max_length=255, help_text="Location in Urdu, e.g. لاہور")
    salary = models.CharField(max_length=100, help_text="Salary in Urdu/Digits, e.g. 25000")
    contact_number = models.CharField(max_length=20)
    category = models.CharField(max_length=100, help_text="e.g. Driver, Cook, Guard (in Urdu)")
    posted_at = models.DateTimeField(auto_now_add=True)
    
    # Placeholder for generated TTS audio
    audio_file = models.FileField(upload_to='job_audio/', null=True, blank=True)

    # Provider fields
    posted_by = models.ForeignKey('users.User', on_delete=models.CASCADE, null=True, blank=True, related_name='posted_jobs')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.location}"
