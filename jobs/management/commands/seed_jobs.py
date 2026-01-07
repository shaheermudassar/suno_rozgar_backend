from django.core.management.base import BaseCommand
from jobs.models import Job

class Command(BaseCommand):
    help = 'Seeds the database with dummy Urdu jobs'

    def handle(self, *args, **kwargs):
        # Clear existing data
        Job.objects.all().delete()

        jobs_data = [
            {
                "title": "گھر کے لیے ڈرائیور درکار ہے",
                "description": "ہمیں لاہور ڈیفنس کے لیے ایک تجربہ کار ڈرائیور کی ضرورت ہے۔ تنخواہ اچھی ملے گی۔",
                "location": "لاہور ڈیفنس",
                "salary": "25000",
                "category": "ڈرائیور",
                "contact_number": "0300-1234567"
            },
            {
                "title": "باورچی چاہیے (Full Time)",
                "description": "پاکستانی اور چائنیز کھانے بنانے والا ماہر باورچی درکار ہے۔ رہائش فری۔",
                "location": "اسلام آباد F-10",
                "salary": "30000",
                "category": "باورچی",
                "contact_number": "0321-9876543"
            },
            {
                "title": "سکیورٹی گارڈ کی ضرورت",
                "description": "فیکٹری کے گیٹ کے لیے ہوشیار اور صحت مند گارڈ چاہیے۔",
                "location": "کراچی کورنگی انڈسٹریل ایریا",
                "salary": "20000",
                "category": "گارڈ",
                "contact_number": "0333-5555555"
            },
            {
                "title": "مستری برائے تعمیرات",
                "description": "ایک ماہر راج مستری کی ضرورت ہے جو تعمیراتی کام جانتا ہو۔",
                "location": "Rawalpindi", # Mixing English to test mixed search
                "salary": "1500 daily",
                "category": "مستری",
                "contact_number": "0345-1112222"
            },
             {
                "title": "گھر کی صفائی کے لیے ملازمہ",
                "description": "گھر کا جھاڑو پوچا اور برتن دھونے کے لیے خاتون ملازمہ چاہیے۔",
                "location": "گلبرگ لاہور",
                "salary": "18000",
                "category": "ملازمہ",
                "contact_number": "0300-0000000"
            }
        ]

        for job in jobs_data:
            Job.objects.create(**job)
            
        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {len(jobs_data)} jobs'))
