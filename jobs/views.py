from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment
import io
import os

@method_decorator(csrf_exempt, name='dispatch')
class TextToSpeechView(View):
    def get(self, request):
        text = request.GET.get('text', '')
        if not text:
            return JsonResponse({'error': 'No text provided'}, status=400)
        
        try:
            # Generate Audio using Google TTS (Urdu)
            tts = gTTS(text=text, lang='ur')
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            
            response = HttpResponse(fp.read(), content_type='audio/mpeg')
            response['Content-Disposition'] = 'inline; filename="audio.mp3"'
            return response
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class VoiceSearchView(View):
    def post(self, request):
        print(f"Voice Search Request Received. FILES keys: {request.FILES.keys()}")
        if 'audio' not in request.FILES:
            print("Error: No audio file in request.FILES")
            return JsonResponse({'error': 'No audio file provided'}, status=400)
        
        audio_file = request.FILES['audio']
        print(f"Audio file received: {audio_file.name}, size: {audio_file.size}")
        
        try:
            # Convert audio to Wav (SpeechRecognition needs Wav/AIFF/FLAC)
            # pydub handles format conversion (webm/mp4/m4a -> wav)
            sound = AudioSegment.from_file(audio_file)
            
            # Export to buffer
            wav_buffer = io.BytesIO()
            sound.export(wav_buffer, format="wav")
            wav_buffer.seek(0)
            
            # Scoket-free, simple recognition
            recognizer = sr.Recognizer()
            with sr.AudioFile(wav_buffer) as source:
                audio_data = recognizer.record(source)
                # recognize_google uses the FREE public API key internally
                # It does NOT use cloud credits.
                try:
                    text = recognizer.recognize_google(audio_data, language="ur-PK")
                    print(f"Recognized Text: {text}")
                except sr.UnknownValueError:
                    print("Speech Recognition could not understand audio")
                    # Return empty text instead of error to handle partial silence gracefully? 
                    # No, let's error for now so user knows to speak louder.
                    raise sr.UnknownValueError
                
            return JsonResponse({'text': text})
            
        except sr.UnknownValueError:
            return JsonResponse({'error': 'Could not understand audio'}, status=400)
        except sr.RequestError as e:
            return JsonResponse({'error': f"Service error: {e}"}, status=500)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
from django.db.models import Q
from .models import Job
from .serializers import JobSerializer

# Common Urdu Stopwords to filter out
STOP_WORDS = {
    "میں", "کی", "کے", "کا", "کو", "ہے", "ہیں", "چاہیے", "ضرورت", 
    "اور", "یا", "سے", "پر", "تک", "اگر", "مگر", "لیکن", "بھی", "ہی", "تو"
}

class SmartJobSearchView(APIView):
    def get(self, request):
        query = request.GET.get('q', '').strip()
        if not query:
            return Response([], status=status.HTTP_200_OK)

        # 1. Tokenize query
        tokens = query.split()
        
        # 2. Filter Keywords (remove stopwords)
        keywords = [word for word in tokens if word not in STOP_WORDS]
        
        if not keywords:
            keywords = [query]

        # 2.5 English -> Urdu Mapping (Basic Dictionary)
        # If STT returns "driver", we also want to search "ڈرائیور"
        EN_TO_URDU = {
            "driver": "ڈرائیور",
            "cook": "باورچی",
            "chef": "باورچی",
            "guard": "گارڈ",
            "security": "سکیورٹی",
            "maid": "ملازمہ",
            "cleaner": "ملازمہ",
            "waiter": "ویٹر",
            "electrician": "الیکٹریشن",
            "plumber": "پلمبر",
            "carpenter": "بڑھئی",
            "painter": "پینٹر",
            "mason": "مستری",
            "labour": "مزدور",
            "worker": "ورکر",
            "job": "نوکری",
            "work": "کام",
        }
        
        expanded_keywords = set(keywords)
        for k in keywords:
            lower_k = k.lower()
            if lower_k in EN_TO_URDU:
                expanded_keywords.add(EN_TO_URDU[lower_k])
        
        final_keywords = list(expanded_keywords)
        print(f"Searching for keywords (expanded): {final_keywords}")

        # 3. Build Query
        q_objects = Q()
        for keyword in final_keywords:
            q_objects |= Q(title__icontains=keyword) | Q(description__icontains=keyword) | Q(location__icontains=keyword) | Q(category__icontains=keyword)

        jobs = Job.objects.filter(q_objects).distinct()
        
        # 4. Keyword Ranking
        scored_jobs = []
        for job in jobs:
            score = 0
            # Higher weight for Title and Category matches
            title_text = f"{job.title} {job.category}"
            desc_text = f"{job.description} {job.location}"
            
            for keyword in final_keywords:
                if keyword in title_text:
                    score += 3  # High priority
                if keyword in desc_text:
                    score += 1  # Lower priority
                    
            scored_jobs.append((score, job))
            
        scored_jobs.sort(key=lambda x: x[0], reverse=True)
        
        sorted_results = [job for score, job in scored_jobs]
        
        serializer = JobSerializer(sorted_results, many=True)
        return Response(serializer.data)



    
class JobListView(APIView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        # MVP: Trust X-User-ID header for auth if provided
        user_id = request.headers.get('X-User-ID')
        if user_id:
            from users.models import User
            try:
                request.user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                pass

    def get(self, request):
        jobs = Job.objects.filter(is_active=True).order_by('-posted_at') # Only show active jobs
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

    def post(self, request):
        print(f"Received Job Data: {request.data}")
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            if request.user.is_authenticated:
                serializer.save(posted_by=request.user)
            else:
                serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            print(f"Serializer Errors: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class MyJobsView(APIView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        user_id = request.headers.get('X-User-ID')
        if user_id:
            from users.models import User
            try:
                request.user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                pass

    def get(self, request):
        if not request.user.is_authenticated:
            return Response([])
        jobs = Job.objects.filter(posted_by=request.user).order_by('-posted_at')
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

class JobStatusView(APIView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        user_id = request.headers.get('X-User-ID')
        if user_id:
            from users.models import User
            try:
                request.user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                pass

    def post(self, request, pk):
        try:
            job = Job.objects.get(pk=pk)
        except Job.DoesNotExist:
             return Response(status=status.HTTP_404_NOT_FOUND)
             
        if job.posted_by != request.user:
             return Response({"error": "Unauthorized"}, status=403)
        
        job.is_active = not job.is_active
        job.save()
        return Response({"status": "updated", "is_active": job.is_active})

class JobDetailView(APIView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        user_id = request.headers.get('X-User-ID')
        if user_id:
            from users.models import User
            try:
                request.user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                pass

    def get_object(self, pk):
        try:
            return Job.objects.get(pk=pk)
        except Job.DoesNotExist:
            return None

    def get(self, request, pk):
        job = self.get_object(pk)
        if not job:
             return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = JobSerializer(job)
        return Response(serializer.data)

    def put(self, request, pk):
        job = self.get_object(pk)
        if not job:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        # Permission Check
        if job.posted_by != request.user:
            return Response({"error": "Unauthorized"}, status=403)

        serializer = JobSerializer(job, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        job = self.get_object(pk)
        if not job:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        if job.posted_by != request.user:
            return Response({"error": "Unauthorized"}, status=403)
            
        job.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
