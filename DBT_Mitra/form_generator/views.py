# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse


# --- PDF Generation Imports ---
import io 
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch, mm
    from PIL import Image
except Exception:
    # Do not raise during import — make PDF functionality optional.
    PDF_DEPS_AVAILABLE = False
    PDF_DEPS_ERROR_MSG = (
        "PDF generation dependencies are missing. Install with: pip install reportlab pillow"
    )
else:
    PDF_DEPS_AVAILABLE = True
    PDF_DEPS_ERROR_MSG = ""

# --- NEW PDF FORM VIEW ---
@login_required(login_url='login')
def generate_seeding_form_view(request):
    """
    Handles both displaying the form (GET) and generating the PDF (POST).
    """
    
    # List of Indian states for the dropdown
    states = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", 
        "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", 
        "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", 
        "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", 
        "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", 
        "West Bengal", "Andaman and Nicobar", "Chandigarh", "Dadra and Nagar Haveli", 
        "Daman and Diu", "Delhi", "Lakshadweep", "Puducherry"
    ]
    
    if request.method == 'POST':
        # --- PDF GENERATION LOGIC ---
        if not globals().get('PDF_DEPS_AVAILABLE', False):
            return HttpResponse(PDF_DEPS_ERROR_MSG, status=500)
        
        # 1. Get data from the form
        data = {
            'full_name': request.POST.get('full_name'),
            'bank_name': request.POST.get('bank_name'),
            'account_no': request.POST.get('account_no'),
            'aadhaar_no': request.POST.get('aadhaar_no'),
            'state': request.POST.get('state'),
            'district': request.POST.get('district'),
            'phone': request.POST.get('phone'),
            'photo': request.FILES.get('photo'),
        }

        # 2. Create an in-memory buffer
        buffer = io.BytesIO()
        
        # 3. Create the PDF canvas
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4 # Page size
        
        # --- Draw PDF Content ---
        p.setTitle("DBT Seeding Consent Form")
        
        # Helper function for drawing text
        def draw_field(y_pos, label, value):
            p.setFont("Helvetica-Bold", 12)
            p.drawString(2 * inch, y_pos, label)
            p.setFont("Helvetica", 12)
            p.drawString(3.5 * inch, y_pos, value)

        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawCentredString(width / 2.0, height - 1 * inch, "Application for Aadhaar Seeding (NPCI Mapping)")
        
        p.setFont("Helvetica", 11)
        p.drawString(1 * inch, height - 1.5 * inch, "To,")
        p.drawString(1 * inch, height - 1.7 * inch, "The Branch Manager,")
        p.drawString(1 * inch, height - 1.9 * inch, f"Bank: {data['bank_name']}")
        p.drawString(1 * inch, height - 2.1 * inch, f"District: {data['district']}, {data['state']}")
        
        # User Photo
        if data['photo']:
            try:
                # Use PIL to open the image and handle it safely
                img = Image.open(data['photo'])
                img_width, img_height = img.size
                aspect = img_height / float(img_width)
                photo_width = 1.25 * inch
                photo_height = photo_width * aspect
                
                # Draw photo on the right side
                p.drawInlineImage(img, width - 2.5 * inch, height - 2.5 * inch, width=photo_width, height=photo_height)
                
            except Exception as e:
                p.drawString(width - 2.5 * inch, height - 1.5 * inch, "[Photo Error]")
        
        p.setFont("Helvetica-Bold", 12)
        p.drawString(1 * inch, height - 2.5 * inch, "Subject: Consent for Aadhaar Seeding for DBT Benefits")
        
        p.setFont("Helvetica", 11)
        p.drawString(1 * inch, height - 2.8 * inch, "Dear Sir/Madam,")
        
        # Draw User Details
        draw_field(height - 3.5 * inch, "Full Name:", data['full_name'])
        draw_field(height - 3.8 * inch, "Phone Number:", data['phone'])
        draw_field(height - 4.1 * inch, "Bank Account No.:", data['account_no'])
        draw_field(height - 4.4 * inch, "Aadhaar No.:", data['aadhaar_no'])

        # Main Text Body
        text = p.beginText(1 * inch, height - 5.2 * inch)
        text.setFont("Helvetica", 11)
        text.setLeading(14) # Line spacing
        text.textLine(f"I, {data['full_name']}, holding the above bank account, hereby give my consent")
        text.textLine("to seed my Aadhaar Number with my bank account for the purpose of receiving all")
        text.textLine("Direct Benefit Transfers (DBT) from the Government of India.")
        text.textLine(" ")
        text.textLine("I understand that if I have multiple accounts, the DBT will be credited to the last")
        text.textLine("account which was seeded with the NPCI mapper.")
        text.textLine(" ")
        text.textLine("Please update my account in the NPCI mapper for this purpose.")
        p.drawText(text)

        # Signature box
        p.setFont("Helvetica-Bold", 12)
        p.drawString(1.5 * inch, height - 7.5 * inch, "_________________________")
        p.drawString(1.5 * inch, height - 7.8 * inch, "(Signature of Applicant)")
        p.drawString(1.5 * inch, height - 8.1 * inch, f"Date: _______________")

        p.setFont("Helvetica-Bold", 12)
        p.drawString(5 * inch, height - 7.5 * inch, "_________________________")
        p.drawString(5 * inch, height - 7.8 * inch, "(Bank Official Signature)")
        
        # Footer
        p.setFont("Helvetica-Oblique", 9)
        p.drawCentredString(width / 2.0, 0.75 * inch, "--- Please print this form, sign it, and submit it to your bank branch ---")

        # --- End Drawing ---
        
        p.showPage()
        p.save()
        
        # 4. Rewind the buffer and serve the PDF
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="DBT_Seeding_Form.pdf"'
        return response

    # --- GET Request: Show the form ---
    context = {
        'states': states,
        'user_aadhaar': request.user.username if request.user.username != "123456789012" else "",
        'selected_state': request.GET.get('state', '')
    }
    # **IMPORTANT:** This path is now namespaced to the new app
    return render(request, 'form_generator/generate_seeding_form.html', context)



