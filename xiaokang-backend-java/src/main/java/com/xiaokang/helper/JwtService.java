package com.xiaokang.helper;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Date;

@Service
public class JwtService {
    private final SecretKey key;
    private final long hours;
    public JwtService(@Value("${xiaokang.jwt-secret}") String secret, @Value("${xiaokang.jwt-hours}") long hours) {
        if (secret.getBytes(StandardCharsets.UTF_8).length < 32) throw new IllegalArgumentException("JWT 密钥至少 32 字节");
        this.key = Keys.hmacShaKeyFor(secret.getBytes(StandardCharsets.UTF_8)); this.hours = hours;
    }
    public String issue(String subject, String role) {
        return Jwts.builder().subject(subject).claim("role", role).issuedAt(new Date())
                .expiration(Date.from(Instant.now().plusSeconds(hours * 3600))).signWith(key).compact();
    }
    public Claims parse(String token) {
        try { return Jwts.parser().verifyWith(key).build().parseSignedClaims(token).getPayload(); }
        catch (Exception e) { throw new ApiException(HttpStatus.UNAUTHORIZED, "token 无效或已过期"); }
    }
}
