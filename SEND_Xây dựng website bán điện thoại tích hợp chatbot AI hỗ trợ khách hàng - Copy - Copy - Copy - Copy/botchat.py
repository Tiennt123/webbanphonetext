from flask import Flask, request, jsonify
import requests
from flask_cors import CORS
import json
import re
import os

app = Flask(__name__)
CORS(app)  # Cho phép mọi domain gọi API Flask

# ==== Cấu hình API ====
API_KEY = "AIzaSyApi6hcYMYkssSMEZ66-_U_H4K1STuwOyQ"

# ✅ Dùng model mới nhất (1 trong 2 model dưới đều OK)
# url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

headers = {"Content-Type": "application/json"}

# ==== Thông tin nền cho chatbot ====
abcstore_info = """
Tài liệu học cho Chatbot về ABCstore

1. Giới thiệu chung về ABCstore
ABCstore là một cửa hàng chuyên kinh doanh các dòng điện thoại di động của nhiều hãng khác nhau, mang đến sự lựa chọn phong phú và đa dạng cho khách hàng. Cửa hàng cung cấp các dịch vụ tận tâm, nhấn mạnh đến sự hài lòng và trải nghiệm mua sắm tuyệt vời.

2. Thông tin cửa hàng
• Tên cửa hàng: ABCstore
• Chủ sử hữu: Nguyễn Hồng Tiên 
• Địa chỉ: K91, Nguyễn Đình Tứ, Hòa An, Cẩm Lệ, Đà Nẵng
• Số điện thoại: 0397911600
• Facebook: Tien Nguyen

3. Dịch vụ chính
Cung cấp các sản phẩm điện thoại của các hãng nổi tiếng như: Apple (iPhone), Samsung, Xiaomi, Oppo, Vivo,... và các dịch vụ hậu mãi như bảo hành toàn quốc, tư vấn lựa chọn điện thoại phù hợp, thanh toán linh hoạt.

4. Quy trình mua hàng trên website
- Truy cập website chính thức của ABCstore.
- Đăng nhập/đăng ký tài khoản.
- Tìm kiếm sản phẩm, thêm vào giỏ hàng.
- Kiểm tra giỏ hàng và thanh toán.
- Xác nhận hoàn tất và nhận thông báo giao hàng.

5. Cam kết
- Sản phẩm chính hãng, chất lượng cao.
- Giao hàng nhanh chóng và an toàn.
- Bảo hành chính hãng, hỗ trợ sửa chữa nhanh.
- Đổi trả hàng trong vòng 7 ngày nếu có lỗi từ nhà sản xuất.

6. Thông tin liên hệ
- Fanpage: ABC Store
- Hotline: 0397911600
- Địa chỉ: K91, Nguyễn Đình Tứ, Hòa An, Cẩm Lệ, Đà Nẵng

7. Tuyển dụng nhân viên
- Mức lương từ 10 triệu đến 20 triệu đồng.
- Môi trường làm việc chuyên nghiệp.

8. Giá sản phẩm
   iPhone 16 Pro Max
   Giá: 35,990,000 VNĐ
   Màn hình: 6.9 inch OLED, ProMotion 120Hz
   Chip: Apple A18 Pro
   Camera: 48MP + 12MP + 12MP
   Pin: 4500mAh, sạc nhanh 30W
   Bảo hành: 12 tháng chính hãng

   iPhone 13 Pro
   Giá: 35,990,000 VNĐ
   Màn hình: 6.9 inch OLED, ProMotion 120Hz
   Chip: Apple A18 Pro
   Camera: 48MP + 12MP + 12MP
   Pin: 4500mAh, sạc nhanh 30W
   Bảo hành: 12 tháng chính hãng

   Samsung Galaxy S24 Ultra
   Giá: 31,990,000 VNĐ
   Màn hình: 6.8 inch Dynamic AMOLED 2X, 120Hz
   Chip: Snapdragon 8 Gen 3
   Camera: 200MP + 12MP + 10MP + 10MP
   Pin: 5000mAh, sạc nhanh 45W
   Bảo hành: 12 tháng chính hãng

   Xiaomi 14 Pro
   Giá: 19,990,000 VNĐ
   Màn hình: 6.73 inch AMOLED, 120Hz
   Chip: Snapdragon 8 Gen 3
   Camera: 50MP + 50MP + 50MP
   Pin: 5000mAh, sạc nhanh 120W
   Bảo hành: 12 tháng chính hãng

   Oppo Find X7 Ultra
   Giá: 23,490,000 VNĐ
   Màn hình: 6.8 inch AMOLED, 120Hz
   Chip: Snapdragon 8 Gen 3
   Camera: 50MP + 50MP + 64MP + 64MP
   Pin: 5000mAh, sạc nhanh 100W
   Bảo hành: 12 tháng chính hãng

   Vivo X100 Pro
   Giá: 22,490,000 VNĐ
   Màn hình: 6.78 inch AMOLED, 120Hz
   Chip: MediaTek Dimensity 9300
   Camera: 50MP + 50MP + 50MP
   Pin: 5400mAh, sạc nhanh 120W
   Bảo hành: 12 tháng chính hãng

   Samsung Galaxy S25 12GB 256GB
   Giá: 21.990.000 VNĐ
   Màn hình: 6.0 inch IPS LCD, HD+
   Chip: Snapdragon 8 Gen 4 (dự kiến)
   Camera: 13 MP
   Pin: 3300 mAh
   Bảo hành: 12 tháng chính hãng

   Xiaomi Redmi Note 14 6GB 128GB
   Giá: 4.490.000 VNĐ
   Màn hình: 6.26 inch IPS LCD, Full HD+
   Chip: MediaTek Dimensity 6100+
   Camera: 12 MP + 5 MP
   Pin: 3300 mAh
   Bảo hành: 12 tháng chính hãng

   OPPO A58 6GB 128GB
   Giá: 3.990.000 VNĐ
   Màn hình: 6.3 inch LTPS LCD, Full HD+
   Chip: MediaTek Helio G35
   Camera: 16 MP + 2 MP
   Pin: 4500 mAh
   Bảo hành: 12 tháng chính hãng

   Nokia HMD 105 4G
   Giá: 950.000 VNĐ
   Màn hình: 5.8 inch IPS LCD, HD+
   Chip: Qualcomm QM215
   Camera: 13 MP + 5 MP
   Pin: 3060 mAh
   Bảo hành: 12 tháng chính hãng

   Samsung Galaxy S25 Ultra 12GB 256GB
   Giá: 34.990.000 VNĐ
   Màn hình: 6.8 inch Super AMOLED, Full HD+
   Chip: Snapdragon 8 Gen 4 (dự kiến)
   Camera: 16 MP
   Pin: 3500 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 16 Pro Max 256GB
   Giá: 46.490.000 VNĐ
   Màn hình: 6.9 inch LTPO Super Retina XDR OLED, 120 Hz
   Chip: Apple A18 Pro (dự kiến)
   Camera: 48 MP + 12 MP + 12 MP
   Pin: ≈4685 mAh
   Bảo hành: 12 tháng chính hãng

   OPPO Reno12 F 5G 8GB 256GB
   Giá: 8.290.000 VNĐ
   Màn hình: 6.2 inch IPS LCD, HD+
   Chip: MediaTek Dimensity 7050
   Camera: 13 MP + 2 MP
   Pin: 4230 mAh
   Bảo hành: 12 tháng chính hãng

   Samsung Galaxy S25 Ultra 12GB 1TB
   Giá: 43.490.000 VNĐ
   Màn hình: 6.8 inch Super AMOLED, Full HD+
   Chip: Snapdragon 8 Gen 4 (dự kiến)
   Camera: 16 MP + 5 MP
   Pin: 3500 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 15 Pro 1TB
   Giá: 32.990.000 VNĐ
   Màn hình: 6.1 inch OLED Super Retina XDR, 60 Hz
   Chip: Apple A16 Bionic
   Camera: 48 MP + 12 MP + 12 MP
   Pin: ≈3279 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 16 Pro 128GB
   Giá: 30.490.000 VNĐ
   Màn hình: 6.1 inch LTPO OLED, 120 Hz
   Chip: Apple A18 (dự kiến)
   Camera: 12 MP + 12 MP
   Pin: 2900 mAh
   Bảo hành: 12 tháng chính hãng

   Xiaomi Redmi Note 13 6GB 128GB
   Giá: 3.890.000 VNĐ
   Màn hình: 6.26 inch IPS LCD, Full HD+
   Chip: MediaTek Helio G99
   Camera: 12 MP + 5 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   Xiaomi 14T Pro 5G 12GB 512GB
   Giá: 16.490.000 VNĐ
   Màn hình: 5.99 inch IPS LCD, Full HD+
   Chip: Snapdragon 8+ Gen 1
   Camera: 12 MP + 5 MP
   Pin: 4000 mAh
   Bảo hành: 12 tháng chính hãng

   Xiaomi Redmi 14C 4GB 128GB
   Giá: 2.790.000 VNĐ
   Màn hình: 5.99 inch IPS LCD, Full HD+
   Chip: MediaTek Helio G85
   Camera: 12 MP
   Pin: 4000 mAh
   Bảo hành: 12 tháng chính hãng

   Huawei Mate Xs 2
   Giá: 31.990.000 VNĐ
   Màn hình: 6.39 inch OLED, Quad HD+
   Chip: Snapdragon 888
   Camera: 40 MP + 20 MP + 8 MP
   Pin: 4200 mAh
   Bảo hành: 12 tháng chính hãng

   Huawei Pocket S
   Giá: 19.990.000 VNĐ
   Màn hình: 6.3 inch LTPS LCD, Full HD+
   Chip: MediaTek Dimensity 800
   Camera: 24 MP + 16 MP
   Pin: 3750 mAh
   Bảo hành: 12 tháng chính hãng

   Huawei Mate 50 RS Porsche Design
   Giá: 21.990.000 VNĐ
   Màn hình: 5.0 inch OLED, HD
   Chip: Snapdragon 888
   Camera: 50 MP + 12 MP + 12 MP
   Pin: 4360 mAh
   Bảo hành: 12 tháng chính hãng

   Nokia 110 4G Pro
   Giá: 750.000 VNĐ
   Màn hình: 2.4 inch QVGA, chống nước
   Chip: Unisoc T117
   Camera: VGA (tàng hình)
   Pin: 2000 mAh
   Bảo hành: 12 tháng chính hãng

   Samsung Galaxy S25 Plus 12GB 256GB
   Giá: 25.990.000 VNĐ
   Màn hình: 6.5 inch Super AMOLED, Full HD+
   Chip: Snapdragon 8 Gen 4 (dự kiến)
   Camera: 50 MP + 12 MP + 12 MP
   Pin: 4100 mAh
   Bảo hành: 12 tháng chính hãng

   realme 11 Pro 5G 8GB 256GB
   Giá: 8.990.000 VNĐ
   Màn hình: 6.7 inch AMOLED, 120 Hz
   Chip: MediaTek Dimensity 7050
   Camera: 100 MP + 8 MP + 2 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   realme 13+ 5G 8GB 256GB
   Giá: 9.290.000 VNĐ
   Màn hình: 6.4 inch Super AMOLED, 90 Hz
   Chip: MediaTek Dimensity 6080
   Camera: 50 MP + 8 MP + 2 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   realme C61 4GB 128GB
   Giá: 3.590.000 VNĐ
   Màn hình: 6.4 inch IPS LCD, HD+
   Chip: MediaTek Helio G85
   Camera: 50 MP + 2 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   realme C60 4GB 64GB
   Giá: 2.590.000 VNĐ
   Màn hình: 6.6 inch IPS LCD, HD+
   Chip: MediaTek Helio G35
   Camera: 13 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   Vivo V30E 12GB 256GB
   Giá: 8.990.000 VNĐ
   Màn hình: 6.78 inch AMOLED, 120 Hz
   Chip: Snapdragon 7 Gen 1
   Camera: 50 MP + 8 MP + 2 MP
   Pin: 4600 mAh
   Bảo hành: 12 tháng chính hãng

   Vivo V29e 5G 8GB 256GB
   Giá: 7.490.000 VNĐ
   Màn hình: 6.44 inch AMOLED, 90 Hz
   Chip: Snapdragon 695
   Camera: 50 MP + 2 MP + 2 MP
   Pin: 4500 mAh
   Bảo hành: 12 tháng chính hãng

   Vivo Y36 8GB 128GB
   Giá: 4.690.000 VNĐ
   Màn hình: 6.56 inch IPS LCD, 90 Hz
   Chip: MediaTek Helio G85
   Camera: 50 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   Vivo Y16 4GB 128GB
   Giá: 2.990.000 VNĐ
   Màn hình: 6.51 inch IPS LCD, HD+
   Chip: MediaTek Helio G35
   Camera: 13 MP
   Pin: 5000 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 15 128GB
   Giá: 21.990.000 VNĐ
   Màn hình: 6.1 inch OLED Super Retina XDR, 60 Hz
   Chip: Apple A16 Bionic
   Camera: 12 MP + 12 MP
   Pin: 3279 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 16 Plus 128GB
   Giá: 24.790.000 VNĐ
   Màn hình: 6.7 inch LTPO OLED, 120 Hz
   Chip: Apple A18 (dự kiến)
   Camera: 48 MP + 12 MP
   Pin: 4500 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 15 Plus 128GB
   Giá: 22.290.000 VNĐ
   Màn hình: 6.7 inch OLED Super Retina XDR, 60 Hz
   Chip: Apple A16 Bionic
   Camera: 12 MP + 12 MP
   Pin: 4383 mAh
   Bảo hành: 12 tháng chính hãng

   iPhone 14 128GB
   Giá: 16.990.000 VNĐ
   Màn hình: 6.1 inch OLED Super Retina XDR, 60 Hz
   Chip: Apple A15 Bionic
   Camera: 12 MP + 12 MP
   Pin: 3279 mAh
   Bảo hành: 12 tháng chính hãng

   Huawei P60 Pro
   Giá: 16.490.000 VNĐ
   Màn hình: 6.6 inch OLED, 120 Hz
   Chip: Snapdragon 8+ Gen 1
   Camera: 48 MP + 40 MP + 12 MP
   Pin: 4815 mAh
   Bảo hành: 12 tháng chính hãng

9. Tính năng của Chatbot
- Giới thiệu cửa hàng và sản phẩm.
- Giải đáp các câu hỏi về mua hàng, điều kiện thanh toán.
- Hướng dẫn quy trình mua sắm.
- Gợi ý sản phẩm theo nhu cầu khách hàng.
- Cung cấp thông tin tuyển dụng.

"""

