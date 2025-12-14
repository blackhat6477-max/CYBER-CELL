# ᴛᴇᴀᴍ࿐SAITAN OSINT BOT FREE SRC ANY PROBLEM CONTACT
# Must See Readme.txt File In Zip For Complete Bot Instructions 
# Requirements:
# pip install python-telegram-bot==20.7 requests
# Replace BOT_TOKEN with your bot token, then run: python bot.py

import os
import json
import time
import random
import string
import logging
import requests
import re
from typing import Union, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot, Message
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, CallbackContext

# ---------------- CONFIG ----------------
BOT_TOKEN = "8585544152:AAF_nzx7HygqTgDu1RcPu2C1z956HoXmcfw"
BOT_USERNAME = "cyber_police98_bot"        # provided by you (no @)
BUY_CREDITS_USERNAME = "BLACKHAT99_BOT" # contact username (no @)
ADMIN_IDS = [8449475923]               # admin numeric IDs

# core settings
REFERRAL_BONUS = 1
INITIAL_CREDITS = 1
SEARCH_COST = 1
BACKUP_COOLDOWN = 300
DAILY_BONUS_AMOUNT = 0
DAILY_SECONDS = 86400
GENERATED_CODE_LENGTH = 8

# data files
USERS_FILE = "users.json"
CODES_FILE = "redeem_codes.json"
BACKUP_META = "backup_meta.json"

# API endpoints (as provided - UPDATED)
PHONE_IN_API = "https://numapi.anshapi.workers.dev/?num={num}"  # Updated API
PHONE_PK_API = "https://ahmadmodstools.online/apis/db.php?num={num}"
# UPDATED AADHAAR API
AADHAAR_API = "https://onlymynk-api-qq6u.vercel.app/api?key=mynkmynk&type=id_number&term={aadhaar}"
FAMILY_AADHAAR_API = "https://adhartofamily.vercel.app/fetch?key=kalyug_here&aadhaar={aadhaar}"
CNIC_API = "https://yourapi.com/cnic?id={cnic}"
RC_API = "https://ishanxstudio.space/rc?query={rc}"
VEHICLE_API = "https://meowmeow.rf.gd/gand/vimg.php?vehicle={rc}"
IFSC_API = "https://ifsc.razorpay.com/{ifsc}"
UPI_API = "https://yourapi.com/upi?id={upi}"

MAINTENANCE_TEXT = "⚙️ This feature is under maintenance. Credits not deducted."

# ---------------- logging ----------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("saitan-osint-bot")

# ---------------- helpers for JSON files ----------------
def read_json(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.warning(f"read_json error {path}: {e}")
        return {}

def write_json(path: str, data) -> None:
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"write_json error {path}: {e}")

def ensure_files_exist():
    for fn in [USERS_FILE, CODES_FILE, BACKUP_META]:
        if not os.path.exists(fn):
            write_json(fn, {})

# ---------------- misc helpers ----------------
def gen_code(length: int = GENERATED_CODE_LENGTH) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))

