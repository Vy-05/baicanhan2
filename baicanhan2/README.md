# Tủ sách của tôi – Bài cá nhân 2 (Flask + MariaDB)

Ứng dụng web quản lý sách: đăng ký, đăng nhập (mật khẩu băm), thêm – xem – sửa – xóa.
Kiến trúc: Trình duyệt → Nginx (:80) → Gunicorn/Flask (127.0.0.1:8000) → MariaDB (127.0.0.1:3306).

## Cài lại từ đầu (Ubuntu Server, VPS 10.10.10.10)

```bash
# 1. Gói cần thiết
sudo apt update
sudo apt install -y python3-venv python3-pip git nginx mariadb-server

# 2. Cơ sở dữ liệu và người dùng riêng (sửa mật khẩu trong deploy/db.sql trước)
sudo mariadb < deploy/db.sql

# 3. Mã nguồn
sudo mkdir -p /var/www && sudo git clone <URL_GITHUB> /var/www/webapp
cd /var/www/webapp
sudo python3 -m venv venv
sudo venv/bin/pip install -r requirements.txt

# 4. Tệp .env (không có trên GitHub)
sudo cp .env.example .env
sudo nano .env            # điền SECRET_KEY, DB_PASSWORD, APP_OWNER
sudo chown -R www-data:www-data /var/www/webapp
sudo chmod 600 /var/www/webapp/.env

# 5. Dịch vụ systemd
sudo cp deploy/webapp.service /etc/systemd/system/webapp.service
sudo systemctl daemon-reload
sudo systemctl enable --now webapp

# 6. Nginx reverse proxy
sudo cp deploy/nginx-webapp.conf /etc/nginx/sites-available/webapp
sudo ln -sf /etc/nginx/sites-available/webapp /etc/nginx/sites-enabled/webapp
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx

# 7. Tường lửa
bash deploy/ufw.sh
```

Mở `http://10.10.10.10` từ máy cùng mạng ảo.

## Kiểm tra
```bash
systemctl status webapp
sudo ss -tlnp
sudo ufw status verbose
```
