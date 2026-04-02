import sys
import time
from types import ModuleType

# Fix lỗi hệ thống Python 3.13 trên Termux
mock_cgi = ModuleType("cgi")
mock_cgi.parse_header = lambda line: (line, {})
sys.modules["cgi"] = mock_cgi

import discord
import requests
import re

# ================= CONFIG =================
TOKEN = "NzU1MDgxODY5NDE4Mjk5Mzky.GQVcly.B38XpqfzARAZ04aaG8bLrCwGazqhArVCB3yjrM"
WEBHOOK = "https://discord.com/api/webhooks/1487354680685101116/XVTr3IGYjoVwsfefzB_sWb2z31ZukI8M9-19hr3cSHKZgv09csrnELsT_yddwDiurx1u"
ID_KENH = 1411414144598409317 
GIA_HAN_OFF = 600  # 10 phút không có tin nhắn mới = OFF
# ==========================================

# Lưu trữ thông tin: { "tên_acc": thời_gian_tin_nhắn_cuối_cùng }
user_tracker = {}

client = discord.Client()

@client.event
async def on_ready():
    print("================================")
    print(f"✅ HỆ THỐNG GIÁM SÁT ON/OFF")
    print(f"📡 Đang theo dõi tài khoản...")
    print("================================")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.channel.id == ID_KENH:
        # 1. Quét nội dung tin nhắn và Embed để tìm User
        content = message.content or ""
        if message.embeds:
            for eb in message.embeds:
                content += f" {eb.title or ''} {eb.description or ''}"
                for f in eb.fields:
                    content += f" {f.name or ''} {f.value or ''}"
        
        content_clean = " ".join(content.split()).lower()

        # 2. Tìm tên tài khoản (VD: User: aotrvlzz2)
        user_m = re.search(r'(?:user|acc|tên)[:\s]*([^\s|`*]+)', content_clean)
        
        if user_m:
            name = user_m.group(1)
            now = time.time()

            # Kiểm tra xem User này đã từng xuất hiện chưa
            if name not in user_tracker:
                # TRƯỜNG HỢP: LẦN ĐẦU XUẤT HIỆN (BẮT ĐẦU ON)
                print(f"🚀 [NEW] {name} vừa bắt đầu ON")
                requests.post(WEBHOOK, json={
                    "content": f"🟢 **Tài khoản mới bắt đầu ON:** `{name}`"
                })
            else:
                # TRƯỜNG HỢP: ĐANG DUY TRÌ ON
                last_seen = user_tracker[name]
                diff = now - last_seen
                
                # In ra màn hình Termux để theo dõi thời gian giãn cách
                print(f"🔹 [KEEP ALIVE] {name} - Cách tin nhắn trước: {int(diff)}s")

            # Cập nhật thời gian mới nhất cho User này
            user_tracker[name] = now

# --- PHẦN THEO DÕI OFF (CHẠY NGẦM) ---
# Hàm này sẽ kiểm tra xem có acc nào quá 10 phút chưa gửi tin nhắn không
async def check_off_status():
    while not client.is_closed():
        now = time.time()
        # Tạo danh sách các acc đã quá hạn 10 phút
        for name, last_seen in list(user_tracker.items()):
            diff = now - last_seen
            if diff >= GIA_HAN_OFF:
                # Gửi thông báo OFF về Webhook
                mins_off = int(diff // 60)
                print(f"🔴 [OFF] {name} đã không nhắn gì trong {mins_off} phút.")
                
                requests.post(WEBHOOK, json={
                    "content": f"🔴 **Tài khoản đã OFF:** `{name}`\n⏱ *Vắng bóng trong: {mins_off} phút*"
                })
                
                # Xóa khỏi danh sách theo dõi để không gửi trùng lặp
                del user_tracker[name]
        
        # Cứ 1 phút kiểm tra danh sách 1 lần
        import asyncio
        await asyncio.sleep(60)

@client.event
async def on_connect():
    client.loop.create_task(check_off_status())

# Chạy script
try:
    client.run(TOKEN, bot=False)
except:
    client.run(TOKEN)