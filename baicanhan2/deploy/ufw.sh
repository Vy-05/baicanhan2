#!/bin/bash
# Chạy trên VPS. Mạng ảo của Bài 1 là 10.10.10.0/24.
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 10.10.10.0/24 to any port 22 proto tcp
sudo ufw allow 80/tcp
sudo ufw --force enable
sudo ufw status verbose
