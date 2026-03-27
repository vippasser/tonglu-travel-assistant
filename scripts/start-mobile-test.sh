#!/bin/bash

# 桐庐旅游百事通 - 手机测试启动脚本

echo "=========================================="
echo "  桐庐旅游百事通 - 手机测试启动"
echo "=========================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装 Python"
    exit 1
fi

echo "✅ Python3 已安装"

# 检查端口是否被占用
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  端口 5000 已被占用"
    echo "   正在停止旧服务..."
    lsof -ti:5000 | xargs kill -9 2>/dev/null
    sleep 2
fi

# 启动服务
echo ""
echo "🚀 启动后端服务..."
python3 src/main.py -m http -p 5000 &
SERVER_PID=$!

# 等待服务启动
sleep 3

# 检查服务是否启动成功
if curl -s http://localhost:5000/health | grep -q "ok"; then
    echo "✅ 后端服务启动成功 (PID: $SERVER_PID)"
else
    echo "❌ 后端服务启动失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "  🎉 服务启动成功！"
echo "=========================================="
echo ""
echo "📱 手机测试步骤："
echo ""
echo "1️⃣  启动内网穿透（新开终端）："
echo "   ngrok http 5000"
echo ""
echo "2️⃣  获取公网地址："
echo "   复制 ngrok 显示的 https://xxx.ngrok-free.app"
echo ""
echo "3️⃣  在手机浏览器打开："
echo "   https://你的地址/assets/test-h5.html"
echo "   https://你的地址/assets/test-panel.html"
echo ""
echo "4️⃣  测试完成后停止服务："
echo "   kill $SERVER_PID"
echo ""
echo "=========================================="
echo ""
echo "按 Ctrl+C 停止服务..."

# 保持脚本运行
wait $SERVER_PID
