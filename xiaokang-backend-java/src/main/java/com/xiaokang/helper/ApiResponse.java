package com.xiaokang.helper;

public record ApiResponse(int code, String msg, Object data) {
    public static ApiResponse ok(Object data) { return new ApiResponse(0, "ok", data); }
    public static ApiResponse ok(Object data, String msg) { return new ApiResponse(0, msg, data); }
}