def http_get(url: str, timeout: int = 12) -> Optional[requests.Response]:
    headers = {"User-Agent": "SAITAN-OSINT-BOT/8.8.3"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r
    except Exception as e:
        logger.debug(f"http_get error for {url}: {e}")
        return None

# ---------------- Response Formatters ----------------
def clean_text(text):
    """Clean and format text by removing unwanted characters"""
    if not text:
        return "Not Available"
    
    # Remove multiple special characters, brackets and clean the text
    cleaned = re.sub(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>/?]+', ' ', str(text))
    cleaned = re.sub(r'\s+', ' ', cleaned)
    cleaned = cleaned.strip()
    
    # Capitalize first letter of each word
    cleaned = ' '.join(word.capitalize() for word in cleaned.split())
    
    return cleaned

def format_new_phone_in_response(data):
    """Format new India phone lookup response attractively"""
    if not data or data.get("status") != "success" or not data.get("data"):
        return "❌ No data found for this phone number."
    
    result_lines = []
    result_lines.append("📱 *PHONE LOOKUP RESULTS - INDIA* 📱")
    result_lines.append("")
    result_lines.append(f"✨ *API Status:* {data.get('status', 'N/A').title()}")
    result_lines.append(f"💳 *Credits Left:* {data.get('credit_left', 'N/A')}")
    result_lines.append("─" * 35)
    
    for i, record in enumerate(data["data"][:4], 1):  # Show only first 4 records
        result_lines.append(f"👤 *Record #{i}*")
        result_lines.append(f"📞 *Mobile:* `{record.get('mobile', 'N/A')}`")
        result_lines.append(f"👨‍💼 *Name:* {clean_text(record.get('name', 'N/A'))}")
        result_lines.append(f"👨‍👦 *Father Name:* {clean_text(record.get('father_name', 'N/A'))}")
        
        # Clean and format address (replace ! with , and clean)
        address_raw = record.get('address', '')
        if address_raw:
            # Replace ! with , and clean up
            address_parts = [part.strip() for part in address_raw.split('!') if part.strip()]
            address = ', '.join(address_parts)
            address = clean_text(address)
            # Remove any trailing commas and extra spaces
            address = re.sub(r',\s*,', ',', address)
            address = re.sub(r'\s{2,}', ' ', address)
        else:
            address = "Not Available"
        
        result_lines.append(f"🏠 *Address:* {address}")
        
        alt_mobile = record.get('alt_mobile', '')
        if alt_mobile:
            result_lines.append(f"📱 *Alt Mobile:* `{alt_mobile}`")
        
        circle = record.get('circle', '')
        if circle:
            result_lines.append(f"📍 *Circle:* {circle}")
        
        aadhaar = record.get('aadhaar_number', '')
        if aadhaar:
            result_lines.append(f"🆔 *Aadhaar:* `{aadhaar}`")
        
        email = record.get('email', '')
        if email:
            result_lines.append(f"📧 *Email:* {email}")
        
        result_lines.append("─" * 35)
    
    return "\n".join(result_lines)

def format_phone_pk_response(data):
    """Format Pakistan phone lookup response attractively"""
    if not data or "data" not in data or not data["data"]:
        return "❌ No data found for this phone number."
    
    result_lines = []
    result_lines.append("📱 *PHONE LOOKUP RESULTS - PAKISTAN* 📱")
    result_lines.append("")
    
    for i, record in enumerate(data["data"][:3], 1):
        result_lines.append(f"👤 *Record #{i}*")
        result_lines.append(f"📞 *Number:* `{record.get('number', 'N/A')}`")
        
        name = clean_text(record.get('name', ''))
        if name:
            result_lines.append(f"👨‍💼 *Name:* {name}")
        else:
            result_lines.append(f"👨‍💼 *Name:* Not Available")
        
        cnic = record.get('cnic', '')
        if cnic:
            result_lines.append(f"🆔 *CNIC:* `{cnic}`")
        
        address = clean_text(record.get('address', ''))
        if address:
            result_lines.append(f"🏠 *Address:* {address}")
        else:
            result_lines.append(f"🏠 *Address:* Not Available")
        
        result_lines.append("─" * 30)
    
    return "\n".join(result_lines)

def format_aadhaar_response(data):
    """Format Aadhaar lookup response attractively"""
    if not data or not data.get("memberDetailsList"):
        return "❌ No data found for this Aadhaar number."
    
    result_lines = []
    result_lines.append("🆔 *AADHAAR LOOKUP RESULTS* 🆔")
    result_lines.append("")
    
    # Display the main RC ID at the top
    rc_id = data.get("rcId", "")
    if rc_id:
        result_lines.append(f"📋 *RC ID:* `{rc_id}`")
    
    # Location information
    result_lines.append("")
    result_lines.append("📍 *LOCATION INFORMATION*")
    result_lines.append("")
    
    district = data.get("homeDistName", "")
    if district:
        result_lines.append(f"🏛️ *District:* {clean_text(district)}")
    
    state = data.get("homeStateName", "")
    if state:
        result_lines.append(f"🗺️ *State:* {clean_text(state)}")
    
    # State and District codes
    state_code = data.get("homeStateCode", "")
    district_code = data.get("districtCode", "")
    if state_code and district_code:
        result_lines.append(f"🔢 *Codes:* State: `{state_code}`, District: `{district_code}`")
    
    # Scheme information
    scheme = data.get("schemeName", "")
    scheme_id = data.get("schemeId", "")
    if scheme:
        result_lines.append(f"📋 *Scheme:* {clean_text(scheme)}")
    if scheme_id:
        result_lines.append(f"🆔 *Scheme ID:* `{scheme_id}`")
    
    # FPS ID
    fps_id = data.get("fpsId", "")
    if fps_id and fps_id.strip():
        result_lines.append(f"🏪 *FPS ID:* `{fps_id.strip()}`")
    
    # Additional status information
    result_lines.append("")
    result_lines.append("📊 *STATUS INFORMATION*")
    result_lines.append("")
    
    dup_status = data.get("dup_uid_status", "")
    if dup_status:
        status_emoji = "✅" if dup_status.lower() == "no" else "⚠️"
        result_lines.append(f"{status_emoji} *Duplicate UID Status:* {dup_status}")
    
    allowed = data.get("allowed_onorc", "")
    if allowed:
        allowed_emoji = "✅" if allowed.lower() == "yes" else "❌"
        result_lines.append(f"{allowed_emoji} *Allowed ONORC:* {allowed}")
    
    # Family details
    result_lines.append("")
    result_lines.append("👨‍👩‍👧‍👦 *FAMILY MEMBERS*")
    result_lines.append("")
    
    for i, member in enumerate(data["memberDetailsList"][:10], 1):  # Limit to 10 members
        result_lines.append(f"👤 *Member #{i}*")
        
        # Get member name
        member_name = clean_text(member.get('memberName', 'N/A'))
        result_lines.append(f"📛 *Name:* {member_name}")
        
        # Get relationship
        relationship = clean_text(member.get('releationship_name', 'N/A'))
        result_lines.append(f"🔗 *Relationship:* {relationship}")
        
        # UID status with emoji
        uid_status = member.get('uid', 'N/A')
        status_emoji = "✅" if uid_status.lower() == "yes" else "❌"
        result_lines.append(f"{status_emoji} *UID Status:* {uid_status}")
        
        # Member ID if available
        member_id = member.get('memberId', '')
        if member_id:
            result_lines.append(f"🆔 *Member ID:* `{member_id}`")
        
        # Relationship code if available
        rel_code = member.get('relationship_code', '')
        if rel_code:
            result_lines.append(f"#️⃣ *Relationship Code:* `{rel_code}`")
        
        result_lines.append("─" * 30)
    
    return "\n".join(result_lines)

# NEW AADHAAR API FORMATTER
def format_new_aadhaar_response(data):
    """Format new Aadhaar API response attractively"""
    if not data or not data.get("success") or not data.get("result"):
        return "❌ No data found for this Aadhaar number."
    
    result = data["result"]
    result_lines = []
    result_lines.append("🆔 *AADHAAR LOOKUP RESULTS* 🆔")
    result_lines.append("")
    
    # Get the first record's Aadhaar number to display at top
    aadhaar_number = result[0].get("id_number", "N/A")
    result_lines.append(f"🔢 *Aadhaar Number:* `{aadhaar_number}`")
    result_lines.append("─" * 40)
    
    for i, record in enumerate(result[:5], 1):  # Show only first 5 records
        result_lines.append(f"📄 *Record #{i}*")
        result_lines.append(f"🆔 *Record ID:* `{record.get('id', 'N/A')}`")
        
        # Name information
        result_lines.append(f"👤 *Name:* {clean_text(record.get('name', 'N/A'))}")
        result_lines.append(f"👨‍👦 *Father's Name:* {clean_text(record.get('father_name', 'N/A'))}")
        
        # Contact information
        mobile = record.get("mobile", "")
        if mobile:
            result_lines.append(f"📱 *Mobile:* `{mobile}`")
        
        alt_mobile = record.get("alt_mobile", "")
        if alt_mobile:
            result_lines.append(f"📱 *Alt Mobile:* `{alt_mobile}`")
        
        # Clean and format address
        address_raw = record.get('address', '')
        if address_raw:
            # Replace !! and ! with proper formatting
            if '!!' in address_raw:
                parts = address_raw.split('!!')
                formatted_parts = []
                for part in parts:
                    if part and part != 'NA':
                        subparts = [p for p in part.split('!') if p and p != 'NA']
                        if subparts:
                            formatted_parts.append(', '.join(subparts))
                
                if formatted_parts:
                    address = '\n'.join(f"📍 {part}" for part in formatted_parts)
                    result_lines.append(f"🏠 *Address:*\n{address}")
                else:
                    result_lines.append(f"🏠 *Address:* Not Available")
            else:
                # Handle single-line addresses
                parts = [p.strip() for p in address_raw.split('!') if p.strip() and p != 'NA']
                if parts:
                    address = ', '.join(parts)
                    result_lines.append(f"🏠 *Address:* {clean_text(address)}")
                else:
                    result_lines.append(f"🏠 *Address:* Not Available")
        else:
            result_lines.append(f"🏠 *Address:* Not Available")
        
        # Additional information
        circle = record.get('circle', '')
        if circle:
            result_lines.append(f"📍 *Circle/Region:* {clean_text(circle)}")
        
        email = record.get('email', '')
        if email:
            result_lines.append(f"📧 *Email:* {email}")
        
        result_lines.append("─" * 40)
    
    # Show API success status
    result_lines.append("")
    result_lines.append(f"✅ *API Status:* Success")
    result_lines.append(f"📊 *Records Found:* {len(result)}")
    
    return "\n".join(result_lines)

def format_vehicle_rc_response(data):
    """Format Vehicle RC lookup response attractively"""
    if not data or "rc_chudai" not in data or not data["rc_chudai"].get("status"):
        return "❌ No data found for this RC number."
    
    rc_data = data["rc_chudai"]
    if not rc_data.get("data") or not isinstance(rc_data["data"], list) or len(rc_data["data"]) == 0:
        return "❌ No vehicle data found."
    
    record = rc_data["data"][0]
    
    # Clean owner name by removing unwanted characters and brackets
    owner_name = clean_text(record.get('owner_name', ''))
    # Remove special characters and clean the name
    owner_name = re.sub(r'[\[\]*]', '', owner_name)
    owner_name = ' '.join(word.capitalize() for word in owner_name.split())
    
    result_lines = []
    result_lines.append("🚗 *VEHICLE RC LOOKUP RESULTS* 🚗")
    result_lines.append("")
    
    # Vehicle Basic Information
    result_lines.append("📋 *BASIC INFORMATION*")
    result_lines.append(f"🔢 *Registration No:* `{record.get('reg_no', 'N/A')}`")
    result_lines.append(f"👤 *Owner Name:* {owner_name}")
    result_lines.append(f"🏭 *Maker:* {clean_text(record.get('maker', 'N/A'))}")
    result_lines.append(f"🎨 *Color:* {clean_text(record.get('vehicle_color', 'N/A'))}")
    result_lines.append(f"⛽ *Fuel Type:* {clean_text(record.get('fuel_type', 'N/A'))}")
    result_lines.append(f"📅 *Registration Date:* {clean_text(record.get('regn_dt', 'N/A'))}")
    result_lines.append("")
    
    # Technical Details
    result_lines.append("⚙️ *TECHNICAL DETAILS*")
    result_lines.append(f"🔧 *Chassis No:* `{record.get('chasi_no', 'N/A')}`")
    result_lines.append(f"⚙️ *Engine No:* `{record.get('engine_no', 'N/A')}`")
    result_lines.append(f"🚙 *Vehicle Model:* {clean_text(record.get('vehicle_model', 'N/A'))}")
    result_lines.append(f"🔧 *Variant:* {clean_text(record.get('vehicle_variant', 'N/A'))}")
    result_lines.append(f"📊 *Cubic Capacity:* {record.get('cubic_cap', 'N/A')} cc")
    result_lines.append(f"⚖️ *Vehicle Weight:* {record.get('vehicle_weight', 'N/A')} kg")
    result_lines.append("")
    
    # Registration & Compliance
    result_lines.append("📄 *REGISTRATION & COMPLIANCE*")
    result_lines.append(f"🏢 *RTO:* {clean_text(record.get('rto', 'N/A'))}")
    result_lines.append(f"📮 *Vehicle Category:* {clean_text(record.get('vehicle_category', 'N/A'))}")
    result_lines.append(f"🛡️ *Insurance Company:* {clean_text(record.get('insurance_comp', 'N/A'))}")
    result_lines.append(f"📅 *Insurance Upto:* {clean_text(record.get('insUpto', 'N/A'))}")
    result_lines.append(f"📋 *PUC Upto:* {clean_text(record.get('puc_upto', 'N/A'))}")
    result_lines.append(f"🛠️ *Fitness Upto:* {clean_text(record.get('fitness_upto', 'N/A'))}")
    result_lines.append(f"💸 *Tax Upto:* {clean_text(record.get('tax_upto', 'N/A'))}")
    result_lines.append("")
    
    # Additional Information
    result_lines.append("📱 *ADDITIONAL INFORMATION*")
    result_lines.append(f"💳 *Financer:* {clean_text(record.get('financer_details', 'N/A'))}")
    result_lines.append(f"📞 *Mobile No:* `{record.get('mobile_no', 'N/A')}`")
    result_lines.append(f"🌱 *Fuel Norms:* {clean_text(record.get('fuel_norms', 'N/A'))}")
    result_lines.append(f"🚪 *Body Type:* {clean_text(record.get('body_type_desc', 'N/A'))}")
    
    # Challan Information if available
    if data.get("challan_info") and data["challan_info"].get("status"):
        challan_data = data["challan_info"].get("data", [])
        if challan_data:
            result_lines.append("")
            result_lines.append("🚨 *CHALLAN INFORMATION*")
            for i, challan in enumerate(challan_data[:3], 1):
                result_lines.append(f"📝 *Challan #{i}:* {clean_text(challan.get('violation', 'N/A'))}")
    
    return "\n".join(result_lines)

def format_ifsc_response(data):
    """Format IFSC lookup response attractively"""
    if not data or "BRANCH" not in data:
        return "❌ No data found for this IFSC code."
    
    result_lines = []
    result_lines.append("🏦 *IFSC LOOKUP RESULTS* 🏦")
    result_lines.append("")
    
    result_lines.append(f"🏛️ *Bank:* {clean_text(data.get('BANK', 'N/A'))}")
    result_lines.append(f"🏢 *Branch:* {clean_text(data.get('BRANCH', 'N/A'))}")
    result_lines.append(f"🔢 *IFSC:* `{data.get('IFSC', 'N/A')}`")
    
    if data.get("MICR"):
        result_lines.append(f"🔣 *MICR:* {data.get('MICR', 'N/A')}")
    
    result_lines.append("")
    result_lines.append("📍 *ADDRESS*")
    result_lines.append("")
    
    address = clean_text(data.get('ADDRESS', ''))
    result_lines.append(f"🏠 {address}")
    
    if data.get("CITY"):
        result_lines.append(f"🏙️ *City:* {clean_text(data.get('CITY', 'N/A'))}")
    if data.get("DISTRICT"):
        result_lines.append(f"🗺️ *District:* {clean_text(data.get('DISTRICT', 'N/A'))}")
    if data.get("STATE"):
        result_lines.append(f"🌍 *State:* {clean_text(data.get('STATE', 'N/A'))}")
    
    result_lines.append("")
    result_lines.append("💳 *SERVICES AVAILABLE*")
    result_lines.append("")
    
    services = []
    if data.get("NEFT"): services.append("NEFT")
    if data.get("RTGS"): services.append("RTGS")
    if data.get("IMPS"): services.append("IMPS")
    if data.get("UPI"): services.append("UPI")
    
    if services:
        result_lines.append("✅ " + ", ".join(services))
    else:
        result_lines.append("❌ No electronic services available")
    
    return "\n".join(result_lines)

def format_generic_response(data, search_type):
    """Format generic API responses attractively"""
    if not data:
        return "❌ *No data found or API error.*"
    
    # Use specific formatters for known types
    if search_type == "phone_in":
        # Try to detect if it's the new API format
        if data.get("status") == "success" and "data" in data:
            return format_new_phone_in_response(data)
    elif search_type == "phone_pk" and "data" in data:
        return format_phone_pk_response(data)
    elif search_type == "aadhaar":
        # Try new API format first
        if data.get("success") and "result" in data:
            return format_new_aadhaar_response(data)
        # Fallback to old API format
        elif "memberDetailsList" in data:
            return format_aadhaar_response(data)
    elif search_type == "ifsc" and "BRANCH" in data:
        return format_ifsc_response(data)
    elif search_type == "vehicle_rc" and "rc_chudai" in data:
        return format_vehicle_rc_response(data)
    
    # Generic formatter for other types
    result_lines = []
    result_lines.append(f"🔍 *{search_type.upper()} SEARCH RESULTS* 🔍")
    result_lines.append("")
    
    def format_dict(obj, indent=0):
        lines = []
        prefix = "  " * indent
        
        if isinstance(obj, dict):
            for key, value in obj.items():
                # Skip technical fields
                if key.lower() in ["status", "credit_left", "id", "developer", "api_by", "owner", "source", "author", "dev", "creator", "footer", "tag", "credit_by", "powered_by"]:
                    continue
                
                # Format key nicely
                formatted_key = key.replace('_', ' ').title()
                emoji = "📌"
                
                # Add emojis based on field type
                if any(word in key.lower() for word in ['name', 'nama']):
                    emoji = "👤"
                elif any(word in key.lower() for word in ['phone', 'mobile', 'number']):
                    emoji = "📞"
                elif any(word in key.lower() for word in ['address', 'location', 'city']):
                    emoji = "🏠"
                elif any(word in key.lower() for word in ['email', 'mail']):
                    emoji = "📧"
                elif any(word in key.lower() for word in ['aadhaar', 'id', 'cnic']):
                    emoji = "🆔"
                elif any(word in key.lower() for word in ['father', 'parent', 'fname']):
                    emoji = "👨‍👦"
                elif any(word in key.lower() for word in ['vehicle', 'car']):
                    emoji = "🚗"
                elif any(word in key.lower() for word in ['bank', 'ifsc']):
                    emoji = "🏦"
                elif any(word in key.lower() for word in ['relationship', 'relation']):
                    emoji = "🔗"
                elif any(word in key.lower() for word in ['state', 'district']):
                    emoji = "📍"
                elif key.lower() == 'alt':
                    emoji = "📱"
                    formatted_key = "Alt Mobile"
                elif key.lower() == 'circle':
                    emoji = "📍"
                    formatted_key = "Circle"
                
                if isinstance(value, (dict, list)):
                    lines.append(f"{prefix}{emoji} *{formatted_key}:*")
                    lines.append(format_dict(value, indent + 1))
                else:
                    if value and str(value).strip():
                        # Clean all text fields
                        value = clean_text(str(value))
                        lines.append(f"{prefix}{emoji} *{formatted_key}:* {value}")
        elif isinstance(obj, list):
            for i, item in enumerate(obj[:5], 1):  # Limit to first 5 items
                lines.append(f"{prefix}📄 *Item {i}:*")
                lines.append(format_dict(item, indent + 1))
        else:
            if obj and str(obj).strip():
                lines.append(f"{prefix}📌 {clean_text(str(obj))}")
        
        return "\n".join(lines)
    
    formatted = format_dict(data)
    if formatted.strip():
        result_lines.append(formatted)
    else:
        result_lines.append("📭 *No meaningful data found in response.*")
    
    return "\n".join(result_lines)

# ---------------- user data helpers ----------------
def ensure_user(uid: str) -> dict:
    users = read_json(USERS_FILE)
    if uid not in users:
        users[uid] = {
            "credits": INITIAL_CREDITS,
            "referrals": 0,
            "banned": False,
            "referred_by": None,
            "last_daily": 0
        }
        write_json(USERS_FILE, users)
    # make sure keys exist
    changed = False
    if "referred_by" not in users[uid]:
        users[uid]["referred_by"] = None; changed = True
    if "last_daily" not in users[uid]:
        users[uid]["last_daily"] = 0; changed = True
    if changed:
        write_json(USERS_FILE, users)
    return users

def is_banned(uid: str) -> bool:
    users = read_json(USERS_FILE)
    return users.get(uid, {}).get("banned", False)

# ---------------- admin check (robust) ----------------
def is_admin_user(tuser) -> bool:
    if tuser is None:
        return False
    try:
        if int(tuser.id) in [int(x) for x in ADMIN_IDS]:
            return True
    except Exception:
        pass
    try:
        if tuser.username and tuser.username.lower() == str(BUY_CREDITS_USERNAME).lower():
            return True
    except Exception:
        pass
    return False

# ---------------- scrub copyright/owner fields ----------------
def scrub_response(obj):
    """Recursively remove developer/copyright/owner fields and values."""
    block_keys = [
        "developer", "developer_message", "developer_tag",
        "api_by", "api_owner", "owner", "source", "author", "dev", "creator", "footer", "tag",
        "credit_by", "powered_by"  # Added new fields to block
    ]

    if isinstance(obj, dict):
        clean = {}
        for k, v in obj.items():
            kl = k.lower().strip()
            # skip keys that contain block words
            if any(b in kl for b in block_keys):
                continue
            # skip short string values that look like developer credits
            if isinstance(v, str):
                lowv = v.lower()
                if any(b in lowv for b in block_keys):
                    continue
            clean[k] = scrub_response(v)
        return clean

    elif isinstance(obj, list):
        return [scrub_response(x) for x in obj]

    else:
        return obj

# ---------------- backup ----------------
def send_backup_to_admins() -> bool:
    meta = read_json(BACKUP_META)
    now = int(time.time())
    if now - meta.get("last", 0) < BACKUP_COOLDOWN:
        logger.info("backup cooldown active")
        return False
    try:
        bot = Bot(token=BOT_TOKEN)
        if os.path.exists(USERS_FILE):
            for admin_id in ADMIN_IDS:
                try:
                    with open(USERS_FILE, "rb") as f:
                        bot.send_document(chat_id=int(admin_id), document=f, filename="users.json", caption="📦 ᴛᴇᴀᴍ࿐SAITAN OSINT - users backup")
                except Exception as e:
                    logger.warning(f"send_backup to {admin_id} failed: {e}")
        meta["last"] = now
        write_json(BACKUP_META, meta)
        return True
    except Exception as e:
        logger.warning(f"backup failed: {e}")
        return False

# ---------------- Styled UI text ----------------
WELCOME_TEXT = """👋 Hi {name} - Welcome to TEAM SAITAN OSINT BOT ⚡

💡 Educational & lawful OSINT use only.
📚 Use findings responsibly.

🔐 Credits: Each search costs 1 credit.
🎁 Daily Bonus: Claim once per 24 hours.
🎯 Referral: Earn credits when friends join.

Need help? Contact @{owner}"""

HELP_TEXT = """📘 TEAM SAITAN OSINT Assistant - Help Center

🔍 Available Searches:
• Phone (India / Pakistan)
• Aadhaar (family details)
• CNIC
• IFSC
• Vehicle / RC
• UPI Info

💳 Credits: Each search costs 1 credit.
🎁 Daily Bonus: Claim free credits every 24h.
🎯 Referral: Share your link to earn credits.

Contact @{owner} for support.""".format(owner=BUY_CREDITS_USERNAME)

CREDIT_DEDUCTED_MSG = """⚠️ Credits deducted by Admin

• Amount: -{amt}
• New Balance: {bal}

Contact @{owner} if this is an error."""

CREDIT_ADDED_MSG = """💰 Credits added by Admin

• Amount: +{amt}
• New Balance: {bal}

Enjoy your searches!"""

REFERRAL_EARNED_MSG = "🎉 New referral! You earned {amt} credits. Thank you!"

DAILY_CLAIMED_MSG = "🎁 Daily Bonus claimed! +{amt} credits."

ERROR_REFUND_MSG = "⚠️ Error fetching data. Credits refunded."

# ---------------- Beautiful Credit Exhaustion Messages ----------------
CREDIT_EXHAUSTED_MENU = """
💔 *Oops! Credits Exhausted*

📊 Your current balance: *0 credits*

🌟 *How to get more credits?*

🎁 *Free Methods:*
• Claim **Daily Bonus** every 24 hours
• Share your **Referral Link** with friends
• Use **Redeem Codes** if available

💳 *Quick Refill:*
• Contact @{owner} for instant credits
• Fast and reliable service

🚀 *Get back to searching in no time!*
""".format(owner=BUY_CREDITS_USERNAME)

CREDIT_EXHAUSTED_ALERT = """
🔴 *CREDITS EXHAUSTED*

You've run out of search credits! 
But don't worry, there are several ways to get more:

🆓 *FREE OPTIONS:*
• 🎁 **Daily Bonus** - Claim free credits every 24h
• 👥 **Refer Friends** - Earn {ref_bonus} credits per referral
• 🎫 **Redeem Codes** - Use promo codes if available

⚡ *QUICK REFILL:*
• 💬 **Contact:** @{owner}
• 🚀 **Fast activation**
• 💎 **Premium service**

Click the buttons below to explore free options or contact for instant credits!
""".format(ref_bonus=REFERRAL_BONUS, owner=BUY_CREDITS_USERNAME)

# ---------------- Keyboards ----------------
def get_main_menu_keyboard(user):
    """Get appropriate menu based on user type (admin or regular)"""
    buy_url = f"https://t.me/{BUY_CREDITS_USERNAME}"
    
    # Base keyboard for all users
    kb = [
        [InlineKeyboardButton("📱 Phone 🇮🇳", callback_data="phone_in"),
         InlineKeyboardButton("📱 Phone 🇵🇰", callback_data="phone_pk"),
         InlineKeyboardButton("🆔 Aadhaar", callback_data="aadhaar")],
        [InlineKeyboardButton("📄 CNIC 🇵🇰", callback_data="cnic"),
         InlineKeyboardButton("🏦 IFSC", callback_data="ifsc"),
         InlineKeyboardButton("🚗 Vehicle/RC", callback_data="vehicle_rc")],
        [InlineKeyboardButton("🔗 UPI Info", callback_data="upi"),
         InlineKeyboardButton("🎁 Redeem", callback_data="redeem"),
         InlineKeyboardButton("🎯 Referral", callback_data="referral")],
        [InlineKeyboardButton("💰 Credits", callback_data="credits"),
         InlineKeyboardButton("🎁 Daily Bonus", callback_data="daily_bonus"),
         InlineKeyboardButton("❓ Help", callback_data="help")],
    ]
    
    # Add admin button only for admins
    if is_admin_user(user):
        kb.append([InlineKeyboardButton("👑 Admin", callback_data="admin_panel")])
    
    # Add buy credits button for all users
    kb.append([InlineKeyboardButton("💳 Buy Credits", url=buy_url)])
    
    return InlineKeyboardMarkup(kb)

def credit_exhausted_keyboard():
    """Keyboard shown when user runs out of credits"""
    buy_url = f"https://t.me/{BUY_CREDITS_USERNAME}"
    kb = [
        [InlineKeyboardButton("🎁 Daily Bonus", callback_data="daily_bonus"),
         InlineKeyboardButton("🎯 Refer & Earn", callback_data="referral")],
        [InlineKeyboardButton("🎫 Redeem Code", callback_data="redeem"),
         InlineKeyboardButton("💰 Check Credits", callback_data="credits")],
        [InlineKeyboardButton("💳 Buy Credits", url=buy_url),
         InlineKeyboardButton("🏠 Main Menu", callback_data="to_menu")]
    ]
    return InlineKeyboardMarkup(kb)

def back_to_menu_kb(user):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Menu", callback_data="to_menu")]])

def admin_panel_kb():
    kb = [
        [InlineKeyboardButton("📊 User Stats", callback_data="admin_stats"),
         InlineKeyboardButton("🎁 Generate Codes", callback_data="admin_gen_codes")],
        [InlineKeyboardButton("🔎 User Info", callback_data="admin_user_info"),
         InlineKeyboardButton("📦 Force Backup", callback_data="admin_backup")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="admin_ban"),
         InlineKeyboardButton("✅ Unban User", callback_data="admin_unban")],
        [InlineKeyboardButton("➖ Deduct -1", callback_data="admin_deduct"),
         InlineKeyboardButton("➖ Custom Deduct", callback_data="admin_deduct_custom")],
        [InlineKeyboardButton("➕ Add Credits", callback_data="admin_add_credits"),
         InlineKeyboardButton("📣 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("🏠 Back to Main Menu", callback_data="to_menu")]
    ]
    return InlineKeyboardMarkup(kb)

def admin_action_back_buttons():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Back to Admin Menu", callback_data="admin_panel"),
         InlineKeyboardButton("🏠 Back to Main Menu", callback_data="to_menu")]
    ])

