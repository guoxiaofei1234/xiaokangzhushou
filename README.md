# 小康助手 · 居家健康监护系统

多端协同的居家健康监护项目，包含设备数据接入、告警、家属绑定、图片任务与后台管理。仓库按端拆成四个子工程，各自可独立运行。

## 子工程

| 目录 | 说明 | 技术栈 |
| --- | --- | --- |
| `xiaokang-backend-java/` | 主后端：设备上报、告警、管理员 JWT 登录、家属绑定、图片任务 | Java 17 / Spring Boot 3.3 / SQLite / Maven |
| `xiaokang-backend/` | 早期 Python 后端（功能验证用） | Python / Flask / SQLite / Docker |
| `xiaokang-vue-admin/` | 后台管理端：设备与告警看板、图表 | Vue 3 / Vite / Element Plus / ECharts / Pinia |
| `xiaokang_full/` | 移动端 App | Flutter / Dart（dio、provider、cached_network_image） |

## 快速开始

Java 后端（默认端口 5001，首次启动自动建库并生成演示账号 admin / admin123）：

```powershell
cd xiaokang-backend-java
mvn test package
java -jar target/xiaokang-backend-java-1.0.0.jar
```

后台管理端：

```powershell
cd xiaokang-vue-admin
npm install
npm run dev
```

Flutter 客户端：

```powershell
cd xiaokang_full
flutter pub get
flutter run
```

Python 后端（可选）：

```powershell
cd xiaokang-backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## 接口验证

`xiaokang-backend-java/postman/` 下有 Postman 集合，覆盖健康检查、合法设备上报、非法类型拒绝、管理员登录、无 Token 拒绝与告警查询。

## 说明

仓库不含本地环境（虚拟环境、node_modules、构建产物）、数据库文件与日志，按上面的命令可重新生成。
