import re
from datetime import datetime, date
from typing import Optional, Union

def validate_phone_number(phone: str) -> bool:
    """
    Validate phone number format
    Accepts formats like: +254712345678, 0712345678, 712345678
    """
    if not phone:
        return False
    
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Kenyan phone number patterns
    patterns = [
        r'^\+254[17]\d{8}$',  # +254712345678
        r'^0[17]\d{8}$',      # 0712345678
        r'^[17]\d{8}$',       # 712345678
    ]
    
    for pattern in patterns:
        if re.match(pattern, cleaned):
            return True
    
    return False

def format_phone_number(phone: str) -> str:
    """
    Format phone number to standard Kenyan format
    """
    if not phone:
        return ""
    
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Convert to +254 format
    if cleaned.startswith('+254'):
        return cleaned
    elif cleaned.startswith('0'):
        return f"+254{cleaned[1:]}"
    elif len(cleaned) == 9 and cleaned[0] in '17':
        return f"+254{cleaned}"
    
    return phone  # Return original if can't format

def calculate_age(birth_date: Union[date, datetime]) -> int:
    """
    Calculate age from birth date
    """
    if isinstance(birth_date, datetime):
        birth_date = birth_date.date()
    
    today = date.today()
    age = today.year - birth_date.year
    
    # Adjust if birthday hasn't occurred this year
    if today.month < birth_date.month or \
       (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    
    return age

def format_date(date_obj: Optional[Union[date, datetime]], format_str: str = "%Y-%m-%d") -> str:
    """
    Format date object to string
    """
    if not date_obj:
        return "Not set"
    
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.fromisoformat(date_obj)
        except ValueError:
            return date_obj
    
    if isinstance(date_obj, datetime):
        return date_obj.strftime(format_str)
    elif isinstance(date_obj, date):
        return date_obj.strftime(format_str)
    
    return str(date_obj)

def format_datetime(datetime_obj: Optional[datetime], format_str: str = "%Y-%m-%d %H:%M") -> str:
    """
    Format datetime object to string with time
    """
    return format_date(datetime_obj, format_str)

def validate_email(email: str) -> bool:
    """
    Validate email format
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters
    """
    # Remove invalid characters for filenames
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Remove leading/trailing underscores and dots
    sanitized = sanitized.strip('_.')
    
    return sanitized

def generate_client_number(prefix: str = "VRC") -> str:
    """
    Generate a unique client number
    """
    import uuid
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"

def parse_duration_string(duration_str: str) -> int:
    """
    Parse duration string to minutes
    Examples: "1 hour", "30 minutes", "1.5 hours"
    """
    if not duration_str:
        return 0
    
    duration_str = duration_str.lower().strip()
    
    # Extract numbers
    numbers = re.findall(r'\d+(?:\.\d+)?', duration_str)
    if not numbers:
        return 0
    
    value = float(numbers[0])
    
    if 'hour' in duration_str:
        return int(value * 60)
    elif 'minute' in duration_str:
        return int(value)
    else:
        # Assume minutes if no unit specified
        return int(value)

def format_duration(minutes: int) -> str:
    """
    Format minutes to human-readable duration
    """
    if minutes == 0:
        return "0 minutes"
    
    hours = minutes // 60
    remaining_minutes = minutes % 60
    
    if hours == 0:
        return f"{remaining_minutes} minute{'s' if remaining_minutes != 1 else ''}"
    elif remaining_minutes == 0:
        return f"{hours} hour{'s' if hours != 1 else ''}"
    else:
        return f"{hours} hour{'s' if hours != 1 else ''} {remaining_minutes} minute{'s' if remaining_minutes != 1 else ''}"

def validate_kenyan_id(id_number: str) -> bool:
    """
    Validate Kenyan ID number format
    """
    if not id_number:
        return False
    
    # Remove any non-digit characters
    cleaned = re.sub(r'\D', '', id_number)
    
    # Kenyan ID should be 8 digits
    if len(cleaned) != 8:
        return False
    
    # Should not start with 0
    if cleaned.startswith('0'):
        return False
    
    return True

def initialize_directories():
    """
    Initialize required directories for the application
    """
    import os
    
    directories = [
        'data',
        'backups',
        'exports',
        'temp'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def get_file_size(filepath: str) -> str:
    """
    Get human-readable file size
    """
    import os
    
    if not os.path.exists(filepath):
        return "File not found"
    
    size = os.path.getsize(filepath)
    
    # Convert to human readable format
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    
    return f"{size:.1f} TB"

def create_backup_filename(base_name: str, extension: str = 'json') -> str:
    """
    Create a backup filename with timestamp
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sanitized_base = sanitize_filename(base_name)
    return f"{sanitized_base}_backup_{timestamp}.{extension}"

def validate_date_range(start_date: date, end_date: date) -> bool:
    """
    Validate that end date is after start date
    """
    return end_date >= start_date

def get_age_group(age: int) -> str:
    """
    Categorize age into groups
    """
    if age < 18:
        return "Under 18"
    elif age < 25:
        return "18-24"
    elif age < 35:
        return "25-34"
    elif age < 45:
        return "35-44"
    elif age < 55:
        return "45-54"
    elif age < 65:
        return "55-64"
    else:
        return "65+"

def truncate_text(text: str, max_length: int = 50) -> str:
    """
    Truncate text to specified length with ellipsis
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def clean_text_input(text: str) -> str:
    """
    Clean and normalize text input
    """
    if not text:
        return ""
    
    # Strip whitespace
    cleaned = text.strip()
    
    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    return cleaned

def format_currency(amount: float, currency: str = "KES") -> str:
    """
    Format amount as currency
    """
    return f"{currency} {amount:,.2f}"

def parse_currency(currency_str: str) -> float:
    """
    Parse currency string to float
    """
    if not currency_str:
        return 0.0
    
    # Remove currency symbols and commas
    cleaned = re.sub(r'[^\d.-]', '', currency_str)
    
    try:
        return float(cleaned)
    except ValueError:
        return 0.0

def generate_session_id() -> str:
    """
    Generate a unique session ID
    """
    import uuid
    return f"SES-{uuid.uuid4().hex[:8].upper()}"

def generate_assessment_id() -> str:
    """
    Generate a unique assessment ID
    """
    import uuid
    return f"ASI-{uuid.uuid4().hex[:8].upper()}"

def get_current_timestamp() -> str:
    """
    Get current timestamp as ISO string
    """
    return datetime.now().isoformat()

def is_valid_date_string(date_string: str) -> bool:
    """
    Check if string is a valid ISO date
    """
    try:
        datetime.fromisoformat(date_string)
        return True
    except (ValueError, TypeError):
        return False
