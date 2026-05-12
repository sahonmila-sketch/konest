import qrcode
import io
import os
from PIL import Image, ImageDraw, ImageFont
from core.config import settings

def generate_qr(data: str) -> io.BytesIO:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=1,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#1A1A1A", back_color="white")
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    return buf

def create_ticket_image(user_name: str, concert_name: str, row: int, seat: int, date: str, token: str):
    # Dimensions for a premium ticket
    width, height = 1000, 450
    
    # Premium Colors: Deep Dark Navy & Gold
    bg_color = (20, 24, 33)      # Rich dark background
    accent_color = (212, 175, 55) # Gold
    text_color = (255, 255, 255) # White
    
    # Create background
    ticket = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(ticket)
    
    # Stylish gold line on the left side
    draw.rectangle([0, 0, 15, height], fill=accent_color)
    
    # Fonts
    try:
        # Looking for standard fonts on Windows
        header_font = ImageFont.truetype("arialbd.ttf", 60)
        label_font = ImageFont.truetype("arial.ttf", 24)
        value_font = ImageFont.truetype("arialbd.ttf", 34)
        info_font = ImageFont.truetype("arial.ttf", 22)
    except:
        header_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        value_font = ImageFont.load_default()
        info_font = ImageFont.load_default()

    # Header
    draw.text((60, 40), concert_name.upper(), fill=accent_color, font=header_font)
    
    # Separator Line
    draw.line([60, 110, 650, 110], fill=(100, 100, 100), width=1)
    
    # Ticket Info Section
    margin_left = 60
    
    # Column 1
    draw.text((margin_left, 150), "ATTENDEE", fill=(150, 150, 150), font=label_font)
    draw.text((margin_left, 185), user_name, fill=text_color, font=value_font)
    
    draw.text((margin_left, 260), "DATE & TIME", fill=(150, 150, 150), font=label_font)
    draw.text((margin_left, 295), date, fill=text_color, font=value_font)

    # Column 2
    draw.text((380, 150), "ROW", fill=(150, 150, 150), font=label_font)
    draw.text((380, 185), str(row), fill=accent_color, font=value_font)
    
    draw.text((500, 150), "SEAT", fill=(150, 150, 150), font=label_font)
    draw.text((500, 185), str(seat), fill=accent_color, font=value_font)
    
    # Security/System Label
    draw.text((60, 380), "OFFICIAL CONCERT TICKET • SYSTEM SECURED", fill=(70, 75, 85), font=info_font)
    
    # QR Code Placeholder (White border around QR)
    qr_bg_size = 280
    qr_x = 680
    qr_y = (height - qr_bg_size) // 2
    draw.rectangle([qr_x, qr_y, qr_x + qr_bg_size, qr_y + qr_bg_size], fill=(255, 255, 255))
    
    # Past QR
    qr_buf = generate_qr(token)
    qr_img = Image.open(qr_buf).resize((260, 260))
    ticket.paste(qr_img, (qr_x + 10, qr_y + 10))
    
    # Final cleanup & save
    buf = io.BytesIO()
    ticket.save(buf, format="PNG")
    buf.seek(0)
    return buf
