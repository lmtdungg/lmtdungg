#!/usr/bin/python
# -*- coding:utf-8 -*-
from bottle import get, post, run, route, request, static_file
from AlphaBot import AlphaBot
import os

car = AlphaBot()

# ==== tốc độ mặc định & bơm PWM ngay khi khởi động ====
cur_speed = 70
car.setPWMA(cur_speed)
car.setPWMB(cur_speed)

# DÙNG ĐƯỜNG DẪN TUYỆT ĐỐI CHO STATIC (để chạy được từ mọi thư mục)
WEB_ROOT = os.path.dirname(os.path.abspath(__file__))

# MỞ THẲNG GIAO DIỆN KHI VÀO "/"
@get("/")
def index():
    return static_file("index.html", root=WEB_ROOT)

# Phục vụ các file tĩnh chung thư mục
@route('/<filename>')
def server_static(filename):
    return static_file(filename, root=WEB_ROOT)

# Phục vụ thư mục fonts/
@route('/fonts/<filename>')
def server_fonts(filename):
    return static_file(filename, root=os.path.join(WEB_ROOT, "fonts"))

# API điều khiển xe
@post("/cmd")
def cmd():
    global cur_speed
    # Có thể chỉ gửi body ('forward', 'stop', ...) hoặc gửi form {speed: ...}
    try:
        code = (request.body.read() or b"").decode().strip()
    except Exception:
        code = ""
    speed = request.POST.get('speed')

    # Nếu có speed mới -> cập nhật & bơm PWM
    if speed is not None:
        try:
            v = max(0.0, min(100.0, float(speed)))
            cur_speed = v
            car.setPWMA(cur_speed)
            car.setPWMB(cur_speed)
            print("speed:", cur_speed)
        except Exception as e:
            print("speed parse error:", e)

    # Nhận lệnh chuyển động -> đảm bảo PWM != 0
    if code == "stop":
        car.stop(); print("stop")
    elif code == "forward":
        car.setPWMA(cur_speed); car.setPWMB(cur_speed)
        car.forward(); print("forward")
    elif code == "backward":
        car.setPWMA(cur_speed); car.setPWMB(cur_speed)
        car.backward(); print("backward")
    elif code == "turnleft":
        car.setPWMA(cur_speed); car.setPWMB(cur_speed)
        car.left(); print("turnleft")
    elif code == "turnright":
        car.setPWMA(cur_speed); car.setPWMB(cur_speed)
        car.right(); print("turnright")
    else:
        # fallback: nếu chỉ gửi speed thì phần trên đã xử lý
        pass
    return "OK"

if __name__ == "__main__":
    run(host='0.0.0.0', port=8000)
