import io

import torch
from flask import Flask, jsonify, request
from PIL import Image
from torchvision import models, transforms

# 建立 Flask 應用程式實例
app = Flask(__name__)

# 載入預訓練的 ResNet18 模型
model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
model.eval()  # 設定為評估模式

# 定義一個轉換器，將輸入圖片轉換為模型所需的格式
preprocess = transforms.Compose(
    [
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)

# ImageNet 類別標籤 (為了簡化，我們只列出幾個)
# 完整列表請參考：https://gist.github.com/yrevar/94203f56860d1b46a506
LABELS = {
    "281": "虎斑貓",
    "282": "波斯貓",
    "285": "獵豹",
    "286": "美洲豹",
    "287": "雪豹",
    "907": "太空梭",
    "908": "火箭",
}


# 定義一個主頁路由
@app.route("/")
def home():
    return "AI 服務正在運行！"


# 定義一個預測路由
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    # 讀取圖片並進行預處理
    img_bytes = file.read()
    img = Image.open(io.BytesIO(img_bytes))
    img_t = preprocess(img)
    batch_t = torch.unsqueeze(img_t, 0)  # 增加一個維度以符合模型輸入

    # 進行預測
    with torch.no_grad():
        out = model(batch_t)
        probabilities = torch.nn.functional.softmax(out[0], dim=0)
        top1_prob, top1_catid = torch.max(probabilities, 0)

    # 根據預測結果尋找對應的標籤
    predicted_label = LABELS.get(str(top1_catid.item()), "未知")

    return jsonify(
        {"predicted_label": predicted_label, "probability": top1_prob.item()}
    )


# 執行應用程式
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
