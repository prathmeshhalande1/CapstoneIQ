from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_GET, require_POST
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.db import IntegrityError
import random,json
from django.http import JsonResponse,HttpResponse
import os
# mycreated models & services
from .models import projectGroup, userProfile,Project ,GroupMembership,groupchat

def signupView(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username is already taken!')
            return redirect('signup')

        otpCode = str(random.randint(100000, 999999))
        
        request.session['signup_data'] = {
            'username': username,
            'email': email,
            'password': password,
            'otp': otpCode
        }

        sender_email = os.getenv('EMAIL_HOST_USER', '')
        send_mail(
            'Your CapstoneIQ OTP Verification Code',
            f'Your verification code is: {otpCode}',
            sender_email,
            [email],
            fail_silently=False,
        )
        messages.success(request, 'OTP sent to your email address.')
        return redirect('otpVerify')

    return render(request, 'accounts/signup.html')


def verifyOTPView(request):
    signupData = request.session.get('signup_data')
    if not signupData:
        messages.error(request, 'Session expired. Please sign up again.')
        return redirect('signup')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        if entered_otp == signupData['otp']:
            user = User.objects.create_user(
                username=signupData['username'], 
                email=signupData['email'], 
                password=signupData['password']
            )
            request.session.pop('signup_data', None)
            login(request, user)
            messages.success(request, 'Account verified successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid OTP. Please try again.')
    return render(request, 'accounts/otpverify.html')


def loginView(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'accounts/login.html')

def logoutView(req):
    logout(req)
    return redirect('login')

@login_required
def homeView(request):
    profile, _ = userProfile.objects.get_or_create(user=request.user)
    user_groups = projectGroup.objects.filter(
        Q(createdBy=request.user) | Q(group_members__User=profile)
    ).select_related('createdBy').prefetch_related(
        'group_members__User__user',
        'group_members__selectedProject'
    ).distinct()
    groups_data_list = []
    for group in user_groups:
        participants = [group.createdBy]
        participants.extend(
            membership.User.user
            for membership in group.group_members.all()
            if membership.User.user_id != group.createdBy_id
        )
        participants_data = [
            {
                "id": p.pk,
                "username": p.username,
                "full_name": p.get_full_name() or p.username,
                "is_creator": (p.pk == group.createdBy_id)
            }
            for p in participants
        ]
        
        creator_name = group.createdBy.get_full_name() or group.createdBy.username
        repo_count = group.group_members.exclude(selectedProject__isnull=True).count()
        groups_data_list.append({
            "id": group.pk,
            "groupName": group.groupName,
            "category_badge": getattr(group, 'category_badge', 'Academic Batch'),
            "groupCode": group.groupCode,
            "createdBy_id": group.createdBy_id,
            "creater_name":creator_name,
            "repo_count": repo_count,
            "participant_count": len(participants),
            "participants": participants_data
        })

    user_projects = profile.projects.all()
    projects_data = list(user_projects.values('id', 'title'))
    user_projects_json = json.dumps(projects_data)
    context = {
        'user_groups': user_groups,
        'user_profile': profile,
        'user_projects': user_projects,
        'user_projects_json': user_projects_json,
        'user_groups_json': groups_data_list,
    }
    return render(request, 'accounts/index.html', context)

@login_required
def create_group_view(request):
    if request.method == 'POST':
        group_name = (request.POST.get('group_name') or '').strip()
        if not group_name:
            messages.error(request, "Group name is required.")
            return redirect('home')
        try:
            group = projectGroup.objects.create(groupName=group_name, createdBy=request.user)
            profile, _ = userProfile.objects.get_or_create(user=request.user)
            GroupMembership.objects.get_or_create(User=profile, group=group)
            messages.success(request, "Group created successfully!")
        except IntegrityError:
            messages.info(request, "You already have a group with this name. Please choose a different name.")
    return redirect('home')


@login_required
def join_group_view(request):
    if request.method == 'POST':
        invite_code = request.POST.get('invite_code', '').strip().upper()
        project_id = request.POST.get('project_id')

        try:
            group = projectGroup.objects.get(groupCode=invite_code)
        except projectGroup.DoesNotExist:
            messages.error(request, "❌ Invalid invite code! Please check the code and try again.")
            return redirect('home')

        if not project_id:
            messages.error(request, "❌ Please select a project to join the group.")
            return redirect('home')

        profile, _ = userProfile.objects.get_or_create(user=request.user)
        try:
            project = Project.objects.get(id=project_id, user=profile)
            project.group = group
            project.save()
        except Project.DoesNotExist:
            messages.error(request, "❌ Selected project was not found for your account.")
            return redirect('home')

        GroupMembership.objects.update_or_create(
            User=profile,
            group=group,
            defaults={'selectedProject': project},
        )
        messages.success(request, "🎉 Successfully joined the group and linked your project!")
    return redirect('home')


@login_required
def save_repository_view(request):
    if request.method == 'POST':
        group_name = (request.POST.get('group_name') or '').strip()
        project_title = (request.POST.get('project_title') or '').strip()
        repository_url = (request.POST.get('repository_url') or '').strip()

        group = projectGroup.objects.filter(groupName=group_name).first()
        if not group:
            messages.error(request, "❌ Group not found.")
            return redirect('home')

        profile, _ = userProfile.objects.get_or_create(user=request.user)
        GroupMembership.objects.get_or_create(User=profile, group=group)
        Project.objects.create(
            user=profile,
            group=group,
            title=project_title,
            projetUrl=repository_url,
        )
        messages.success(request, "Repository saved successfully!")
    return redirect('home')


def forgot_password_view(request):
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip()
        user = User.objects.filter(email=email).first()
        if user:
            otp = random.randint(100000, 999999)
            request.session['reset_otp'] = str(otp)
            request.session['reset_email'] = email
            send_mail(
                subject='Your CapstoneIQ Password Reset OTP',
                message=f'Your OTP code is {otp}. It is valid for 10 minutes.',
                from_email=os.getenv('EMAIL_HOST_USER', ''),
                recipient_list=[email],
            )
            messages.success(request, 'OTP has been sent to your email.')
            return redirect('verifyAccountOtp')
        messages.error(request, 'No account found with this email address.')

    return render(request, 'accounts/forgetPassword.html')


def verify_otp_view(request):
    if request.method == 'POST':
        otp_input = request.POST.get('otp')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        session_otp = request.session.get('reset_otp')
        email = request.session.get('reset_email')

        if not session_otp or not email:
            messages.error(request, 'Session expired. Please request OTP again.')
            return redirect('forgotPassword')

        if otp_input != session_otp:
            messages.error(request, 'Invalid OTP code.')
            return render(request, 'accounts/verifyAccountOtp.html')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/verifyAccountOtp.html')

        user = User.objects.filter(email=email).first()
        if not user:
            messages.error(request, 'No account found for this email.')
            return redirect('forgotPassword')
        user.set_password(new_password)
        user.save()

        del request.session['reset_otp']
        del request.session['reset_email']

        messages.success(request, 'Password reset successful! Please log in.')
        return redirect('login')

    return render(request, 'accounts/verifyAccountOtp.html')


@login_required
def createProfileview(req):
    if req.method == 'POST':
        avatarInput = req.FILES.get('avatar')

        rollNumberInput = req.POST.get('rollNumber')
        phoneNumberInput = req.POST.get('phoneNumber')
        liveInput = req.POST.get('live')
        birthDayInput = req.POST.get('birthDay')
        fname = req.POST.get('firstName')
        lname = req.POST.get('lastName')

        profile, _ = userProfile.objects.get_or_create(user=req.user)

        if avatarInput:
            profile.avatar = avatarInput

        if birthDayInput:
            profile.birthDay = birthDayInput

        profile.rollNumber = rollNumberInput
        profile.phoneNumber = phoneNumberInput
        profile.live = liveInput
        profile.isProfileCreated =True
        req.user.first_name = fname
        req.user.last_name = lname

        req.user.save()
        profile.save()
        return redirect('/accounts/?show_profile=true')
    return redirect('home')
@login_required
def createProjectView(req):
    if req.method == 'POST':
        profile, _ = userProfile.objects.get_or_create(user=req.user)

        titleInput=req.POST.get('title')
        projetUrlInput=req.POST.get('projetUrl')
        descriptionInput=req.POST.get('description')
        statusInput=req.POST.get('status')
        buildHealthInput = req.POST.get('build_health')

        isPrivateInput = req.POST.get('isPrivate') == 'True'
        
        Project.objects.create(
            user=profile,
            title=titleInput,
            projetUrl=projetUrlInput,
            description=descriptionInput,
            status=statusInput,
            build_health=buildHealthInput,
            isPrivate=isPrivateInput
        )
    return redirect("home")

@login_required
def deleteProject(request, project_id):
    if request.method == 'POST':
        project = get_object_or_404(Project, id=project_id, user__user=request.user)
        project.delete()
        
    return redirect("home")

@login_required
def editProject(request, project_id):
    project = get_object_or_404(Project, id=project_id, user__user=request.user)
    
    if request.method == 'POST':
        project.title = request.POST.get('title')
        project.projetUrl = request.POST.get('projetUrl')
        project.description = request.POST.get('description')
        project.status = request.POST.get('status')
        project.build_health = request.POST.get('build_health')
        project.isPrivate = request.POST.get('isPrivate') == 'True'
        project.save()
        return redirect('/accounts/?show_profile=true')
    return render(request, "components/profile.html", {"project": project})

@login_required
def CreateProjectView(req):
    return render(req, 'accounts/createProject.html')

def _is_group_member(user, group):
    profile =  userProfile.objects.filter(user=user).first()

    if group.createdBy_id == user.id:
        return True

    if not profile:
        return False

    return group.group_members.filter(User=profile).exists()

@login_required
@require_GET
def get_group_messages(req,group_id):
    print("padjspojsasj")
    group = get_object_or_404(projectGroup, pk=group_id)
    if not _is_group_member(req.user, group):
        return HttpResponse("Not authorized for this group.", status=403)

    messages_qs = groupchat.objects.filter(groupid=group).select_related("sendBy")
    return render(req, "components/chatMessagesList.html", {"messages": messages_qs})

@login_required
def send_group_message(req):

    print("inside of send_group_message")

    group_id = req.POST.get("group_id")
    chat_text = req.POST.get("chat", "").strip()

    if not group_id:
        return HttpResponse("Group ID is required.", status=400)

    if not chat_text:
        return HttpResponse("Message cannot be empty.", status=400)

    group = get_object_or_404(projectGroup, pk=group_id)
    
    if not _is_group_member(req.user, group):
        return HttpResponse("Not authorized for this group.", status=403)

    msg = groupchat.objects.create(
        groupid=group,
        sendBy=req.user,
        chat=chat_text,
    )

    return render(req, "components/chatMessageBubble.html", {"msg": msg}, status=201)