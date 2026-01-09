from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.contrib.auth.models import User # Import User model
from django.http import HttpResponse
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.views.generic.base import RedirectView
import json
from django.shortcuts import get_object_or_404
from django.db.models import Count, Q
from .models import Question, Reply
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .forms import RegistrationForm
import random
from django.contrib.auth import get_user_model
# ADD THESE:
from google import genai
from google.genai import types
# ... rest of your imports
# from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import ChatMessage  # Import the model we created in Step 1
from posts.models import KnowledgePost  # Import KnowledgePost model for knowledge hub



# --- Homepage View ---
def index_view(request):
    """
    Renders the public homepage (index.html).
    """
    return render(request, 'index.html')

# --- Favicon View ---
class FaviconRedirectView(RedirectView):
    """Redirects /favicon.ico to the static favicon file."""
    url = '/static/favicon.ico'

# --- Beneficiary (Normal User) Login ---
def user_login_view(request):
    """
    Handles the login for a normal beneficiary (non-staff).
    """
    if request.method == 'POST':
        # In a real app, this is where you'd verify the Aadhaar & OTP.
        # For this demo, we'll create/log in a test user.
        # We'll use the Aadhaar as the "username".
        
        aadhaar_username = request.POST.get('username')
        if not aadhaar_username:
            messages.error(request, "Please enter an Aadhaar number.")
            return redirect('login')

        # This is a MOCKUP flow.
        # We'll find or create a user with this username.
        user, created = User.objects.get_or_create(username=aadhaar_username)
        if created:
            user.first_name = "Demo"
            user.last_name = "User"
            user.is_staff = False # Ensure they are NOT a partner
            user.save()

        # Log the user in
        login(request, user)

        # Redirect to 'next' page if it exists (e.g. /help/), otherwise dashboard
        next_url = request.GET.get('next')
        if next_url:
            return redirect(next_url)
            
        return redirect('user_dashboard')

    return render(request, 'login_user.html')

# --- Partner (Sahayak/Staff) Login ---
def partner_login_view(request):
    """
    Handles the login for a partner/staff (Sarpanch, promoter).
    Uses Django's built-in email/password authentication.
    """
    if request.method == 'POST':
        username = request.POST.get('username') # This can be email
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('sahayak_dashboard')
        else:
            messages.error(request, "Invalid credentials or not a partner account.")
            return render(request, 'login_partner.html') # Stay on page

    return render(request, 'login_partner.html')

# --- PARTNER SIGNUP VIEW (with OTP verification) ---
def partner_signup_view(request):
    """
    Handles the registration for a new partner/staff with OTP verification.
    """
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # 1. Get cleaned data
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            phone_number = form.cleaned_data['phone_number']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            username = request.POST.get('username')

            # 2. Check for existing users
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists.")
                return redirect('partner_signup')
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                return redirect('partner_signup')

            # 3. Generate OTP (6 digits)
            otp = random.randint(100000, 999999)

            # 4. Store user data + OTP in SESSION (Temporary storage)
            request.session['signup_data'] = {
                'first_name': first_name,
                'last_name': last_name,
                'phone_number': phone_number,
                'email': email,
                'username': username,
                'password': password,
                'otp': otp
            }

            # 5. Send OTP via Email
            subject = 'Your Sahayak Partner Verification Code'
            message = f'Hello {first_name},\n\nYour OTP for account verification is: {otp}\n\nDo not share this with anyone.'
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [email]
            
            try:
                send_mail(subject, message, from_email, recipient_list)
                messages.success(request, f"OTP sent to {email}")
                return redirect('verify_otp')
            except Exception as e:
                messages.error(request, f"Error sending email: {e}")
                return redirect('partner_signup')
        else:
            # Show form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            return redirect('partner_signup')
    else:
        form = RegistrationForm()

    return render(request, 'signup_partner.html', {'form': form})


# --- Logout View ---
def logout_view(request):
    """
    Logs out any user (beneficiary or partner).
    """
    logout(request)
    return redirect('index') # Redirect to homepage


    # --- Beneficiary (Normal User) Dashboard ---
