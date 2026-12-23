# 小康助手 · 居家健康监护系统（Java 后端）

基于 Java 17 / Spring Boot 3.3 / SQLite / Maven 的后端工程，提供设备数据接入、告警、管理员 JWT 登录、家属绑定、图片任务等接口。

## 快速开始

默认端口 `5001`，首次启动自动建库并生成演示管理员账号 `admin / admin123`：

```powershell
cd xiaokang-backend-java
mvn test package
java -jar target/xiaokang-backend-java-1.0.0.jar
```

运行环境与可选环境变量见 `xiaokang-backend-java/README.md`。

## 接口验证

`xiaokang-backend-java/postman/xiaokang-java-backend.postman_collection.json` 覆盖健康检查、合法设备上报、非法类型拒绝、管理员登录、无 Token 拒绝与告警查询。

## 说明

仓库不含本地环境（构建产物）、数据库文件与日志，按上面的命令可重新生成。
