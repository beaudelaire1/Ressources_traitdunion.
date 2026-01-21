"""File handling helper functions.

This module provides utilities for file upload handling, validation,
image optimization, and file manipulation.

Example:
    >>> from utils.helpers import handle_file_upload, optimize_image
    >>> 
    >>> # Handle file upload with validation
    >>> result = handle_file_upload(
    ...     uploaded_file,
    ...     allowed_extensions=['jpg', 'png'],
    ...     max_size_mb=5
    ... )
"""

import hashlib
import os
import uuid
from pathlib import Path
from typing import Any

from django.core.files.uploadedfile import UploadedFile
from django.core.files.storage import default_storage
from django.utils.text import get_valid_filename
from PIL import Image

from utils.exceptions import FileProcessingException
from utils.validators import validate_file_extension, validate_file_size


def generate_unique_filename(
    original_filename: str,
    prefix: str = '',
    suffix: str = '',
    use_uuid: bool = True,
) -> str:
    """Generate a unique filename.
    
    Args:
        original_filename: Original file name.
        prefix: Prefix to add (default: '').
        suffix: Suffix to add before extension (default: '').
        use_uuid: Whether to include UUID (default: True).
        
    Returns:
        Unique filename.
        
    Example:
        >>> generate_unique_filename('photo.jpg', prefix='user_')
        'user_a1b2c3d4-e5f6-7890-abcd-ef1234567890_photo.jpg'
    """
    # Get file extension
    file_path = Path(original_filename)
    name = file_path.stem
    ext = file_path.suffix
    
    # Build new filename
    parts = []
    
    if prefix:
        parts.append(prefix)
    
    if use_uuid:
        parts.append(str(uuid.uuid4()))
    
    parts.append(name)
    
    if suffix:
        parts.append(suffix)
    
    new_name = '_'.join(parts) + ext
    
    return get_valid_filename(new_name)


def get_file_extension(filename: str) -> str:
    """Get file extension without dot.
    
    Args:
        filename: File name.
        
    Returns:
        File extension in lowercase.
        
    Example:
        >>> get_file_extension('document.PDF')
        'pdf'
        >>> get_file_extension('archive.tar.gz')
        'gz'
    """
    return Path(filename).suffix.lower().lstrip('.')


