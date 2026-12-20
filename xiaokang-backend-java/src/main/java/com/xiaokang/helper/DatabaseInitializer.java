package com.xiaokang.helper;

import org.slf4j.Logger;import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;import org.springframework.jdbc.core.JdbcTemplate;import org.springframework.stereotype.Component;
import java.nio.charset.StandardCharsets;import java.security.MessageDigest;

@Component
public class DatabaseInitializer implements CommandLineRunner {
    private static final Logger log = LoggerFactory.getLogger(DatabaseInitializer.class); private final JdbcTemplate jdbc;
    public DatabaseInitializer(JdbcTemplate jdbc) { this.jdbc = jdbc; }
    @Override public void run(String... args) throws Exception {
        jdbc.execute("CREATE TABLE IF NOT EXISTS user (uid TEXT PRIMARY KEY, phone TEXT UNIQUE, spt TEXT UNIQUE, login_token TEXT, create_time TEXT)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS device (device_id TEXT PRIMARY KEY, device_name TEXT, device_secret TEXT, create_time TEXT)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS user_device_rel (id INTEGER PRIMARY KEY AUTOINCREMENT, uid TEXT, device_id TEXT, UNIQUE(uid,device_id))");
        jdbc.execute("CREATE TABLE IF NOT EXISTS sensor_data (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT, temperature REAL, light REAL, heart_rate INTEGER, fire INTEGER, fall INTEGER, report_time TEXT)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS alert_record (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT, msg TEXT, pic_url TEXT, alert_time TEXT)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS photo_task (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT, task_status INTEGER DEFAULT 0, create_time TEXT, finish_time TEXT, pic_url TEXT)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS health_record (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT NOT NULL, heart_rate INTEGER, blood_oxygen REAL, radar_distance REAL, fall_status INTEGER, report_time TEXT NOT NULL)");
        jdbc.execute("CREATE TABLE IF NOT EXISTS family_binding (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT NOT NULL, phone TEXT NOT NULL, UNIQUE(device_id,phone))");
        jdbc.execute("CREATE TABLE IF NOT EXISTS admin_user (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_md5 TEXT NOT NULL, phone TEXT, role TEXT NOT NULL)");
        if (jdbc.queryForObject("SELECT COUNT(*) FROM admin_user WHERE username='admin'", Integer.class) == 0)
            jdbc.update("INSERT INTO admin_user(username,password_md5,role) VALUES(?,?,?)", "admin", md5("admin123"), "ADMIN");
        log.info("SQLite schema ready; default admin account is admin/admin123 (change before submission)");
    }
    public static String md5(String value) throws Exception { byte[] bytes=MessageDigest.getInstance("MD5").digest(value.getBytes(StandardCharsets.UTF_8)); StringBuilder b=new StringBuilder(); for(byte x:bytes)b.append(String.format("%02x",x)); return b.toString(); }
}