# ---------------- Commands ----------------
async def start_cmd(update: Update, context: CallbackContext):
    user = update.effective_user
    uid = str(user.id)
    args = context.args or []

    # check if user already existed before calling ensure_user
    users_before = read_json(USERS_FILE)
    user_existed_before = uid in users_before

    ensure_user(uid)
    if is_banned(uid):
        await update.message.reply_text("❌ You are banned from using this bot.")
        return

    # Referral: only credit referrer once AND only if the user is NEW (joined using the link)
    if args:
        ref = args[0]
        try:
            ref_id = str(int(ref))
        except:
            ref_id = None
        # only process referral if:
        # 1) ref_id is valid and not self
        # 2) this user did NOT exist before (i.e. truly a new join)
        # 3) referred_by is still None (safety)
        if ref_id and ref_id != uid and not user_existed_before:
            users = read_json(USERS_FILE)
            if users.get(uid, {}).get("referred_by") is None:
                users[uid]["referred_by"] = ref_id
                write_json(USERS_FILE, users)
                if ref_id in users:
                    users[ref_id]["credits"] = users[ref_id].get("credits", 0) + REFERRAL_BONUS
                    users[ref_id]["referrals"] = users[ref_id].get("referrals", 0) + 1
                    write_json(USERS_FILE, users)
                    try:
                        await context.bot.send_message(int(ref_id), REFERRAL_EARNED_MSG.format(amt=REFERRAL_BONUS))
                    except Exception:
                        logger.debug("could not DM referrer")

    # Welcome (styled) - NO MARKDOWN
    wtext = WELCOME_TEXT.format(name=user.first_name, owner=BUY_CREDITS_USERNAME)
    await update.message.reply_text(wtext)
    
    # Check and show credit status if low
    users = read_json(USERS_FILE)
    current_credits = users.get(uid, {}).get("credits", 0)
    
    # FIX: Always show main menu first, then show credit warning if needed
    await update.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(user))
    
    # Show credit exhaustion message separately if needed
    if current_credits == 0 and not is_admin_user(user):
        await update.message.reply_text(CREDIT_EXHAUSTED_MENU, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())

