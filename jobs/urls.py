from django.urls import path
from .views import SmartJobSearchView, JobListView, JobDetailView, TextToSpeechView, VoiceSearchView, MyJobsView, JobStatusView

urlpatterns = [
    path('', JobListView.as_view(), name='job_root'), # For POST /api/jobs/
    path('search/', SmartJobSearchView.as_view(), name='smart_job_search'),
    path('list/', JobListView.as_view(), name='job_list'),
    path('detail/<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    path('my_jobs/', MyJobsView.as_view(), name='my_jobs'),
    path('<int:pk>/toggle_status/', JobStatusView.as_view(), name='toggle_status'),
    path('tts/', TextToSpeechView.as_view(), name='tts'),
    path('voice/', VoiceSearchView.as_view(), name='voice_search'),
]
