#!/usr/bin/env python
"""
Test script to verify video upload and media configuration
"""
import os
import sys
from pathlib import Path

# Add the project to path
sys.path.insert(0, str(Path(__file__).parent))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DBT_Mitra.settings')

import django
django.setup()

from django.conf import settings

print("=" * 60)
print("MEDIA CONFIGURATION TEST")
print("=" * 60)

print(f"\n1. BASE_DIR: {settings.BASE_DIR}")
print(f"2. MEDIA_URL: {settings.MEDIA_URL}")
print(f"3. MEDIA_ROOT: {settings.MEDIA_ROOT}")
print(f"4. DEBUG: {settings.DEBUG}")

print("\n" + "=" * 60)
print("DIRECTORY STRUCTURE CHECK")
print("=" * 60)

media_root = Path(settings.MEDIA_ROOT)
print(f"\nMedia Root Path: {media_root}")
print(f"Media Root Exists: {media_root.exists()}")

if media_root.exists():
    print(f"Media Root is Directory: {media_root.is_dir()}")
    print(f"Media Root Writable: {os.access(media_root, os.W_OK)}")
    
    # Check subdirectories
    print("\nSubdirectories:")
    for item in media_root.rglob('*'):
        if item.is_dir():
            rel_path = item.relative_to(media_root)
            print(f"  - {rel_path}")

print("\n" + "=" * 60)
print("MODEL CHECK")
print("=" * 60)

from posts.models import KnowledgePost

# Check upload_to paths
print("\nKnowledgePost upload_to paths:")
print(f"  - video_file: {KnowledgePost._meta.get_field('video_file').upload_to}")
print(f"  - image_file: {KnowledgePost._meta.get_field('image_file').upload_to}")
print(f"  - thumbnail: {KnowledgePost._meta.get_field('thumbnail').upload_to}")

print("\n" + "=" * 60)
print("FORM CHECK")
print("=" * 60)

from posts.forms import KnowledgePostForm

form = KnowledgePostForm()
print("\nForm fields with file inputs:")
for field_name, field in form.fields.items():
    if hasattr(field.widget, 'input_type') and field.widget.input_type == 'file':
        print(f"  - {field_name}: {field}")

print("\n" + "=" * 60)
print("URL PATTERNS CHECK")
print("=" * 60)

from django.urls import get_resolver
resolver = get_resolver()

print("\nMedia URL patterns:")
for pattern in resolver.url_patterns:
    if 'media' in str(pattern):
        print(f"  - {pattern}")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED")
print("=" * 60)