async def menu_cmd(update: Update, context: CallbackContext):
    user = update.effective_user
    uid = str(user.id)
    
    # FIX: Always show main menu first
    await update.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(user))
    
    # Then check and show credit status if needed
    users = read_json(USERS_FILE)
    current_credits = users.get(uid, {}).get("credits", 0)
    
    if current_credits == 0 and not is_admin_user(user):
        await update.message.reply_text(CREDIT_EXHAUSTED_MENU, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())

async def admin_cmd(update: Update, context: CallbackContext):
    user = update.effective_user
    if not is_admin_user(user):
        await update.message.reply_text("❌ You are not authorized to use admin commands.")
        return
    await update.message.reply_text("⚙️ Admin Panel", reply_markup=admin_panel_kb())

# ---------------- Callbacks ----------------
async def to_menu_callback(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    user = q.from_user
    uid = str(user.id)
    
    try:
        await q.message.delete()
    except:
        pass
    
    # FIX: Always show main menu first
    await q.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(user))
    
    # Then check and show credit status if needed
    users = read_json(USERS_FILE)
    current_credits = users.get(uid, {}).get("credits", 0)
    
    if current_credits == 0 and not is_admin_user(user):
        await q.message.reply_text(CREDIT_EXHAUSTED_MENU, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())