@login_required(login_url='login') # Protect this page
def user_dashboard_view(request):
    """
    Shows the dashboard for the normal user.
    Logic:
    1. Check length (must be 14).
    2. Check sum of digits:
       - Even sum: Seeded (Show Bank Name based on last digit of sum).
       - Odd sum: Not Seeded.
    """
    # Only allow non-staff users here
    if request.user.is_staff:
        return redirect('sahayak_dashboard')

    username = request.user.username
    
    # --- Logic Implementation ---
    
    # 1. Check Length
    if len(username) < 12:
        context = {
            'is_seeded': False,
            'message': "Number missing"
        }
    elif len(username) > 12:
        context = {
            'is_seeded': False,
            'message': "Extra"
        }
    else:
        # Length is exactly 14, proceed to Sum Logic
        
        # Ensure it's a number to calculate sum
        if not username.isdigit():
             context = {
                'is_seeded': False,
                'message': "Invalid format"
            }
        else:
            # Calculate sum of digits
            digit_sum = sum(int(d) for d in username)
            
            # 2. Check Even/Odd Sum
            if digit_sum % 2 == 0:
                # --- SUCCESS (Seeded) ---
                
                # Determine Bank Name based on last digit of the sum
                last_digit = digit_sum % 10
                bank_name = "Unknown Bank" # Fallback
                
                if last_digit == 0:
                    bank_name = "State Bank of India"
                elif last_digit == 2:
                    bank_name = "Union Bank of India"
                elif last_digit == 4:
                    bank_name = "Bank of Baroda"
                elif last_digit == 6:
                    bank_name = "ICICI Bank"
                elif last_digit == 8:
                    bank_name = "Punjab National Bank"
                
                # Create the success context
                context = {
                    'is_seeded': True,
                    'bank_name': bank_name,
                    # We can fake an account number using the last 4 digits of username
                    'account_no': f'XXXX-{username[-4:]}' 
                }
                
            else:
                # --- FAILED (Not Seeded) ---
                context = {
                    'is_seeded': False,
                    'message': 'No account found linked for DBT. Please visit your bank branch with your Aadhaar card and submit the seeding form.'
                }

    return render(request, 'dashboard_user.html', context)
    
# --- Partner (Sahayak/Staff) Dashboard ---
@staff_member_required(login_url='partner_login') # Protect this page
def partner_dashboard_view(request):
    """
    Shows the dashboard for the partner/staff user.
    """
    
    # --- MOCK DATA ---
    # In a real app, you'd get this from your database.
    context = {
        'assisted_count_today': 12,
        'assisted_count_total': 145
    }
    
    return render(request, 'dashboard_partner.html', context)

# --- Static Pages Views ---
def about_view(request):
    """
    Renders the About page.
    """
    return render(request, 'about.html')

def knowledge_hub_view(request):
    """
    Renders the Knowledge Hub page with all posts and search functionality.
    """
    query = request.GET.get('q')
    posts = KnowledgePost.objects.all()
    
    # Search functionality
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(author__username__icontains=query)
        )
    
    return render(request, 'knowledge_hub.html', {'posts': posts, 'query': query})


def faq_view(request):
    """
    Renders the FAQ page with all community questions and handles:
    - GET: Display all questions with pagination (6 per page for Q&A section)
    - POST: Handle new questions and replies
    """
    from django.core.paginator import Paginator
    
    questions = Question.objects.all().prefetch_related('replies', 'likes').order_by('-created_at')
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to ask questions or reply.")
            return redirect('login')
        
        # Handle new question submission
        if 'ask_question' in request.POST:
            question_text = request.POST.get('question_text', '').strip()
            if question_text:
                Question.objects.create(user=request.user, text=question_text)
                messages.success(request, "Question posted successfully!")
            else:
                messages.error(request, "Question cannot be empty.")
            return redirect('faq')
        
        # Handle reply submission
        if 'post_reply' in request.POST:
            question_id = request.POST.get('question_id')
            reply_text = request.POST.get('reply_text', '').strip()
            
            if question_id and reply_text:
                question = get_object_or_404(Question, id=question_id)
                Reply.objects.create(question=question, user=request.user, text=reply_text)
                messages.success(request, "Reply posted successfully!")
            else:
                messages.error(request, "Reply cannot be empty.")
            return redirect('faq')
    
    # Pagination: 6 questions per page for Community Q&A
    paginator = Paginator(questions, 6)
    page_number = request.GET.get('page', 1)
    try:
        questions_page = paginator.page(page_number)
    except:
        questions_page = paginator.page(1)
    
    return render(request, 'faq.html', {
        'questions': questions_page,
        'paginator': paginator,
        'page_obj': questions_page
    })