def get_file_size_display(size_bytes: int) -> str:
    """Convert file size in bytes to human-readable format.
    
    Args:
        size_bytes: File size in bytes.
        
    Returns:
        Human-readable file size.
        
    Example:
        >>> get_file_size_display(1024)
        '1.0 KB'
        >>> get_file_size_display(1048576)
        '1.0 MB'
        >>> get_file_size_display(1073741824)
        '1.0 GB'
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def calculate_file_hash(
    file: UploadedFile,
    algorithm: str = 'sha256',
) -> str:
    """Calculate hash of file contents.
    
    Args:
        file: Uploaded file.
        algorithm: Hash algorithm ('md5', 'sha1', 'sha256', etc.).
        
    Returns:
        Hexadecimal hash string.
        
    Example:
        >>> hash_value = calculate_file_hash(uploaded_file)
        >>> len(hash_value)  # SHA256 produces 64-character hex string
        64
    """
    hash_obj = hashlib.new(algorithm)
    
    # Read file in chunks to handle large files
    file.seek(0)
    for chunk in file.chunks():
        hash_obj.update(chunk)
    
    # Reset file pointer
    file.seek(0)
    
    return hash_obj.hexdigest()


def validate_uploaded_file(
    file: UploadedFile,
    allowed_extensions: list[str] | None = None,
    max_size_mb: float = 5.0,
    min_size_bytes: int = 0,
) -> dict[str, Any]:
    """Validate uploaded file.
    
    Args:
        file: Uploaded file.
        allowed_extensions: List of allowed extensions.
        max_size_mb: Maximum file size in MB.
        min_size_bytes: Minimum file size in bytes.
        
    Returns:
        Dictionary with validation results and file info.
        
    Raises:
        FileProcessingException: If validation fails.
        
    Example:
        >>> result = validate_uploaded_file(
        ...     file,
        ...     allowed_extensions=['pdf', 'docx'],
        ...     max_size_mb=10
        ... )
        >>> result['valid']
        True
    """
    try:
        # Check file size
        if file.size < min_size_bytes:
            raise FileProcessingException(
                f"File size is too small. Minimum: {min_size_bytes} bytes."
            )
        
        validate_file_size(file, max_size_mb)
        
        # Check file extension
        if allowed_extensions:
            validate_file_extension(file, allowed_extensions)
        
        return {
            'valid': True,
            'filename': file.name,
            'size': file.size,
            'size_display': get_file_size_display(file.size),
            'extension': get_file_extension(file.name),
            'content_type': file.content_type,
        }
        
    except Exception as e:
        raise FileProcessingException(
            f"File validation failed: {str(e)}",
            details={'filename': file.name}
        ) from e


def handle_file_upload(
    file: UploadedFile,
    upload_path: str = 'uploads/',
    allowed_extensions: list[str] | None = None,
    max_size_mb: float = 5.0,
    generate_unique_name: bool = True,
    optimize_images: bool = True,
) -> dict[str, Any]:
    """Handle file upload with validation and storage.
    
    Args:
        file: Uploaded file.
        upload_path: Path to store file (relative to MEDIA_ROOT).
        allowed_extensions: List of allowed extensions.
        max_size_mb: Maximum file size in MB.
        generate_unique_name: Whether to generate unique filename.
        optimize_images: Whether to optimize image files.
        
    Returns:
        Dictionary with upload results.
        
    Raises:
        FileProcessingException: If upload fails.
        
    Example:
        >>> result = handle_file_upload(
        ...     uploaded_file,
        ...     upload_path='documents/',
        ...     allowed_extensions=['pdf', 'docx'],
        ...     max_size_mb=10
        ... )
        >>> result['path']
        'documents/unique_name_document.pdf'
    """
    try:
        # Validate file
        validation_result = validate_uploaded_file(
            file,
            allowed_extensions,
            max_size_mb
        )
        
        # Generate filename
        if generate_unique_name:
            filename = generate_unique_filename(file.name)
        else:
            filename = get_valid_filename(file.name)
        
        # Full path for storage
        file_path = os.path.join(upload_path, filename)
        
        # Optimize image if applicable
        if optimize_images and get_file_extension(file.name) in ['jpg', 'jpeg', 'png', 'webp']:
            try:
                file = optimize_image(file, max_width=2000, max_height=2000)
            except Exception as e:
                # If optimization fails, continue with original file
                pass
        
        # Save file
        saved_path = default_storage.save(file_path, file)
        
        # Get file URL
        file_url = default_storage.url(saved_path)
        
        return {
            'success': True,
            'path': saved_path,
            'url': file_url,
            'filename': filename,
            'original_filename': file.name,
            'size': file.size,
            'size_display': get_file_size_display(file.size),
            'extension': get_file_extension(file.name),
            'content_type': file.content_type,
        }
        
    except FileProcessingException:
        raise
    except Exception as e:
        raise FileProcessingException(
            f"File upload failed: {str(e)}",
            details={'filename': file.name}
        ) from e


def optimize_image(
    file: UploadedFile,
    max_width: int = 1920,
    max_height: int = 1080,
    quality: int = 85,
    format: str | None = None,
) -> UploadedFile:
    """Optimize image file by resizing and compressing.
    
    Args:
        file: Uploaded image file.
        max_width: Maximum width in pixels.
        max_height: Maximum height in pixels.
        quality: JPEG quality (1-100).
        format: Output format (None to keep original).
        
    Returns:
        Optimized image file.
        
    Raises:
        FileProcessingException: If optimization fails.
        
    Example:
        >>> optimized = optimize_image(
        ...     image_file,
        ...     max_width=1200,
        ...     max_height=800,
        ...     quality=90
        ... )
    """
    try:
        from io import BytesIO
        from django.core.files.uploadedfile import InMemoryUploadedFile
        
        # Open image
        image = Image.open(file)
        
        # Convert RGBA to RGB if necessary
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
            image = background
        
        # Calculate new dimensions while maintaining aspect ratio
        width, height = image.size
        
        if width > max_width or height > max_height:
            # Calculate scaling factor
            scale = min(max_width / width, max_height / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            # Resize image
            image = image.resize((new_width, new_height), Image.LANCZOS)
        
        # Determine output format
        output_format = format or image.format or 'JPEG'
        if output_format.upper() == 'JPG':
            output_format = 'JPEG'
        
        # Save optimized image to BytesIO
        output = BytesIO()
        
        save_kwargs = {'format': output_format}
        if output_format.upper() in ['JPEG', 'JPG']:
            save_kwargs['quality'] = quality
            save_kwargs['optimize'] = True
        elif output_format.upper() == 'PNG':
            save_kwargs['optimize'] = True
        
        image.save(output, **save_kwargs)
        output.seek(0)
        
        # Create new UploadedFile
        optimized_file = InMemoryUploadedFile(
            output,
            'ImageField',
            file.name,
            f'image/{output_format.lower()}',
            output.getbuffer().nbytes,
            None
        )
        
        return optimized_file
        
    except Exception as e:
        raise FileProcessingException(
            f"Image optimization failed: {str(e)}",
            details={'filename': file.name}
        ) from e


class FileUploadHandler:
    """File upload handler class with configuration.
    
    Provides a convenient way to handle file uploads with consistent settings.
    
    Example:
        >>> handler = FileUploadHandler(
        ...     upload_path='documents/',
        ...     allowed_extensions=['pdf', 'docx'],
        ...     max_size_mb=10
        ... )
        >>> result = handler.handle(uploaded_file)
        >>> result['success']
        True
    """
    
    def __init__(
        self,
        upload_path: str = 'uploads/',
        allowed_extensions: list[str] | None = None,
        max_size_mb: float = 5.0,
        generate_unique_name: bool = True,
        optimize_images: bool = True,
        image_max_width: int = 2000,
        image_max_height: int = 2000,
        image_quality: int = 85,
    ) -> None:
        """Initialize the file upload handler.
        
        Args:
            upload_path: Path to store files.
            allowed_extensions: List of allowed extensions.
            max_size_mb: Maximum file size in MB.
            generate_unique_name: Whether to generate unique filenames.
            optimize_images: Whether to optimize image files.
            image_max_width: Maximum width for optimized images.
            image_max_height: Maximum height for optimized images.
            image_quality: JPEG quality for optimized images.
        """
        self.upload_path = upload_path
        self.allowed_extensions = allowed_extensions
        self.max_size_mb = max_size_mb
        self.generate_unique_name = generate_unique_name
        self.optimize_images = optimize_images
        self.image_max_width = image_max_width
        self.image_max_height = image_max_height
        self.image_quality = image_quality
    
    def validate(self, file: UploadedFile) -> dict[str, Any]:
        """Validate uploaded file using configured settings.
        
        Args:
            file: Uploaded file.
            
        Returns:
            Validation results.
        """
        return validate_uploaded_file(
            file,
            self.allowed_extensions,
            self.max_size_mb
        )
    
    def handle(self, file: UploadedFile) -> dict[str, Any]:
        """Handle file upload using configured settings.
        
        Args:
            file: Uploaded file.
            
        Returns:
            Upload results.
        """
        return handle_file_upload(
            file,
            self.upload_path,
            self.allowed_extensions,
            self.max_size_mb,
            self.generate_unique_name,
            self.optimize_images,
        )
    
    def optimize(self, file: UploadedFile) -> UploadedFile:
        """Optimize image using configured settings.
        
        Args:
            file: Uploaded image file.
            
        Returns:
            Optimized image file.
        """
        return optimize_image(
            file,
            self.image_max_width,
            self.image_max_height,
            self.image_quality,
        )