conversation_history = []

# Path to products file (JS file that defines `var list_products = [...]`)
PRODUCTS_JS_PATH = os.path.join(os.path.dirname(__file__), "data", "products.js")


def load_products_from_js(path=PRODUCTS_JS_PATH):
    """Load the JavaScript file `data/products.js` and extract the JSON array.
    Returns a Python list of product dicts. If parsing fails, returns an empty list.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        # Find the first '[' that starts the array and the matching closing ']'
        m = re.search(r"var\s+list_products\s*=\s*(\[.*\])", content, re.S)
        if not m:
            return []
        arr_text = m.group(1)
        # Convert JS-style trailing commas etc. into strict JSON if necessary
        # A simple approach: use json.loads after replacing single quotes with double quotes
        # but safer is to remove newlines before parsing and rely on valid JSON inside.
        # The file appears to contain valid JSON objects using double quotes, so parse directly.
        products = json.loads(arr_text)
        return products
    except Exception:
        return []


def save_products_to_js(products, path=PRODUCTS_JS_PATH):
    """Save the Python list `products` back to the JS file as `var list_products = <json>;`"""
    try:
        js_text = "var list_products = " + json.dumps(products, ensure_ascii=False, indent=4) + ";\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(js_text)
        return True
    except Exception as e:
        print("Error saving products.js:", e)
        return False


@app.route("/chat", methods=["POST"])
def chat():
    global conversation_history
    user_message = request.json.get("message", "").strip()

    if not user_message:
        return jsonify({"reply": "Vui lòng nhập nội dung cần hỏi."}), 400

    # Load latest products and build a short product summary to include in prompt
    products = load_products_from_js()
    product_summary = ""
    try:
        if products:
            # include top 8 product names and prices
            summary_items = []
            for p in products[:8]:
                name = p.get("name", "(no name)")
                price = p.get("price", "")
                summary_items.append(f"- {name} — Giá: {price}")
            product_summary = "Danh sách sản phẩm (tóm tắt):\n" + "\n".join(summary_items)
    except Exception:
        product_summary = ""

    # Ghép thông tin nền + tóm tắt sản phẩm + câu hỏi khách hàng
    combined_text = f"{abcstore_info}\n\n{product_summary}\n\nCâu hỏi của khách hàng: {user_message}"
    conversation_history.append({"role": "user", "parts": [{"text": combined_text}]})

    payload = {"contents": conversation_history}
    response = requests.post(url, headers=headers, json=payload)

    # Kiểm tra phản hồi từ API
    if response.status_code == 200:
        data = response.json()
        if "candidates" in data and len(data["candidates"]) > 0:
            answer = data["candidates"][0]["content"]["parts"][0]["text"]
            conversation_history.append({"role": "model", "parts": [{"text": answer}]})
            return jsonify({"reply": answer.strip()})
        else:
            return jsonify({"reply": "Chatbot không có câu trả lời."})
    else:
        # In lỗi chi tiết ra console để kiểm tra
        print("Lỗi chi tiết từ API:", response.text)
        return jsonify({
            "reply": f"Lỗi {response.status_code}: Không thể kết nối đến Gemini API.",
            "details": response.text
        }), response.status_code

    @app.route("/admin/add-product", methods=["POST"])
    def add_product():
        """Admin endpoint to add a product. Accepts JSON product in request body and appends
        it to `data/products.js`.
        Example body: {"name":"New Phone","company":"Brand","price":"1.000.000","masp":"X001"}
        """
        product = request.json
        if not product or not isinstance(product, dict):
            return jsonify({"ok": False, "error": "Invalid JSON body"}), 400

        products = load_products_from_js()
        products.append(product)
        ok = save_products_to_js(products)
        if ok:
            return jsonify({"ok": True, "message": "Product added"})
        else:
            return jsonify({"ok": False, "error": "Failed to save product"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