# --- DEBUG: Media Configuration View ---
def debug_media_view(request):
    """
    Debug page to check media configuration and uploaded files.
    """
    from pathlib import Path
    import os
    
    media_root = Path(settings.MEDIA_ROOT)
    
    context = {
        'media_url': settings.MEDIA_URL,
        'media_root': str(settings.MEDIA_ROOT),
        'debug': settings.DEBUG,
        'media_root_exists': media_root.exists(),
        'media_root_writable': os.access(media_root, os.W_OK) if media_root.exists() else False,
        'posts': KnowledgePost.objects.all().order_by('-created_at'),
        'posts_count': KnowledgePost.objects.count(),
    }
    
    # Handle test upload
    if request.method == 'POST' and request.user.is_authenticated:
        from posts.forms import KnowledgePostForm
        form = KnowledgePostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Test post uploaded successfully!")
            return redirect('debug_media')
    
    return render(request, 'debug_media.html', context)


# --- NEW HELP PAGE VIEW ---
@login_required(login_url='login')
def help_view(request):
    return render(request, 'help.html')



# --- CONFIGURATION ---
# Define the bot's personality and knowledge boundaries here
SYSTEM_INSTRUCTION = """
You are the AI Assistant for 'DBT Mitra', a government benefits portal.
- Your tone is professional, empathetic, and clear.
- Answer clearly in short paragraphs.
- If you don't know the answer, advise the user to contact support at +91-000-000-0000.
- Do NOT answer questions unrelated to government schemes, agriculture, or portal navigation.
"""


# Keep your system instruction here
SYSTEM_INSTRUCTION = """
You are the AI Assistant for 'DBT Mitra'.
- Answer clearly in short paragraphs.
- If unsure, advise contacting support at +91-000-000-0000.
"""

@login_required
@require_http_methods(["GET", "POST"])
def chat_api_view(request):
    """
    API for the AI Chatbot using the modern google-genai library.
    """
    # Check for API Key
    if not settings.GEMINI_API_KEY:
        return JsonResponse({'error': 'API key missing'}, status=500)

    # --- GET: Load History ---
    if request.method == 'GET':
        # Load last 50 messages from PostgreSQL
        recent_messages = ChatMessage.objects.filter(user=request.user).order_by('-timestamp')[:50]
        history_data = [{'role': msg.role, 'text': msg.text} for msg in reversed(recent_messages)]
        return JsonResponse({'history': history_data})

    # --- POST: Process Message ---
    if request.method == 'POST':
        try:
            # 1. Parse User Input
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            if not user_message:
                return JsonResponse({'error': 'Empty message'}, status=400)

            # 2. Save User Message to DB
            ChatMessage.objects.create(user=request.user, role='user', text=user_message)

            # 3. Initialize the New Client
            client = genai.Client(api_key=settings.GEMINI_API_KEY)

            # 4. Format History for the New SDK
            # fetch last 20 messages (This INCLUDES the message we just saved in step 2)
            db_history = ChatMessage.objects.filter(user=request.user).order_by('-timestamp')[:20]
            
            formatted_contents = []
            for msg in reversed(db_history):
                formatted_contents.append(types.Content(
                    role=msg.role,
                    parts=[types.Part(text=msg.text)]
                ))

            # 5. Configure the AI
            generate_config = types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
                max_output_tokens=300
            )

            # 6. Generate Response
            # FIX: We pass 'formatted_contents' directly because it ALREADY includes the user's latest message
# ... inside chat_api_view ...
            response = client.models.generate_content(
                model='gemini-2.5-flash',  # <--- USE THIS
                contents=formatted_contents, 
                config=generate_config
            )
# ...



            # response = client.models.generate_content(
            #     model='gemini-1.5-flash',
            #     contents=formatted_contents, 
            #     config=generate_config
            # )

            # 7. Extract Text
            ai_text = response.text

            # 8. Save AI Response to DB
            ChatMessage.objects.create(user=request.user, role='model', text=ai_text)

            return JsonResponse({'role': 'model', 'text': ai_text})

        except Exception as e:
            print(f"Chat Error: {e}")
            # Return error details to frontend for easier debugging
            return JsonResponse({'error': f"AI Error: {str(e)}"}, status=500)
        
        

