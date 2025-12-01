import os
import sys
import subprocess
import json
import time

# --- PHẦN 1: TỰ ĐỘNG SỬA LỖI THƯ VIỆN (SELF-HEALING) ---
def fix_dependencies():
    """
    Hàm này tự động kiểm tra và sửa lỗi 'module attr has no attribute s'
    và cài đặt các thư viện cần thiết.
    """
    try:
        import attr
        # Kiểm tra xem có phải gói attr "dỏm" không
        if not hasattr(attr, 's'):
            print("⚠️ Phát hiện lỗi thư viện 'attr'. Đang tự động sửa...")
            subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "attr", "-y"])
            subprocess.check_call([sys.executable, "-m", "pip", "install", "attrs", "--upgrade"])
            print("✅ Đã sửa xong thư viện. Đang khởi động lại tool...")
    except ImportError:
        pass
    
    # Kiểm tra requests
    try:
        import requests
    except ImportError:
        print("⚠️ Chưa cài requests. Đang cài đặt...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])

# Chạy hàm sửa lỗi ngay khi file được nạp
fix_dependencies()

# --- PHẦN 2: IMPORT CÁC THƯ VIỆN CHÍNH ---
import requests
from zlapi.models import Message

# --- THÔNG TIN PLUGIN ---
des = {
    'version': "1.2.0",
    'credits': "Phạm Gia Long (Fix & Upgrade)",
    'description': "Xem thông tin Free Fire chuẩn xác - Tự động sửa lỗi",
    'power': "Thành Viên"
}

# --- CẤU HÌNH API ---
API_INFO = "https://huutri.id.vn/api/freefire/info?uid={}"
# Headers giả lập trình duyệt thật để không bị API chặn
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
    'Accept': 'application/json',
    'Connection': 'keep-alive'
}

def format_number(num):
    """Định dạng số (VD: 10000 -> 10.000)"""
    try:
        if num is None: return "0"
        return "{:,}".format(int(num)).replace(",", ".")
    except:
        return str(num)

def lay_thong_tin(uid):
    # 1. Validate UID (Chỉ chấp nhận số)
    if not str(uid).isdigit():
        return "❌ Lỗi: UID phải là dãy số. Ví dụ: 12345678"

    try:
        url = API_INFO.format(uid)
        
        # 2. Gọi API với Timeout (tránh treo tool)
        response = requests.get(url, headers=HEADERS, timeout=20)
        
        if response.status_code != 200:
            return f"❌ Lỗi kết nối API (Code: {response.status_code}). Vui lòng thử lại sau."

        try:
            data = response.json()
        except json.JSONDecodeError:
            return "❌ API đang bảo trì hoặc trả về dữ liệu lỗi."

        # 3. Kiểm tra dữ liệu rỗng
        if not data:
            return f"❌ Không tìm thấy thông tin cho UID: {uid}"

        basic = data.get("basicInfo")
        if not basic:
            return f"❌ UID {uid} không tồn tại hoặc chưa tạo nhân vật."

        # Lấy thông tin phụ (dùng .get để tránh lỗi nếu không có)
        credit = data.get("creditScoreInfo", {})
        pet = data.get("petInfo", {})
        social = data.get("socialInfo", {})
        clan = data.get("clanBasicInfo", {})

        # 4. Trình bày tin nhắn (Layout đẹp)
        msg = []
        msg.append("╭───────────────╮")
        msg.append("│ 🎮 INFO FREE FIRE │")
        msg.append("╰───────────────╯")
        
        # Thông tin cơ bản
        msg.append(f"👤 Tên: {basic.get('nickname', 'Trống')}")
        msg.append(f"🆔 UID: {data.get('uid', uid)}")
        msg.append(f"🆙 Level: {basic.get('level', 0)}")
        msg.append(f"🔥 EXP: {format_number(basic.get('exp'))}")
        msg.append(f"❤ Like: {format_number(basic.get('liked'))}")
        msg.append(f"🌍 Vùng: {basic.get('region', 'VN')}")
        
        # Rank
        msg.append("━━━━━━━━━━━━━━━━━")
        msg.append(f"🏆 Rank BR: {basic.get('rank', 'Chưa đá')} ({format_number(basic.get('rankingPoints'))} đ)")
        msg.append(f"🔫 Rank CS: {basic.get('csRank', 'Chưa đá')} ({format_number(basic.get('csRankingPoints'))} đ)")
        msg.append(f"🏅 Huy hiệu: {basic.get('badgeCnt', 0)}")

        # Quân đoàn
        if clan and clan.get('name'):
            msg.append("━━━━━━━━━━━━━━━━━")
            msg.append(f"🛡️ Clan: {clan.get('name')}")
            msg.append(f"⚜️ ID Clan: {clan.get('id')}")
            msg.append(f"👑 Chủ Clan: {clan.get('captainName')}")

        # Uy tín & Pet
        msg.append("━━━━━━━━━━━━━━━━━")
        if credit:
            msg.append(f"⚖️ Uy tín: {credit.get('creditScore', 'N/A')}")
        
        if pet and pet.get('name'):
            msg.append(f"🐾 Pet: {pet.get('name')} (Lv.{pet.get('level')})")

        # Tiểu sử
        if social:
            signature = social.get('signature', '')
            if signature and signature != "null":
                msg.append("━━━━━━━━━━━━━━━━━")
                msg.append(f"📝 Bio: {signature}")

        msg.append("━━━━━━━━━━━━━━━━━")
        msg.append(f"⏰ {time.strftime('%H:%M %d/%m/%Y')}")
        
        return "\n".join(msg)

    except requests.exceptions.Timeout:
        return "❌ Mạng lag: Kết nối đến API quá lâu."
    except requests.exceptions.RequestException:
        return "❌ Lỗi mạng: Không thể kết nối internet."
    except Exception as e:
        return f"❌ Lỗi không xác định: {str(e)}"

def handle_ffinfo_command(message, message_object, thread_id, thread_type, author_id, client):
    # Lấy nội dung tin nhắn an toàn
    content = message.text.strip()
    parts = content.split()

    # Kiểm tra cú pháp
    if len(parts) < 2:
        error_msg = (
            "⚠️ **Thiếu UID!**\n"
            "Cách dùng: `ffinfo <UID>`\n"
            "Ví dụ: `ffinfo 12345678`"
        )
        client.replyMessage(Message(text=error_msg), message_object, thread_id, thread_type)
        return

    uid = parts[1].strip()

    # Gửi tin nhắn "Đang lấy..." để user biết bot đang chạy
    # client.replyMessage(Message(text=f"🔄 Đang check UID: {uid}..."), message_object, thread_id, thread_type) 
    # (Bỏ comment dòng trên nếu muốn bot báo đang xử lý)

    # Lấy thông tin
    result_text = lay_thong_tin(uid)
    
    # Phản hồi
    client.replyMessage(Message(text=result_text), message_object, thread_id, thread_type)

def TQuan():
    return {
        'ffinfo': handle_ffinfo_command
    }
