package com.xiaokang.helper;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest(properties={"spring.datasource.url=jdbc:sqlite:target/xiaokang-test.db", "xiaokang.photo-dir=target/test-photos"})
@AutoConfigureMockMvc
class DeviceUploadAcceptanceTest {
    @Autowired MockMvc mvc;
    @Autowired JdbcTemplate jdbc;

    @Test void rejectsUnknownDevice() throws Exception {
        mvc.perform(post("/api/device/upload").contentType(MediaType.APPLICATION_JSON)
                .content("{\"deviceId\":\"UNKNOWN\",\"heartRate\":72,\"fallStatus\":0}"))
                .andExpect(status().isForbidden());
    }
    @Test void acceptsNumericReading() throws Exception {
        jdbc.update("INSERT OR IGNORE INTO device(device_id,device_name,device_secret,create_time) VALUES(?,?,?,?)", "DEV_TEST", "测试设备", "secret", "2026-01-01 00:00:00");
        mvc.perform(post("/api/device/upload").contentType(MediaType.APPLICATION_JSON)
                .content("{\"deviceId\":\"DEV_TEST\",\"heartRate\":72,\"bloodOxygen\":98,\"fallStatus\":0,\"radarDistance\":1.2}"))
                .andExpect(status().isOk());
    }
    @Test void rejectsTextHeartRate() throws Exception {
        jdbc.update("INSERT OR IGNORE INTO device(device_id,device_name,device_secret,create_time) VALUES(?,?,?,?)", "DEV_TEXT", "测试设备", "secret2", "2026-01-01 00:00:00");
        mvc.perform(post("/api/device/upload").contentType(MediaType.APPLICATION_JSON)
                .content("{\"deviceId\":\"DEV_TEXT\",\"heartRate\":\"bad\",\"fallStatus\":0}"))
                .andExpect(status().isBadRequest());
    }
}
