package com.streetlens.api;

import com.streetlens.api.common.config.AppProperties;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

@SpringBootApplication
@EnableConfigurationProperties(AppProperties.class)
public class StreetLensApplication {

    public static void main(String[] args) {
        SpringApplication.run(StreetLensApplication.class, args);
    }
}
