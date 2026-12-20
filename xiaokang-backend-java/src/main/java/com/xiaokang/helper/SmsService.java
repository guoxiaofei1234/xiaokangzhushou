package com.xiaokang.helper;

import org.slf4j.Logger;import org.slf4j.LoggerFactory;import org.springframework.beans.factory.annotation.Value;import org.springframework.stereotype.Service;

/** 高风险边界：默认只审计日志；接入供应商 HTTP API 前必须人工审核。 */
@Service
public class SmsService {
    private static final Logger log=LoggerFactory.getLogger(SmsService.class); private final boolean enabled;
    public SmsService(@Value("${xiaokang.sms-enabled:false}") boolean enabled) { this.enabled=enabled; }
    public boolean send(String phone,String content) {
        if (!enabled) { log.warn("[短信模拟/未启用] phone={} content={}", phone, content); return false; }
        // 人工审批点：此处才能添加经过审核的服务商 HTTP 调用与签名。
        log.info("[短信服务占位] phone={} content={}", phone, content); return true;
    }
}
