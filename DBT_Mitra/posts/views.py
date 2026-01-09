from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse
import os
import time
from .models import KnowledgePost, PostComment
from .forms import KnowledgePostForm, CommentForm

from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.core.paginator import Paginator
import os
import time
from .models import KnowledgePost, PostComment
from .forms import KnowledgePostForm, CommentForm

def knowledge_hub(request):
    query = request.GET.get('q')
    posts = KnowledgePost.objects.all().order_by('-created_at')
    
    # Search functionality
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(author__username__icontains=query)
        )
    
    # Pagination: 3 posts per page
    paginator = Paginator(posts, 3)
    page_number = request.GET.get('page', 1)
    try:
        posts_page = paginator.page(page_number)
    except:
        posts_page = paginator.page(1)
    
    return render(request, 'knowledge_hub.html', {
        'posts': posts_page,
        'query': query,
        'paginator': paginator,
        'page_obj': posts_page
    })

def post_detail(request, pk):
    post = get_object_or_404(KnowledgePost, pk=pk)
    comments = post.comments.all()
    
    # Handle New Comment
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
            
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            return redirect('post_detail', pk=pk)
    else:
        form = CommentForm()

    is_liked = False
    if request.user.is_authenticated:
        if post.likes.filter(id=request.user.id).exists():
            is_liked = True

    return render(request, 'posts/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form,
        'is_liked': is_liked
    })

@login_required
def create_post(request):
    if request.method == 'POST':
        form = KnowledgePostForm(request.POST, request.FILES)
        
        # Debug: Log incoming files
        print(f"\n{'='*60}")
        print(f"[UPLOAD ATTEMPT]")
        print(f"Video file in request: {request.FILES.get('video_file')}")
        print(f"Image file in request: {request.FILES.get('image_file')}")
        print(f"Thumbnail in request: {request.FILES.get('thumbnail')}")
        
        if form.is_valid():
            try:
                # Save with commit=False first
                post = form.save(commit=False)
                post.author = request.user
                
                # Debug before save
                print(f"\n[BEFORE DATABASE SAVE]")
                print(f"  Title: {post.title}")
                print(f"  Content Type: {post.content_type}")
                print(f"  Video file obj: {post.video_file}")
                print(f"  Image file obj: {post.image_file}")
                print(f"  Thumbnail obj: {post.thumbnail}")
                
                # SAVE TO DATABASE
                post.save()
                
                # DEBUG: Check files immediately after save
                print(f"\n[IMMEDIATELY AFTER SAVE]")
                import time
                if post.video_file:
                    try:
                        path = post.video_file.path
                        exists1 = os.path.exists(path)
                        size1 = os.path.getsize(path) if exists1 else 0
                        print(f"  Video exists (0ms): {exists1}, size: {size1}")
                        
                        # Check again after 100ms
                        time.sleep(0.1)
                        exists2 = os.path.exists(path)
                        size2 = os.path.getsize(path) if exists2 else 0
                        print(f"  Video exists (100ms): {exists2}, size: {size2}")
                        
                        if exists1 and not exists2:
                            print(f"  ⚠️  FILE WAS DELETED! Created but then removed!")
                    except Exception as e:
                        print(f"  Error checking video: {e}")
                
                # Debug after database save
                print(f"\n[AFTER DATABASE SAVE]")
                print(f"  ID: {post.id}")
                
                # Check if files exist
                if post.video_file:
                    try:
                        print(f"  Video name: {post.video_file.name}")
                        print(f"  Video path: {post.video_file.path}")
                        exists = os.path.exists(post.video_file.path)
                        print(f"  Video exists on disk: {exists}")
                        if exists:
                            size = os.path.getsize(post.video_file.path)
                            print(f"  Video file size: {size} bytes")
                        else:
                            print(f"  ⚠️  VIDEO FILE NOT FOUND ON DISK!")
                    except Exception as e:
                        print(f"  Error checking video path: {e}")
                
                if post.image_file:
                    try:
                        print(f"  Image name: {post.image_file.name}")
                        print(f"  Image exists: {os.path.exists(post.image_file.path)}")
                    except Exception as e:
                        print(f"  Error checking image: {e}")
                
                if post.thumbnail:
                    try:
                        print(f"  Thumbnail name: {post.thumbnail.name}")
                        print(f"  Thumbnail exists: {os.path.exists(post.thumbnail.path)}")
                    except Exception as e:
                        print(f"  Error checking thumbnail: {e}")
                
                print(f"\n[SUCCESS] Post created with ID: {post.id}")
                print(f"{'='*60}\n")
                
                messages.success(request, f"Post '{post.title}' uploaded successfully!")
                return redirect('knowledge_hub')
                
            except Exception as e:
                print(f"\n[ERROR] Exception occurred: {e}")
                print(f"Exception type: {type(e).__name__}")
                import traceback
                traceback.print_exc()
                print(f"{'='*60}\n")
                messages.error(request, f"Error saving post: {str(e)}")
                return render(request, 'posts/create_post.html', {'form': form})
        else:
            # Form validation failed
            print(f"\n[FORM VALIDATION FAILED]")
            print(f"Errors: {form.errors}")
            print(f"Non-field errors: {form.non_field_errors()}")
            print(f"{'='*60}\n")
            
            for field, errors in form.errors.items():
                for error in errors:
                    print(f"  {field}: {error}")
                    messages.error(request, f"{field}: {error}")
    else:
        form = KnowledgePostForm()
    
    return render(request, 'posts/create_post.html', {'form': form})

@login_required
def like_post(request, pk):
    post = get_object_or_404(KnowledgePost, pk=pk)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect('post_detail', pk=pk)

@login_required
def delete_post(request, pk):
    """Delete a post if user is the author or admin"""
    post = get_object_or_404(KnowledgePost, pk=pk)
    
    # Check if user is the author or admin
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, "You don't have permission to delete this post.")
        return redirect('post_detail', pk=pk)
    
    if request.method == 'POST':
        post_title = post.title
        post.delete()
        messages.success(request, f"Post '{post_title}' has been deleted successfully.")
        return redirect('knowledge_hub')
    
    return render(request, 'posts/delete_post.html', {'post': post})