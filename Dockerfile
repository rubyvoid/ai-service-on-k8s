# 選擇一個適合的基礎映像檔 (Base Image)
# 我們使用 Python 3.10-slim 版本，它輕量且包含 Python 環境
FROM python:3.10-slim

# 設定工作目錄，所有後續的指令都將在這裡執行
WORKDIR /app

# 將您的程式碼和 requirements.txt 複製到容器中
# . 表示當前資料夾
COPY . /app

# 安裝所有 Python 套件
# --no-cache-dir 參數可以減少容器映像檔的大小
RUN pip install --no-cache-dir -r requirements.txt

# 暴露服務所使用的連接埠 (Port)
# 我們在程式碼中設定的是 5001
EXPOSE 5001

# 定義容器啟動時要執行的指令
# 這裡將啟動您的 Flask 服務
CMD ["python", "app.py"]