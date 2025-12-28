from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import *
from .forms import *

def home(request):
    jobs = JobModel.objects.all()
    return render(request, 'Job/home.html', {'jobs': jobs})

def register(request):
    
    if request.method == 'POST':
        username = request.POST.get('username')
        displayname = request.POST.get('displayname')
        email = request.POST.get('email')
        usertype = request.POST.get('usertype')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if password == confirm_password:
            user=jobportaluser.objects.create_user(
                username = username,
                DisplayName=displayname,
                email=email,
                UserType=usertype,
                password = password, 
            )
            
            if usertype == 'Recruiters':
                recrcreate = RecruitersModel.objects.create(jobuser = user)
                recrcreate.save()
            else:
                seekercreate = SeekerModel.objects.create(jobuser = user)
                seekercreate.save()
            return redirect('loginPage')
    return render(request, 'Job/register.html', )

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user :
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid')
    return render(request, 'Job/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
def profile(request):
    user = request.user
    if request.method == 'POST':
        if user.UserType == 'Recruiters':
            form = RecruitersForm(request.POST, request.FILES, instance=user.recruitermodel)
        else:
            form = SeekerForm(request.POST, request.FILES, instance=user.seekermodel)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        if user.UserType == 'Recruiters':
            form = RecruitersForm(instance=user.recruitermodel)
        else:
            form = SeekerForm(instance=user.seekermodel)

        context={'form': form}

        
    return render(request, 'profile.html', context )

@login_required
def job_list(request):
    jobs = JobModel.objects.all()
    return render(request, 'job_list.html', {'jobs': jobs})

@login_required
def post_job(request):
    if request.user.UserType != 'Recruiters':
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.Created_By = request.user
            job.save()
            messages.success(request, 'Job posted successfully.')
            return redirect('job_list')
    else:
        form = JobForm()
    return render(request, 'post_job.html', {'form': form})

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(JobModel, id=job_id)
    return render(request, 'job_detail.html', {'job': job})

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(JobModel, id=job_id)
    if request.user.UserType != 'Jobseekers':
        messages.error(request, 'Only job seekers can apply.')
        return redirect('job_detail', job_id=job_id)
    if jobApplyModel.objects.filter(applicant=request.user, job=job).exists():
        messages.info(request, 'You have already applied for this job.')
        return redirect('job_detail', job_id=job_id)
    if request.method == 'POST':
        form = applyseekerform(request.POST, request.FILES)
        if form.is_valid():
            application = jobApplyModel.objects.create(applicant=request.user, job=job)
            seeker_profile = form.save(commit=False)
            seeker_profile.jobuser = request.user
            seeker_profile.save()
            messages.success(request, 'Application submitted successfully.')
            return redirect('dashboard')
    else:
        form = applyseekerform()
    return render(request, 'apply_job.html', {'form': form, 'job': job})

@login_required
def dashboard(request):
    user = request.user
    if user.UserType == 'Recruiters':
        jobs = JobModel.objects.filter(Created_By=user)
        applications = jobApplyModel.objects.filter(job__Created_By=user)
        return render(request, 'recruiter_dashboard.html', {'jobs': jobs, 'applications': applications})
    else:
        applications = jobApplyModel.objects.filter(applicant=user)
        return render(request, 'seeker_dashboard.html', {'applications': applications})
