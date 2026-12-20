package com.xiaokang.helper;

import org.springframework.beans.factory.annotation.Value;import org.springframework.context.annotation.Configuration;import org.springframework.web.servlet.config.annotation.CorsRegistry;import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import java.nio.file.Path;

@Configuration
public class WebConfig implements WebMvcConfigurer {
    private final String photoDir; public WebConfig(@Value("${xiaokang.photo-dir}") String photoDir){this.photoDir=photoDir;}
    @Override public void addCorsMappings(CorsRegistry r){r.addMapping("/api/**").allowedOrigins("*").allowedMethods("GET","POST","PUT","DELETE","OPTIONS").allowedHeaders("*");}
    @Override public void addResourceHandlers(ResourceHandlerRegistry r){r.addResourceHandler("/static/photos/**").addResourceLocations(Path.of(photoDir).toAbsolutePath().toUri().toString());}
}
