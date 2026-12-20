# 小康助手 Java 后端

本项目是《Java语言及网络编程》课程的 Java 后端工程，使用 Java 17、Spring Boot 3、SQLite 和 Maven 实现健康监护设备的数据接入、告警、管理员 JWT 登录、家属绑定和图片任务接口。

## 运行环境

- JDK 17
- Maven 3.9+

## 独立运行

工程不依赖 Python 或 Flask。默认使用本工程内的 SQLite 数据库和图片目录：

```powershell
mvn test package
java -jar target/xiaokang-backend-java-1.0.0.jar
```

默认端口为 `5001`。首次启动会自动创建 `data/site.db`、所需数据表和演示管理员账号 `admin / admin123`。图片上传到 `static/photos`。

可选环境变量：

```powershell
$env:XIAOKANG_DB_URL = 'jdbc:sqlite:./data/site.db'
$env:XIAOKANG_PHOTO_DIR = './static/photos'
$env:XIAOKANG_JWT_SECRET = 'replace-with-a-long-random-secret'
```

## 验证

导入 `postman/xiaokang-java-backend.postman_collection.json`，依次验证健康检查、合法设备上报、非法类型拒绝、管理员登录、无 Token 拒绝和告警查询。

短信功能默认关闭；启用真实短信服务前必须人工审核服务商配置与限流规则。
