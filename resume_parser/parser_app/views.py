from django.shortcuts import render, redirect
from pyresparser import ResumeParser
from .models import Resume, UploadResumeModelForm
from django.contrib import messages
from django.conf import settings
from django.db import IntegrityError
from django.http import HttpResponse, FileResponse, Http404
import os

def string_match_percentage(string1, string2):
    # Calculate the length of the longer string
    max_length = max(len(string1), len(string2))
    
    # Calculate the number of matching characters
    num_matches = sum(1 for char1, char2 in zip(string1, string2) if char1 == char2)
    
    # Calculate the match percentage
    match_percentage = (num_matches / max_length) * 100
    
    return match_percentage

def homepage(request):
    if request.method == 'POST':
        Resume.objects.all().delete()
        file_form = UploadResumeModelForm(request.POST, request.FILES)
        files = request.FILES.getlist('resume')
        skilldata=request.POST['skill']
        print("Skill is ",skilldata)
        resumes_data = []
        if file_form.is_valid():
            for file in files:
                try:
                    # saving the file
                    resume = Resume(resume=file)
                    resume.save()
                    
                    # extracting resume entities
                    parser = ResumeParser(os.path.join(settings.MEDIA_ROOT, resume.resume.name))
                    data = parser.get_extracted_data()
                    resumes_data.append(data)
                    resume.name               = data.get('name')
                    resume.email              = data.get('email')
                    resume.mobile_number      = data.get('mobile_number')
                    if data.get('degree') is not None:
                        resume.education      = ', '.join(data.get('degree'))
                    else:
                        resume.education      = None
                    resume.company_names      = data.get('company_names')
                    resume.college_name       = data.get('college_name')
                    resume.designation        = data.get('designation')
                    resume.total_experience   = data.get('total_experience')
                    if data.get('skills') is not None:
                        resume.skills         = ', '.join(data.get('skills'))
                        
                    else:
                        resume.skills         = None
                    if data.get('experience') is not None:
                        resume.experience     = ', '.join(data.get('experience'))
                    else:
                        resume.experience     = None
                    
                    resume.save()
                except IntegrityError:
                    messages.warning(request, 'Duplicate resume found:', file.name)
                    return redirect('homepage')
            resumes = Resume.objects.all()
            string1=resume.skills
            string2=skilldata
            string1=string1.lower()
            string2=string2.lower()
            z=string1.split(",")
            x=string2.split(",")
            print(z)
            print(x)
            for i in range(len(z)):
                z[i]=z[i].strip()
            for i in range(len(x)):
                x[i]=x[i].strip()
            c=0
            for y in x:
                if y in z:
                   c=c+1
            print(c/len(z))
            per=str(c/len(z))
            messages.success(request, 'Resumes uploaded!')
            context = {
                'resumes': resumes,
                'per':per
            }
            return render(request, 'base.html', context)
    else:
        form = UploadResumeModelForm()
    return render(request, 'base.html', {'form': form})