@login_required
@require_http_methods(["POST"])
def chat_clear_view(request):
    """
    API to clear chat history from the database for the logged-in user.
    """
    try:
        # Delete only this user's messages
        ChatMessage.objects.filter(user=request.user).delete()
        return JsonResponse({'status': 'success', 'message': 'History cleared'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def faq_home(request):
    # Handle Data Submission
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect('login')

        # Scenario A: User asks a new question
        if 'ask_question' in request.POST:
            content = request.POST.get('question_text')
            if content:
                Question.objects.create(user=request.user, text=content)
        
        # Scenario B: User replies to a question
        elif 'post_reply' in request.POST:
            content = request.POST.get('reply_text')
            q_id = request.POST.get('question_id')
            if content and q_id:
                question = get_object_or_404(Question, id=q_id)
                Reply.objects.create(user=request.user, question=question, text=content)
        
        return redirect('faq_home')

    # Sorting Logic: Order by most likes (Top Page)
    questions = Question.objects.annotate(like_count=Count('likes')).order_by('-like_count', '-created_at')
    
    return render(request, 'faq.html', {'questions': questions})

@login_required
def toggle_like(request, q_id):
    question = get_object_or_404(Question, id=q_id)
    if question.likes.filter(id=request.user.id).exists():
        question.likes.remove(request.user)
    else:
        question.likes.add(request.user)
    return redirect('faq')


@login_required
def delete_question(request, q_id):
    """
    Delete a question if the user is the owner or a staff member.
    """
    question = get_object_or_404(Question, id=q_id)
    
    # Check if user is the owner or a staff member
    if request.user != question.user and not request.user.is_staff:
        messages.error(request, "You can only delete your own questions.")
        return redirect('faq')
    
    question.delete()
    messages.success(request, "Question deleted successfully!")
    return redirect('faq')


@login_required
def delete_reply(request, r_id):
    """
    Delete a reply if the user is the owner or a staff member.
    """
    reply = get_object_or_404(Reply, id=r_id)
    
    # Check if user is the owner or a staff member
    if request.user != reply.user and not request.user.is_staff:
        messages.error(request, "You can only delete your own replies.")
        return redirect('faq')
    
    reply.delete()
    messages.success(request, "Reply deleted successfully!")
    return redirect('faq')


try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch, mm
    from PIL import Image
except ImportError:
    # Do NOT return from module scope. Instead, expose a flag and message
    # so views that need PDF generation can check and return an appropriate response.
    PDF_DEPS_AVAILABLE = False
    PDF_DEPS_ERROR_MSG = (
        "PDF generation dependencies are missing. Install with: pip install reportlab pillow"
    )
else:
    PDF_DEPS_AVAILABLE = True
    PDF_DEPS_ERROR_MSG = ""


def verify_otp_view(request):
    # If no data in session, kick them back to signup
    if 'signup_data' not in request.session:
        messages.error(request, "Session expired. Please sign up again.")
        return redirect('partner_signup')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        session_data = request.session.get('signup_data')
        generated_otp = session_data.get('otp')

        # 1. Verify OTP
        if str(entered_otp) == str(generated_otp):
            # 2. OTP Matches! Create the User now.
            try:
                user = User.objects.create_user(
                    first_name=session_data['first_name'],
                    last_name=session_data['last_name'],
                    username=session_data['username'],
                    email=session_data['email'],
                    password=session_data['password']
                )
                # If your custom user model has phone_number
                if hasattr(user, 'phone_number'):
                    user.phone_number = session_data['phone_number']
                
                user.is_staff = True # As per your requirement
                user.is_active = True
                user.save()

                # 3. Clear session
                del request.session['signup_data']

                messages.success(request, "Account verified and created successfully! Please login.")
                return redirect('partner_login')

            except Exception as e:
                messages.error(request, f"Error creating account: {e}")
                return redirect('partner_signup')
        else:
            messages.error(request, "Invalid OTP. Please try again.")

    return render(request, 'verify_otp.html')