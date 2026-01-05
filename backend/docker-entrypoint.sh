#!/bin/bash
set -e

# 等待資料庫就緒
echo "⏳ 等待資料庫連線..."
while ! python -c "
import pymysql
import os
import time

host = os.environ.get('DB_HOST', 'mariadb')
port = int(os.environ.get('DB_PORT', '3306'))
user = os.environ.get('DB_USER', 'webtools')
password = os.environ.get('DB_PASSWORD', 'webtools_password')

try:
    conn = pymysql.connect(host=host, port=port, user=user, password=password)
    conn.close()
    exit(0)
except Exception as e:
    exit(1)
" 2>/dev/null; do
    echo "資料庫尚未就緒，5 秒後重試..."
    sleep 5
done

echo "✅ 資料庫連線成功！"

# 執行資料庫遷移
echo "🔄 執行資料庫遷移..."
alembic upgrade head

echo "🚀 啟動應用程式..."
exec "$@"
