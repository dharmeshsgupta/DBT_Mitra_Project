from django import forms
from .models import KnowledgePost, PostComment

def validate_file_size(file, max_size_mb=100):
    """Validate file size doesn't exceed max_size_mb"""
    if file.size > max_size_mb * 1024 * 1024:
        raise forms.ValidationError(f"File size must not exceed {max_size_mb}MB")

class KnowledgePostForm(forms.ModelForm):
    class Meta:
        model = KnowledgePost
        fields = ['title', 'content_type', 'description', 'thumbnail', 'image_file', 'video_file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full p-3 border border-neutral-300 dark:border-neutral-600 rounded-lg bg-white dark:bg-neutral-700 text-neutral-900 dark:text-white placeholder-neutral-500 dark:placeholder-neutral-400 focus:outline-none focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400',
                'placeholder': 'Enter Title',
                'required': 'required'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full p-3 border border-neutral-300 dark:border-neutral-600 rounded-lg bg-white dark:bg-neutral-700 text-neutral-900 dark:text-white placeholder-neutral-500 dark:placeholder-neutral-400 focus:outline-none focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400',
                'rows': 6,
                'placeholder': 'Write your content here...',
                'required': 'required'
            }),
            'content_type': forms.Select(attrs={
                'class': 'w-full p-3 border border-neutral-300 dark:border-neutral-600 rounded-lg bg-white dark:bg-neutral-700 text-neutral-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400',
                'required': 'required'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-neutral-900 dark:text-neutral-300 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-bold file:bg-blue-600 dark:file:bg-blue-700 file:text-white hover:file:bg-blue-700 dark:hover:file:bg-blue-600 cursor-pointer bg-white dark:bg-neutral-700 border border-neutral-300 dark:border-neutral-600 rounded-lg p-2'
            }),
            'image_file': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-neutral-900 dark:text-neutral-300 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-bold file:bg-blue-600 dark:file:bg-blue-700 file:text-white hover:file:bg-blue-700 dark:hover:file:bg-blue-600 cursor-pointer bg-white dark:bg-neutral-700 border border-neutral-300 dark:border-neutral-600 rounded-lg p-2'
            }),
            'video_file': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-neutral-900 dark:text-neutral-300 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-bold file:bg-blue-600 dark:file:bg-blue-700 file:text-white hover:file:bg-blue-700 dark:hover:file:bg-blue-600 cursor-pointer bg-white dark:bg-neutral-700 border border-neutral-300 dark:border-neutral-600 rounded-lg p-2'
            }),
        }
    
    def clean_video_file(self):
        video_file = self.cleaned_data.get('video_file')
        if video_file:
            # Check file size (max 100MB)
            if video_file.size > 100 * 1024 * 1024:
                raise forms.ValidationError("Video file must be less than 100MB")
            # Check file extension
            if not video_file.name.lower().endswith(('.mp4', '.webm', '.mov', '.avi')):
                raise forms.ValidationError("Video must be MP4, WebM, MOV, or AVI format")
        return video_file
    
    def clean_image_file(self):
        image_file = self.cleaned_data.get('image_file')
        if image_file:
            # Check file size (max 5MB)
            if image_file.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image must be less than 5MB")
            # Check file extension
            if not image_file.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                raise forms.ValidationError("Image must be JPG, PNG, or GIF format")
        return image_file
    
    def clean_thumbnail(self):
        thumbnail = self.cleaned_data.get('thumbnail')
        if thumbnail:
            # Check file size (max 2MB)
            if thumbnail.size > 2 * 1024 * 1024:
                raise forms.ValidationError("Thumbnail must be less than 2MB")
            # Check file extension
            if not thumbnail.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                raise forms.ValidationError("Thumbnail must be JPG, PNG, or GIF format")
        return thumbnail

class CommentForm(forms.ModelForm):
    class Meta:
        model = PostComment
        fields = ['text']
        widgets = {
            'text': forms.TextInput(attrs={'class': 'w-full p-3 border rounded-lg', 'placeholder': 'Write a comment...'}),
        }