async def help_callback(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    await q.message.reply_text(HELP_TEXT, reply_markup=back_to_menu_kb(q.from_user))

async def referral_callback(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    uid = str(q.from_user.id)
    link = f"https://t.me/{BOT_USERNAME}?start={uid}"
    text = (f"🎯 Invite & Earn! \n\nShare this link:\n`{link}`\n\nWhen a new user joins with your link, you earn {REFERRAL_BONUS} credits.")
    await q.message.reply_text(text, reply_markup=back_to_menu_kb(q.from_user))

async def daily_bonus_callback(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    uid = str(q.from_user.id)
    users = read_json(USERS_FILE)
    now = int(time.time())
    
    if uid not in users:
        ensure_user(uid)
        users = read_json(USERS_FILE)
    
    if now - users[uid].get("last_daily", 0) >= DAILY_SECONDS:
        users[uid]["credits"] = users[uid].get("credits", 0) + DAILY_BONUS_AMOUNT
        users[uid]["last_daily"] = now
        write_json(USERS_FILE, users)
        await q.message.reply_text(DAILY_CLAIMED_MSG.format(amt=DAILY_BONUS_AMOUNT))
        
        # Show updated menu with credits
        await q.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(q.from_user))
    else:
        await q.message.reply_text("⏰ You already claimed your daily bonus today. Try again tomorrow.")
        await q.message.reply_text("🔙 Back to Menu", reply_markup=back_to_menu_kb(q.from_user))

# ---------------- Generic callback handler ----------------
async def generic_callback(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    data = q.data
    user = q.from_user
    uid = str(user.id)

    if data in ("phone_in", "phone_pk", "aadhaar", "cnic", "ifsc", "vehicle_rc", "upi"):
        # Check credits before allowing search mode
        users = read_json(USERS_FILE)
        current_credits = users.get(uid, {}).get("credits", 0)
        
        # Check credits for ALL users
        if current_credits < SEARCH_COST and not is_admin_user(user):
            # Show beautiful credit exhausted message
            await q.message.reply_text(CREDIT_EXHAUSTED_ALERT, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())
            return
            
        context.user_data["mode"] = data
        label = "RC/Vehicle" if data == "vehicle_rc" else data.upper()
        if data == "upi": label = "UPI ID (e.g. 9693331989@ybl)"
        if data == "phone_in": label = "Indian Phone Number (10 digits)"
        await q.message.reply_text(f"➡️ Send the {label} to search now.")
        return

    if data == "redeem":
        context.user_data["mode"] = "redeem_code"
        await q.message.reply_text("🎁 Send your redeem code now.")
        return

    if data == "credits":
        users = read_json(USERS_FILE)
        cr = users.get(uid, {}).get("credits", 0)
        
        if is_admin_user(user):
            await q.message.reply_text("💳 Credits: Unlimited (Admin)")
        else:
            credit_text = f"💳 *Your Credits: {cr}*"
            await q.message.reply_text(credit_text, parse_mode="Markdown", reply_markup=back_to_menu_kb(user))
        return

    if data == "referral":
        await referral_callback(update, context)
        return
        
    if data == "help":
        await help_callback(update, context)
        return
        
    if data == "daily_bonus":
        await daily_bonus_callback(update, context)
        return
        
    if data == "admin_panel":
        if not is_admin_user(user):
            await q.message.reply_text("❌ You are not authorized to use admin commands.")
            return
        await q.message.reply_text("⚙️ Admin Panel", reply_markup=admin_panel_kb())
        return

    await q.message.reply_text("⚠️ Unknown action.")

# ---------------- Message handler (search + admin states) ----------------
async def message_handler(update: Update, context: CallbackContext):
    user = update.effective_user
    uid = str(user.id)
    ensure_user(uid)
    
    # Check if user is banned FIRST
    if is_banned(uid):
        await update.message.reply_text("❌ You are banned from using this bot.")
        context.user_data.pop("mode", None)
        return

    # admin interactive state machine
    admin_state = context.user_data.get("admin_state")
    if admin_state:
        if not is_admin_user(user):
            await update.message.reply_text("❌ You are not authorized for admin actions.")
            context.user_data.pop("admin_state", None)
            return
        text = update.message.text.strip()

        # BAN
        if admin_state == "ban_waiting":
            try:
                target = str(int(text))
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    users[target]["banned"] = True
                    write_json(USERS_FILE, users)
                    await update.message.reply_text(f"🚫 User {target} has been BANNED.", reply_markup=admin_action_back_buttons())
                    try: 
                        await context.bot.send_message(int(target), "🚫 You have been banned by the admin.")
                    except: 
                        pass
            except:
                await update.message.reply_text("❌ Invalid user id.", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # UNBAN
        if admin_state == "unban_waiting":
            try:
                target = str(int(text))
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    users[target]["banned"] = False
                    write_json(USERS_FILE, users)
                    await update.message.reply_text(f"✅ User {target} has been UNBANNED.", reply_markup=admin_action_back_buttons())
                    try: 
                        await context.bot.send_message(int(target), "✅ You have been unbanned by the admin.")
                    except: 
                        pass
            except:
                await update.message.reply_text("❌ Invalid user id.", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # DEDUCT -1
        if admin_state == "deduct_waiting":
            try:
                target = str(int(text))
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    users[target]["credits"] = max(0, users[target].get("credits", 0) - 1)
                    write_json(USERS_FILE, users)
                    newbal = users[target]["credits"]
                    await update.message.reply_text(f"➖ Deducted 1 credit from {target}. New balance: {newbal}", reply_markup=admin_action_back_buttons())
                    try:
                        await context.bot.send_message(int(target), CREDIT_DEDUCTED_MSG.format(amt=1, bal=newbal, owner=BUY_CREDITS_USERNAME))
                    except: 
                        pass
            except:
                await update.message.reply_text("❌ Invalid user id.", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # CUSTOM DEDUCT
        if admin_state == "deduct_custom_waiting":
            try:
                parts = text.split()
                target = str(int(parts[0]))
                amt = int(parts[1])
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    users[target]["credits"] = max(0, users[target].get("credits", 0) - amt)
                    write_json(USERS_FILE, users)
                    newbal = users[target]["credits"]
                    await update.message.reply_text(f"➖ Deducted {amt} credits from {target}. New balance: {newbal}", reply_markup=admin_action_back_buttons())
                    try:
                        await context.bot.send_message(int(target), CREDIT_DEDUCTED_MSG.format(amt=amt, bal=newbal, owner=BUY_CREDITS_USERNAME))
                    except: 
                        pass
            except:
                await update.message.reply_text("❌ Invalid format. Use: <user_id> <amount>", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # USER INFO
        if admin_state == "user_info_waiting":
            try:
                target = str(int(text))
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    u = users[target]
                    info = (f"🔎 User {target}\n• Credits: {u.get('credits',0)}\n• Referrals: {u.get('referrals',0)}\n• Referred by: {u.get('referred_by')}")
                    await update.message.reply_text(info, reply_markup=admin_action_back_buttons())
            except:
                await update.message.reply_text("❌ Invalid user id.", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # GENERATE CODES
        if admin_state == "gen_codes_waiting":
            try:
                parts = text.split()
                credits = int(parts[0])
                count = int(parts[1])
                codes = read_json(CODES_FILE)
                new = []
                for _ in range(count):
                    c = gen_code()
                    codes[c] = {"credits": credits, "used": False}
                    new.append(c)
                write_json(CODES_FILE, codes)
                await update.message.reply_text("✅ Generated codes: \n" + "\n".join(new), reply_markup=admin_action_back_buttons())
            except:
                await update.message.reply_text("❌ Invalid format. Use: <credits> <count>", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # ADD CREDITS
        if admin_state == "add_credit_waiting":
            try:
                parts = text.split()
                target = str(int(parts[0]))
                amt = int(parts[1])
                users = read_json(USERS_FILE)
                if target not in users:
                    await update.message.reply_text("❌ User not found.", reply_markup=admin_action_back_buttons())
                else:
                    users[target]["credits"] = users[target].get("credits", 0) + amt
                    write_json(USERS_FILE, users)
                    newbal = users[target]["credits"]
                    await update.message.reply_text(f"💰 Added {amt} credits to {target}. New balance: {newbal}", reply_markup=admin_action_back_buttons())
                    try:
                        await context.bot.send_message(int(target), CREDIT_ADDED_MSG.format(amt=amt, bal=newbal, owner=BUY_CREDITS_USERNAME))
                    except: 
                        pass
            except:
                await update.message.reply_text("❌ Invalid format. Use: <user_id> <amount>", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

        # BROADCAST
        if admin_state == "broadcast_waiting":
            msg_text = text
            users = read_json(USERS_FILE)
            total = len(users)
            sent = 0
            failed = 0
            for user_id in list(users.keys()):
                try:
                    await context.bot.send_message(int(user_id), msg_text)
                    sent += 1
                except Exception:
                    failed += 1
            await update.message.reply_text(f"📣 Broadcast complete.\nTotal: {total}\nSent: {sent}\nFailed: {failed}", reply_markup=admin_action_back_buttons())
            context.user_data.pop("admin_state", None)
            return

    # normal search flows
    mode = context.user_data.get("mode")
    if not mode:
        return

    text = update.message.text.strip()
    
    # CREDIT CHECK - Check credits for ALL users
    users = read_json(USERS_FILE)
    current_credits = users.get(uid, {}).get("credits", 0)
    
    # Only check credits for search modes, not for redeem mode
    if mode not in ["redeem_code"]:
        if current_credits < SEARCH_COST and not is_admin_user(user):
            await update.message.reply_text(CREDIT_EXHAUSTED_ALERT, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())
            context.user_data.pop("mode", None)
            return

    # Redeem code (no credit check needed)
    if mode == "redeem_code":
        code = text.upper()
        codes = read_json(CODES_FILE)
        if code in codes and not codes[code].get("used", False):
            amt = codes[code]["credits"]
            users = read_json(USERS_FILE)
            users[uid]["credits"] = users[uid].get("credits",0) + amt
            codes[code]["used"] = True
            write_json(USERS_FILE, users)
            write_json(CODES_FILE, codes)
            success_msg = f"✅ Redeemed +{amt} credits. Balance: {users[uid]['credits']}"
            await update.message.reply_text(success_msg)
            
            # Show appropriate menu based on new credit balance
            await update.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(user))
        else:
            await update.message.reply_text("❌ Invalid or already used code.")
        context.user_data.pop("mode", None)
        return

    # ⚠️ FIX: Store current credits before API call to check if it was the last credit
    credits_before_search = current_credits

    # progress message
    try: 
        progress_msg = await update.message.reply_text("⏳ Fetching details...")
    except: 
        progress_msg = None

    try:
        r = None
        if mode == "phone_in":
            # Accept both 10-digit numbers and other formats
            text_clean = re.sub(r'\D', '', text)  # Remove non-digits
            if not (text_clean.isdigit() and len(text_clean) >= 10):
                await update.message.reply_text("❌ Please enter a valid phone number (minimum 10 digits)")
                context.user_data.pop("mode", None)
                return
            r = http_get(PHONE_IN_API.format(num=text_clean[:10]))
        elif mode == "phone_pk":
            r = http_get(PHONE_PK_API.format(num=text))
        elif mode == "aadhaar":
            if not text.isdigit(): 
                raise Exception("Invalid aadhaar format")
            r = http_get(AADHAAR_API.format(aadhaar=text))
            if not r: 
                r = http_get(FAMILY_AADHAAR_API.format(aadhaar=text))
        elif mode == "cnic":
            r = http_get(CNIC_API.format(cnic=text))
        elif mode == "ifsc":
            r = http_get(IFSC_API.format(ifsc=text.upper()))
        elif mode == "vehicle_rc":
            # NEW RC API
            r = http_get(RC_API.format(rc=text))
        elif mode == "upi":
            upi_input = text.strip()
            r = http_get(UPI_API.format(upi=upi_input))
        else:
            r = None

        if not r: 
            raise Exception("API returned no response")
            
        data = r.json()
        data = scrub_response(data)
        
        # Format the response attractively
        formatted_response = format_generic_response(data, mode)
        
        if progress_msg:
            try: 
                await progress_msg.delete()
            except: 
                pass
        await update.message.reply_text(formatted_response, parse_mode="Markdown")
        
        # Deduct credits only after successful API call
        if not is_admin_user(user):
            users = read_json(USERS_FILE)
            users[uid]["credits"] = users[uid].get("credits", 0) - SEARCH_COST
            write_json(USERS_FILE, users)
        
        # Check if this was the last credit
        users_after = read_json(USERS_FILE)
        remaining_credits = users_after.get(uid, {}).get("credits", 0)
        
        if credits_before_search == 1 and remaining_credits == 0 and not is_admin_user(user):
            # This was the last credit - show exhaustion message
            await update.message.reply_text(CREDIT_EXHAUSTED_ALERT, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())
        else:
            await update.message.reply_text(f"💳 Remaining credits: {remaining_credits}", reply_markup=get_main_menu_keyboard(user))
            
    except Exception as e:
        logger.warning(f"search error {mode}: {e}")
        if progress_msg:
            try: 
                await progress_msg.delete()
            except: 
                pass
        
        # ⚠️ FIX: Check if this was the last credit that failed
        users_after_error = read_json(USERS_FILE)
        remaining_after_error = users_after_error.get(uid, {}).get("credits", 0)
        
        if credits_before_search == 1 and remaining_after_error == 0 and not is_admin_user(user):
            # Last credit was used and API failed - show exhaustion message
            await update.message.reply_text(CREDIT_EXHAUSTED_ALERT, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())
        else:
            # Regular API error
            await update.message.reply_text("❌ Error fetching data. Please try again with valid input.", reply_markup=get_main_menu_keyboard(user))
    finally:
        context.user_data.pop("mode", None)

# ---------------- Admin panel callbacks ----------------
async def admin_buttons(update: Update, context: CallbackContext):
    q = update.callback_query
    await q.answer()
    user = q.from_user
    if not is_admin_user(user):
        await q.answer("❌ Not authorized", show_alert=True)
        return
    data = q.data

    if data == "admin_stats":
        users = read_json(USERS_FILE)
        total = len(users)
        total_credits = sum(u.get("credits",0) for u in users.values())
        await q.edit_message_text(f"👥 Total users: {total}\n💳 Total credits: {total_credits}", reply_markup=admin_panel_kb())
        return

    if data == "admin_gen_codes":
        context.user_data["admin_state"] = "gen_codes_waiting"
        await q.edit_message_text("🧾 Generate Codes\nSend: <credits> <count> (e.g. 5 10)")
        return

    if data == "admin_user_info":
        context.user_data["admin_state"] = "user_info_waiting"
        await q.edit_message_text("🔎 Send numeric user_id to view user's balance & referrals:")
        return

    if data == "admin_backup":
        ok = send_backup_to_admins()
        await q.edit_message_text("📦 Backup sent to admins." if ok else "⚠️ Backup failed or cooldown active.", reply_markup=admin_panel_kb())
        return

    if data == "admin_ban":
        context.user_data["admin_state"] = "ban_waiting"
        await q.edit_message_text("🚫 Send numeric user_id to BAN:", reply_markup=admin_action_back_buttons())
        return

    if data == "admin_unban":
        context.user_data["admin_state"] = "unban_waiting"
        await q.edit_message_text("✅ Send numeric user_id to UNBAN:", reply_markup=admin_action_back_buttons())
        return

    if data == "admin_deduct":
        context.user_data["admin_state"] = "deduct_waiting"
        await q.edit_message_text("➖ Send numeric user_id to deduct 1 credit:", reply_markup=admin_action_back_buttons())
        return

    if data == "admin_deduct_custom":
        context.user_data["admin_state"] = "deduct_custom_waiting"
        await q.edit_message_text("➖ Send: <user_id> <amount> (e.g. 7845479937 5)", reply_markup=admin_action_back_buttons())
        return

    if data == "admin_add_credits":
        context.user_data["admin_state"] = "add_credit_waiting"
        await q.edit_message_text("➕ Send: <user_id> <amount> (e.g. 7845479937 10)")
        return

    if data == "admin_broadcast":
        context.user_data["admin_state"] = "broadcast_waiting"
        await q.edit_message_text("📣 Send the broadcast message you want to send to all users:", reply_markup=admin_action_back_buttons())
        return

    if data == "to_menu":
        try: 
            await q.message.delete()
        except: 
            pass
        
        # FIX: Always show main menu first
        await q.message.reply_text("✅ Select an option below:", reply_markup=get_main_menu_keyboard(user))
        
        # Then check credit status if needed
        users = read_json(USERS_FILE)
        current_credits = users.get(str(user.id), {}).get("credits", 0)
        
        if current_credits == 0 and not is_admin_user(user):
            await q.message.reply_text(CREDIT_EXHAUSTED_MENU, parse_mode="Markdown", reply_markup=credit_exhausted_keyboard())
        return

    if data == "admin_panel":
        await q.edit_message_text("⚙️ Admin Panel", reply_markup=admin_panel_kb())
        return

    await q.message.reply_text("⚠️ Unknown admin action.", reply_markup=admin_panel_kb())

# ---------------- Setup & run ----------------
def main():
    ensure_files_exist()
    app = Application.builder().token(BOT_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))

    # Callbacks & Admin
    app.add_handler(CallbackQueryHandler(admin_buttons, pattern="^admin_.*$"))
    app.add_handler(CallbackQueryHandler(to_menu_callback, pattern="^to_menu$"))
    app.add_handler(CallbackQueryHandler(generic_callback))  # generic handler

    # Messages
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    logger.info("🚀 TEAM SAITAN OSINT BOT v8.8.3 - starting...")
    app.run_polling()

if __name__ == "__main__":
    main()